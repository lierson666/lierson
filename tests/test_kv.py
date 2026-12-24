"""Testes do KV. Rode com: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import qa  # noqa: E402
import render  # noqa: E402
import tokens  # noqa: E402


def scene(seed, size=(900, 700)):
    """Imagem sintética com formas em várias escalas, única por semente."""
    rng, img = np.random.default_rng(seed), np.zeros((size[1], size[0]), np.float32)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    for _ in range(45):
        x, y, r = rng.uniform(0, size[0]), rng.uniform(0, size[1]), rng.uniform(20, 160)
        img[(xx - x) ** 2 + (yy - y) ** 2 < r * r] = rng.uniform(0, 255)
    return Image.fromarray(img.astype(np.uint8)).convert("RGB")


class Identity(unittest.TestCase):
    brand = json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))

    def test_tokens_match_brand(self):
        self.assertEqual((ROOT / "templates/tokens.css").read_text(encoding="utf-8"), tokens.css(self.brand))

    def test_accent_is_the_verified_site_color(self):
        self.assertEqual(self.brand["colors"]["accent"], "#E4572E")
        self.assertEqual(self.brand["accentPolicy"]["verifiedRgb"], [228, 87, 46])
        self.assertEqual(self.brand["accentPolicy"]["status"], "verified")

    def test_accent_limit_matches_policy(self):
        self.assertEqual(self.brand["accentPolicy"]["maxShare"], qa.MAX_ACCENT)


class Attribution(unittest.TestCase):
    def test_official_credit(self):
        who = Identity.brand["attribution"]
        self.assertEqual("lierson.com.br", who["site"])
        self.assertEqual(("@lierson", "LIERSON MATTENHAUER JR", "CHEF, DIREÇÃO CRIATIVA E INOVAÇÃO PARA RESTAURANTES"),
                         (who["handle"], who["name"], who["descriptor"]))


class Copy(unittest.TestCase):
    def check(self, *slides):
        return " ".join(qa.check_copy({"slides": [{"title": "Um", "layout": "cover"}, *slides]}))

    def test_share_request_required(self):
        self.assertIn("compartilhamento", self.check({"title": "Fim.", "layout": "cta"}))
        self.assertEqual("", self.check({"title": "Manda isso para o sócio.", "layout": "cta"}))

    def test_rejects_emoji_placeholder_and_unsourced_data(self):
        text = self.check({"title": "Oi 🔥", "layout": "essay"}, {"title": "PREENCHER", "layout": "essay"},
                          {"title": "x", "figure": "80%", "layout": "data"}, {"title": "Compartilha.", "layout": "cta"})
        for expected in ("emoji", "provisório", "sem fonte"):
            self.assertIn(expected, text)


class FoodColor(unittest.TestCase):
    def test_color_alternates_with_black_and_white(self):
        slides = [{"photos": [{"color": True}]}, {"photos": [{}]}, {"photos": [{"color": True}]}]
        self.assertEqual([], qa.check_color({"slides": slides}))
        self.assertIn("seguidas", " ".join(qa.check_color({"slides": slides + [{"photos": [{"color": True}]}]})))

    def test_color_photo_keeps_its_color(self):
        self.assertIn("photo  color", render.figure("x", {"color": True}))
        self.assertNotIn("color", render.figure("x", {}))


class Markup(unittest.TestCase):
    def test_bar_has_one_strip_per_line(self):
        self.assertEqual('A<i class="bar"><span>b</span><span>c</span></i>', render.rich("A\n[[b\nc]]"))
        self.assertIn("bar hot", render.rich("[[b]]", True))

    def test_sky_becomes_white_and_concrete_stays(self):
        image = Image.new("RGB", (2, 1))
        image.putpixel((0, 0), (90, 150, 230))
        image.putpixel((1, 0), (110, 110, 108))
        out = render.plate(image, {})
        self.assertEqual((255, 255, 255), out.getpixel((0, 0)))
        self.assertLess(out.getpixel((1, 0))[0], 160)


class Photos(unittest.TestCase):
    def test_distinct_scenes_pass(self):
        self.assertFalse(qa.same_photo(scene(1), scene(2)))

    def test_altered_versions_are_caught(self):
        a = scene(3)
        versions = {"recorte": a.crop((200, 120, 760, 600)), "espelho": ImageOps.mirror(a), "reduzida": a.resize((300, 233)),
                    "tratamento": ImageEnhance.Brightness(ImageEnhance.Contrast(a).enhance(1.4)).enhance(.6)}
        for name, b in versions.items():
            with self.subTest(name):
                self.assertTrue(qa.same_photo(a, b))


class Rendering(unittest.TestCase):
    """Renderiza de verdade, com imagens sintéticas, sem depender do Drive."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        for n in range(16):
            ImageEnhance.Brightness(scene(10 + n)).enhance(.12).save(self.dir / f"{n}.png")

    def run_brief(self, slides, fmt="feed", topic="Teste"):
        path = self.dir / "brief.json"
        path.write_text(json.dumps({"topic": topic, "format": fmt, "slides": slides}), encoding="utf-8")
        return render.render(path, self.dir / "out")

    def slide(self, n, layout="cover", **kw):
        return {"layout": layout, "theme": "dark", "title": "Título de teste.", "photo": f"{n}.png", "photoSourceId": f"id{n}", **kw}

    def test_every_layout_in_every_format(self):
        extra = {"data": {"figure": "12", "source": "teste"}, "case": {"items": [["Casa", "Teste"]]}}
        slides = [self.slide(i, l, **extra.get(l, {})) for i, l in enumerate(x for x in render.LAYOUTS if x not in ("monument", "collage", "cta"))]
        slides.append({"layout": "collage", "title": "Colagem.", "photos": [{"path": f"{n}.png", "id": f"id{n}"} for n in (10, 11, 12)]})
        slides.append({"layout": "monument", "theme": "light", "title": "Título\n[[em tarja.]]", "rule": True, "photos": [
            {"path": "14.png", "id": "id14", "mode": "sky", "box": [50, 60, 50, 40]}, {"path": "15.png", "id": "id15", "box": [0, 75, 45, 25]}]})
        slides.append(self.slide(13, "cta", title="Compartilha com *alguém.*"))
        for fmt, size in render.FORMATS.items():
            with self.subTest(fmt):
                self.assertEqual([], self.run_brief(slides, fmt))
                with Image.open(self.dir / "out/01.png") as image:
                    self.assertEqual(size, image.size)

    def test_repeated_photo_is_refused(self):
        for second in (self.slide(0), self.slide(0, photoSourceId="outro")):
            with self.assertRaises(render.BriefError):
                self.run_brief([self.slide(0), second])

    def test_missing_topic_is_refused(self):
        with self.assertRaises(render.BriefError):
            self.run_brief([self.slide(0)], topic=" ")

    def test_missing_source_is_refused(self):
        with self.assertRaises(render.BriefError):
            self.run_brief([self.slide(0, photoSourceId="")])

    def test_overflow_and_low_contrast_are_reported(self):
        text = " ".join(self.run_brief([self.slide(0, title="Palavra enorme " * 40)]))
        self.assertIn("não cabe", text)
        text = " ".join(self.run_brief([self.slide(1, light=9)]))
        self.assertIn("contraste", text)

    def test_authored_line_never_wraps(self):
        self.run_brief([{"layout": "monument", "title": "Uma linha bem comprida aqui\n[[tarja.]]",
                         "photos": [{"path": "0.png", "id": "id0", "box": [0, 60, 100, 40]}]}])
        self.assertLess(json.loads((self.dir / "out/report.json").read_text())["slides"][0]["typeScale"], 1)

    def test_call_to_lesson_only_on_vertical(self):
        cta = {"text": "Está aqui:", "name": "Aula <1>"}
        for fmt, expected in (("story", True), ("feed", False)):
            self.run_brief([self.slide(0, cta=cta)], fmt)
            self.assertEqual(expected, "Aula &lt;1&gt;" in (self.dir / "out/01.html").read_text(encoding="utf-8"))

    def test_text_is_escaped(self):
        self.run_brief([self.slide(0, title="<b>a</b>")])
        self.assertIn("&lt;b&gt;a", (self.dir / "out/01.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
