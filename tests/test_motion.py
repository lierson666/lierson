"""Testes do personagem, da fala e do Reel. Não precisam do Drive, de áudio nem do HyperFrames."""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import inserts  # noqa: E402
import lipsync  # noqa: E402
import recorte  # noqa: E402
import reel  # noqa: E402

POSES = json.loads((ROOT / "motion/poses.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "motion/character-catalog.json").read_text(encoding="utf-8"))


def sounds(word):
    return [v for v, _ in lipsync.visemes(word)]


class Poses(unittest.TestCase):
    def test_every_pose_exists_and_has_offset(self):
        ids = {e["id"] for e in CATALOG}
        used = {*POSES["visemes"].values(), *POSES["reactions"].values(), *(i for e in POSES["emotions"].values() for i in e.values())}
        self.assertEqual(135, len(ids))
        self.assertLessEqual(used, ids)
        self.assertEqual(used, set(POSES["offsets"]))

    def test_emotions_only_use_known_sounds(self):
        for name, poses in POSES["emotions"].items():
            self.assertLessEqual(set(poses), set(POSES["visemes"]), name)


class Speech(unittest.TestCase):
    def test_lips_close_only_on_real_m_b_p(self):
        self.assertEqual(["MBP", "A", "MBP", "AS"], sounds("mapa"))
        self.assertEqual(["MBP", "E"], sounds("bem"))              # o M final é nasal
        self.assertEqual(1, sounds("campo").count("MBP"))          # M antes de P não fecha duas vezes

    def test_portuguese_spelling(self):
        self.assertEqual(["CHJ", "A", "MBP", "AS"], sounds("chama"))
        self.assertEqual("U", sounds("Brasil")[-1])
        self.assertEqual("CHJ", sounds("noite")[-2])
        self.assertEqual("SZ", sounds("preço")[-2])
        self.assertEqual(["EH"], sounds("é"))

    def test_stress(self):
        for word, letter in {"público": "ú", "restaurante": "a", "conceito": "e", "irmão": "ã", "Brasil": "i"}.items():
            self.assertEqual(letter, word.lower()[lipsync.stressed(word.lower())], word)

    def test_every_sound_has_a_pose(self):
        for word in "exceção chuva guerra água queijo ilha banho carro osso xícara futebol vinho".split():
            self.assertLessEqual(set(sounds(word)), set(POSES["visemes"]), word)

    def test_mouth_is_closed_in_silence(self):
        smooth, voice = np.full(300, 0.2), np.ones(300, bool)
        voice[100:200] = False
        ticks = lipsync.timeline([{"word": "restaurante", "start": 0, "end": 3}], 3, smooth, voice)
        self.assertEqual({"REST"}, set(ticks[13:23]))
        self.assertNotIn("REST", ticks[1:11])

    def test_silent_audio_is_refused(self):
        with self.assertRaises(ValueError):
            lipsync.envelope(np.zeros(16000, np.float32))

    def test_script_fixes_words_and_keeps_audio_times(self):
        heard = [{"word": w, "start": i, "end": i + 1} for i, w in enumerate("no Sheipa tem festa".split())]
        words, ratio = lipsync.follow_script(heard, "No XEPA tem festa.")
        self.assertEqual(["No", "XEPA", "tem", "festa."], [w["word"] for w in words])
        self.assertEqual((1, 2), (words[1]["start"], words[1]["end"]))
        self.assertEqual(0.75, ratio)

    def test_captions_are_short(self):
        doc = lipsync.analyse(script="Conceito é a ideia que manda no resto: no nome, no cardápio, no ambiente e no preço.")
        self.assertEqual("previa_sem_voz", doc["method"])
        self.assertTrue(all(len(c["text"]) <= 34 for c in doc["captions"]))


def story(**changes):
    host = {"spot": "canto"}
    base = {"topic": "Teste", "scenes": [
        {"id": "um", "theme": "paper", "say": "Conceito não é decoração.", "host": host, "elements": [{"type": "title", "text": "Conceito não é\n[[decoração.]]"}]},
        {"id": "dois", "theme": "ink", "say": "Manda pra quem precisa ouvir.", "host": host, "elements": [{"type": "tag", "text": "Preço", "on": "quem", "x": 60, "y": 700}]}]}
    return {**base, **changes}


class Reel(unittest.TestCase):
    def build(self, doc):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            sprites = tmp / "sprites"
            sprites.mkdir()
            for e in CATALOG:
                if e["id"] in POSES["offsets"]:
                    Image.new("RGBA", (64, 64)).save(sprites / e["file"])
            (tmp / "gsap.js").write_text("")
            Image.new("RGBA", (300, 200), (0, 0, 0, 0)).save(tmp / "recorte.png")
            (tmp / "s.json").write_text(json.dumps(doc), encoding="utf-8")
            report = reel.build(tmp / "s.json", tmp / "out", sprites=sprites, gsap=tmp / "gsap.js")
            return report, (tmp / "out/index.html").read_text(encoding="utf-8")

    def test_preview_has_character_authorship_and_captions(self):
        report, page = self.build(story())
        self.assertFalse(report["finalApproved"])
        self.assertFalse(report["voice"])
        self.assertEqual(2, page.count("<b>@lierson</b><span>lierson.com.br</span>"))
        self.assertEqual(2, page.count("CHEF, DIREÇÃO CRIATIVA E INOVAÇÃO PARA RESTAURANTES"))
        self.assertIn('id="hostmove"', page)
        self.assertGreater(report["mouthChanges"], 10)
        self.assertNotIn("Math.random", page)

    def test_one_face_visible_at_a_time(self):
        _, page = self.build(story())
        shown = set()
        for ident, opacity in re.findall(r'tl\.set\("#(f\d_r\d\d_c\d\d)",\{"opacity": (\d)\}', page):
            (shown.add if opacity == "1" else shown.discard)(ident)
            self.assertLessEqual(len(shown), 1)

    def test_external_insert_needs_source(self):
        doc = story()
        insert = {"type": "insert", "path": "recorte.png", "x": 100, "y": 600, "w": 300, "on": "conceito"}
        doc["scenes"][0]["elements"].append(insert)
        with self.assertRaisesRegex(reel.StoryError, "origem"):
            self.build(doc)
        insert["source"] = "teste"
        report, page = self.build(doc)
        self.assertEqual("recorte.png", report["used"]["inserts"][0]["file"])
        self.assertIn('src="assets/insert', page)

    @unittest.skipUnless(shutil.which("ffmpeg", path=reel.lipsync.PATH), "sem ffmpeg")
    def test_footage_is_never_inside_a_timed_scene(self):
        doc = story()
        doc["scenes"][0]["elements"].append({"type": "broll", "path": "recorte.png", "source": "teste", "box": [0, 600, 200, 200]})
        _, page = self.build(doc)
        self.assertRegex(page, r'<section id="um" class="scene paper" >')
        self.assertRegex(page, r'<video id="broll\d+" class="clip el"')
        self.assertIn('class="clip scene ink" data-start', page)

    def test_frame_and_points_flow(self):
        doc = story()
        doc["scenes"][0]["elements"] += [{"type": "frame", "path": "recorte.png", "source": "teste", "box": [56, 600, 400, 300], "label": "um"},
                                         {"type": "frame", "path": "recorte.png", "source": "teste", "box": [56, 600, 400, 300], "label": "dois", "on": "decoração"},
                                         {"type": "points", "y": 900, "items": [{"text": "Ideia", "on": "conceito"}]}]
        _, page = self.build(doc)
        self.assertEqual(2, page.count('class="mat"'))
        self.assertIn("power3.out", page)
        self.assertRegex(page, r'#frame\d+ \.tab",\{"opacity": 1\}')
        doc["scenes"][0]["elements"][-3].pop("source")
        with self.assertRaisesRegex(reel.StoryError, "origem"):
            self.build(doc)

    def test_recipe_card_waits_and_stays(self):
        doc = story()
        card = {"type": "ficha", "id": "x", "path": "recorte.png", "after": "não", "mark": "1/6", "title": "Taco", "needs": ["Pernil"], "steps": ["Desfie."]}
        doc["scenes"][0]["elements"].append(card)
        with self.assertRaisesRegex(reel.StoryError, "dar tempo de pausar"):
            self.build({**doc, "scenes": [{**doc["scenes"][0], "elements": [{**card, "after": "decoração"}]}, doc["scenes"][1]]})
        with self.assertRaisesRegex(reel.StoryError, "até 6 ingredientes"):
            self.build({**doc, "scenes": [{**doc["scenes"][0], "say": "Conceito não é decoração. " * 4, "elements": [{**card, "needs": ["a"] * 7}]}, doc["scenes"][1]]})
        doc["scenes"][0]["say"] = "Conceito não é decoração, é a verdade que organiza a casa inteira."
        _, page = self.build(doc)
        self.assertIn("Pausa e printa", page)
        self.assertIn("<li>Desfie.</li>", page)

    def test_rules(self):
        photo = {"type": "photo", "id": "x", "box": [0, 0, 10, 10]}
        cases = {
            "compartilhamento": lambda d: d["scenes"][1].update(say="Acabou aqui."),
            "personagem": lambda d: d["scenes"][0].pop("host"),
            "mesma fotografia": lambda d: [s["elements"].append(photo) for s in d["scenes"]],
            "não está na fala": lambda d: d["scenes"][1]["elements"][0].update(on="banana"),
            "elemento desconhecido": lambda d: d["scenes"][0]["elements"].append({"type": "video"}),
            "emoção desconhecida": lambda d: d["scenes"][0].update(emotion="coach"),
            "leva fonte": lambda d: d["scenes"][0]["elements"].append({"type": "number", "text": "70%", "y": 500}),
        }
        for message, change in cases.items():
            doc = story()
            change(doc)
            with self.subTest(message), self.assertRaisesRegex(reel.StoryError, message):
                self.build(doc)


class Images(unittest.TestCase):
    """Toda fala tem imagem, cor e preto e branco se equilibram e há vídeo de verdade."""

    def scenes(self, *kinds, end=12.0):
        step = end / len(kinds)
        return [{"id": str(i), "say": "x", "words": [], "start": i * step, "end": (i + 1) * step,
                 "elements": [{"type": k, "color": c}] if k else []} for i, (k, c) in enumerate(kinds)]

    def why(self, *kinds, end=12.0):
        return " ".join(b["why"] for b in reel.uncovered(self.scenes(*kinds, end=end), end))

    def test_covered_and_balanced(self):
        self.assertEqual("", self.why(("photo", True), ("insert", False), ("broll", True), ("photo", False)))

    def test_each_rule(self):
        self.assertIn("sem insert", self.why(("photo", True), (None, False), ("photo", False)))
        self.assertIn("mesma imagem", self.why(("photo", True), ("photo", False), end=16.0))
        late = self.scenes(("photo", True), ("photo", False))
        late[1]["elements"][0]["at"] = 3
        self.assertIn("antes da primeira imagem", " ".join(b["why"] for b in reel.uncovered(late, 12.0)))
        self.assertIn("equilíbrio", self.why(*[("photo", False)] * 4))
        self.assertIn("b-roll em vídeo", self.why(*[("photo", i % 2 == 0) for i in range(8)], end=40.0))


class Cut(unittest.TestCase):
    def sheet(self):
        img = Image.new("RGB", (900, 600), (250, 250, 248))
        d = ImageDraw.Draw(img)
        d.ellipse((60, 100, 300, 340), fill=(20, 20, 20))
        d.ellipse((140, 180, 220, 260), fill=(250, 250, 248))      # branco de dentro
        d.rectangle((500, 200, 800, 260), fill=(228, 87, 46))
        d.point((450, 500), fill=(0, 0, 0))                        # sujeira
        return img

    def test_separates_pieces_and_keeps_inner_white(self):
        parts = recorte.pieces(recorte.cutout(self.sheet()))
        self.assertEqual(2, len(parts))
        ring = max(parts, key=lambda p: p.height)
        self.assertEqual(255, ring.getpixel((ring.width // 2, ring.height // 2))[3])
        self.assertEqual(0, ring.getpixel((1, 1))[3])

    def test_refuses_busy_background(self):
        noise = Image.fromarray(np.random.default_rng(1).integers(0, 255, (300, 300, 3), dtype=np.uint8))
        with self.assertRaises(recorte.CutError):
            recorte.cutout(noise)


class Calm(unittest.TestCase):
    def test_mouth_holds_and_still_closes(self):
        ticks = ["A", "C", "E", "I", "O", "MBP", "A", "MBP", "A", "E", "E", "E", "REST", "REST"]
        out = lipsync.calm(ticks)
        self.assertLess(sum(a != b for a, b in zip(out, out[1:])), sum(a != b for a, b in zip(ticks, ticks[1:])))
        self.assertEqual("MBP", out[5])
        self.assertEqual(["REST", "REST"], out[-2:])

    def test_mouth_never_chatters(self):
        doc = lipsync.analyse(script="Conceito é uma verdade central que organiza nome, cardápio, linguagem, atendimento, ambiente e preço.")
        self.assertLess(len(doc["visemes"]) / doc["duration"], 5.5)


class Library(unittest.TestCase):
    card = {"nome": "Luminária", "categoria": "humor", "descricao": "Luminária com coroa", "origem": "Midjourney", "licenca": "Assinatura do Lierson",
            "etiquetas": ["luminaria"], "aplicacoes": ["reel"], "aprovado": True, "prompt": "a lamp"}

    def test_only_approved_inserts_with_origin_enter(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"LIERSON_ENTRADA": tmp + "/ENTRADA"}):
            file = Path(tmp) / "luminaria.png"
            Image.new("RGBA", (400, 400), (0, 0, 0, 0)).save(file)
            for change in ({"aprovado": False}, {"prompt": ""}, {"licenca": ""}, {"categoria": "qualquer"}):
                with self.assertRaises(SystemExit):
                    inserts.store(file, {**self.card, **change})
            target = inserts.store(file, self.card)
            card = json.loads(Path(str(target) + ".json").read_text(encoding="utf-8"))
            self.assertTrue(card["transparencia"])
            self.assertEqual(("400x400", "imagem"), (card["proporcao"], card["tipo"]))


if __name__ == "__main__":
    unittest.main()
