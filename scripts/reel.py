"""Reel narrado pelo personagem: storyboard + voz → projeto HyperFrames editável.

  python scripts/reel.py storyboard.json output/<tema>-reel --audio narracao.wav
  python scripts/reel.py storyboard.json output/<tema>-reel                        # prévia sem voz, com tempos supostos

O storyboard está documentado em brandbook/motion.md. Cada elemento entra na palavra falada ("on"), então o
mesmo storyboard serve para a prévia e para a narração de verdade. Para gerar o MP4: --render.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

import lipsync
import photos
import tokens
from tokens import ROOT

W, H, TICK = 1080, 1920, 1 / 12
STUDIO = Path.home() / "RAIZ-STUDIO/engine/node_modules"
# Lugar da cabeça no palco: [esquerda, topo, lado do quadro]. O rosto ocupa cerca de 57% × 80% do quadro.
# O queixo para em 1410, logo acima da legenda; o texto do alto termina antes de topo + 7% do lado.
SPOTS = {"canto": [-40, 874, 620], "direita": [330, 874, 620], "centro": [190, 805, 700], "medio": [125, 695, 830],
         "grande": [30, 511, 1045], "gigante": [-90, 360, 1220], "pequeno": [-30, 1045, 420]}
VIDEO = (".mp4", ".mov", ".webm", ".gif")
KINDS = ("title", "text", "rule", "photo", "strike", "diagram", "tag", "echo", "insert", "broll", "frame", "points", "source", "number", "signature", "ficha")
IMAGES = ("photo", "insert", "broll", "frame", "ficha")   # o que conta como ilustração
HOLD = 6.0                              # segundos que a mesma imagem sustenta a fala
FOOTAGE = 20.0                          # um b-roll em vídeo, no mínimo, a cada tantos segundos


class StoryError(ValueError):
    """O storyboard não atende às regras do KV."""


def esc(t):
    return html.escape(str(t), quote=True)


def sprites_folder(given=None):
    if given:
        return Path(given)
    for base in Path.home().glob("Library/CloudStorage/GoogleDrive-*/*/Lierson Jr/LIERSON/CHARACTER SHEET/SPRITES PNG"):
        return base
    raise StoryError("Pasta SPRITES PNG não encontrada no Drive. Informe com --sprites.")


# ---------- tempo ----------

def snap(t):
    return round(round(t / TICK) * TICK, 4)


def schedule(story, timing):
    """Dá início e fim às cenas e a cada cena as suas palavras."""
    scenes, base, last = story["scenes"], 0, 0.0
    for s in scenes:
        count = len([t for t in s["say"].split() if lipsync.plain(t)])
        refs = range(base, base + count)
        s["words"] = [w for w in timing["words"] if w.get("ref") in refs]
        if not s["words"]:
            raise StoryError(f"A narração não traz a cena {s['id']}: “{s['say'][:50]}”")
        base += count
    for i, s in enumerate(scenes):
        s["start"] = last
        # corta um tique antes da primeira palavra da cena seguinte
        last = timing["duration"] if i == len(scenes) - 1 else max(snap(scenes[i + 1]["words"][0]["start"] - 1.5 * TICK), last + 0.5)
        s["end"] = last
    return scenes


def when(scene, item, default=0.0):
    """Hora de entrada do elemento: na palavra "on" (on: "preço#2" é a segunda vez), quando a palavra "after" termina ou "at" segundos após o corte."""
    key = "on" if "on" in item else "after"
    if key in item:
        word, _, nth = item[key].partition("#")
        hits = [w for w in scene["words"] if lipsync.plain(w["word"]) == lipsync.plain(word)]
        if len(hits) < int(nth or 1):
            raise StoryError(f"Cena {scene['id']}: a palavra “{item[key]}” não está na fala.")
        if key == "after":
            return snap(hits[int(nth or 1) - 1]["end"] + TICK + item.get("wait", 0))
        return max(scene["start"], snap(hits[int(nth or 1) - 1]["start"] - TICK / 2))
    return snap(scene["start"] + item.get("at", default))


def face(timing, story):
    """Rosto de cada tique: som + emoção da cena + reações + piscadas."""
    poses = json.loads((ROOT / "motion/poses.json").read_text(encoding="utf-8"))
    n = int(-(-timing["duration"] // TICK))
    sound = ["REST"] * n
    for v in timing["visemes"]:
        for i in range(round(v["start"] * 12), min(n, round(v["end"] * 12))):
            sound[i] = v["v"]
    mood = ["neutro"] * n
    out = []
    for s in story["scenes"]:
        marks = [(s["start"], s.get("emotion", "neutro"))] + [(when(s, m), m["to"]) for m in s.get("moods", [])]
        for at, name in marks:
            if name not in poses["emotions"]:
                raise StoryError(f"Cena {s['id']}: emoção desconhecida “{name}”. Use {', '.join(poses['emotions'])}.")
            for i in range(round(at * 12), min(n, round(s["end"] * 12))):
                mood[i] = name
    for v, m in zip(sound, mood):
        out.append(poses["emotions"][m].get(v) or poses["visemes"][v])
    closed, blink = 0, 0
    for i, v in enumerate(sound):       # pisca nas pausas, sem sorteio
        closed = closed + 1 if v == "REST" else 0
        if closed == 4 and i - blink > 30 and mood[i] != "surpreso":
            out[i] = poses["reactions"]["piscar"]
            blink = i
    for s in story["scenes"]:
        for r in s.get("reactions", []):
            if r["pose"] not in poses["reactions"]:
                raise StoryError(f"Cena {s['id']}: reação desconhecida “{r['pose']}”.")
            word, _, nth = r["after"].partition("#")
            hits = [w for w in s["words"] if lipsync.plain(w["word"]) == lipsync.plain(word)]
            if len(hits) < int(nth or 1):
                raise StoryError(f"Cena {s['id']}: a palavra “{r['after']}” não está na fala.")
            i = int(hits[int(nth or 1) - 1]["end"] * 12) + 1
            stop = min(n, i + round(r.get("hold", 0.6) * 12))
            while i < stop and sound[i] == "REST":      # a reação nunca cobre fala
                out[i] = poses["reactions"][r["pose"]]
                i += 1
    return out, poses["offsets"]


# ---------- elementos ----------

class Stage:
    """Junta o HTML e os movimentos de todas as cenas."""

    def __init__(self, out, base):
        self.out, self.base, self.moves, self.assets, self.n, self.used, self.slots = out, base, [], [], 0, {}, {}

    def uid(self, kind):
        self.n += 1
        return f"{kind}{self.n}"

    def set(self, sel, at, **props):
        self.moves.append(f"tl.set({json.dumps(sel)},{json.dumps(props)},{at:.4f});")

    def go(self, sel, at, dur, start, end):
        """Movimento em degraus de 1/12 s."""
        steps = max(1, round(dur * 12))
        self.moves.append(f"tl.fromTo({json.dumps(sel)},{json.dumps(start)},{json.dumps({**end, 'duration': round(dur, 4), 'ease': f'steps({steps})'})},{at:.4f});")

    def flow(self, sel, at, dur, start, end, ease="power3.out"):
        """Movimento contínuo: molduras, pontos e textos deslizam; só o personagem anda em degraus."""
        self.moves.append(f"tl.fromTo({json.dumps(sel)},{json.dumps(start)},{json.dumps({**end, 'duration': round(dur, 4), 'ease': ease})},{at:.4f});")

    def show(self, sel, at, scene):
        if at > scene["start"] + 0.001:
            self.set(sel, scene["start"], opacity=0)
            self.set(sel, at, opacity=1)

    def wipe(self, sel, at, dur=0.25):
        self.go(sel, at, dur, {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 -4% 0 0)"})

    # cada método devolve o HTML do elemento e agenda o movimento
    def title(self, s, e):
        """Palavra por palavra, na hora em que é dita. [[trecho]] vira tarja."""
        ident, spoken, k, cursor, parts = self.uid("title"), s["words"], 0, when(s, e), []
        for line in e["text"].split("\n"):
            bar = re.fullmatch(r"\[\[(.+)\]\]", line.strip())
            row = []
            for token in (bar[1] if bar else line).split():
                hit = next((j for j in range(k, len(spoken)) if lipsync.plain(spoken[j]["word"]) == lipsync.plain(token)), None) if not e.get("whole") else None
                if hit is not None:
                    cursor, k = max(when(s, e), snap(spoken[hit]["start"] - TICK / 2)), hit + 1
                wid = self.uid("w")
                row.append((wid, token, cursor))
            if bar:
                bid = self.uid("bar")
                self.wipe(f"#{bid}", row[0][2])
                parts.append(f'<div class="bar{" hot" if e.get("hot") else ""}" id="{bid}">{esc(bar[1])}</div>')
            else:
                for wid, _, at in row:
                    self.show(f"#{wid}", at, s)
                parts.append("<div>" + " ".join(f'<span class="w" id="{w}">{esc(t)}</span>' for w, t, _ in row) + "</div>")
        return f'<h2 class="el" id="{ident}" style="left:{e.get("x", 56)}px;top:{e.get("y", 360)}px;--size:{e.get("size", 112)}px">{"".join(parts)}</h2>'

    def text(self, s, e):
        ident = self.uid("text")
        self.show(f"#{ident}", when(s, e), s)
        return f'<p class="el body" id="{ident}" style="left:{e.get("x", 56)}px;top:{e["y"]}px;width:{e.get("w", 760)}px;--size:{e.get("size", 42)}px">{esc(e["text"])}</p>'

    def rule(self, s, e):
        ident = self.uid("rule")
        self.go(f"#{ident}", when(s, e), 0.33, {"scaleX": 0}, {"scaleX": 1})
        return f'<div class="el rule{" hot" if e.get("hot") else ""}" id="{ident}" style="left:{e.get("x", 56)}px;top:{e["y"]}px;width:{e.get("w", 120)}px"></div>'

    def picture(self, e):
        """Prepara a foto: preto e branco, contraste e, em "sky", o céu apagado."""
        source = str(e.get("id", "")).strip()
        if not source:
            raise StoryError("Toda foto leva o id de origem.")
        path = self.base / e["path"] if e.get("path") else photos.resolve(source)
        if not path or not Path(path).is_file():
            raise StoryError(f"Imagem {source} indisponível neste computador.")
        img = photos.open_image(path)
        img.thumbnail((2600, 2600))
        if e.get("mode") == "sky":
            black, white = e.get("levels", [10, 200])
            img = img.getchannel({"red": "R", "green": "G", "blue": "B"}[e.get("channel", "blue")]).point(
                lambda v: max(0, min(255, round((v - black) * 255 / (white - black)))))
        elif not e.get("color"):
            img = ImageOps.grayscale(img)
        img = ImageEnhance.Brightness(ImageEnhance.Contrast(img.convert("RGB")).enhance(e.get("contrast", 1.08))).enhance(e.get("light", 1))
        name = f"assets/{self.uid('foto')}.jpg"
        img.save(self.out / name, "JPEG", quality=90)
        self.used.setdefault("photos", []).append(source)
        return name

    def photo(self, s, e):
        ident, (x, y, w, h), at = self.uid("photo"), e["box"], when(s, e)
        name, (fx, fy) = self.picture(e), e.get("focus", [50, 50])
        cut = "clip-path:polygon(" + ",".join(f"{a}% {b}%" for a, b in e["cut"]) + ");" if "cut" in e else ""
        mask = "mask-image:linear-gradient(to bottom,transparent,#000 24%,#000 78%,transparent);" if e.get("mode") == "fade" else ""
        if e.get("mode") == "sky":
            mask = "mask-image:linear-gradient(to bottom,#000 86%,transparent);"
        self.show(f"#{ident}", at, s)
        if "slide" in e:            # entra deslizando de fora: [dx, dy]
            self.go(f"#{ident}", at, 0.33, {"x": e["slide"][0], "y": e["slide"][1]}, {"x": 0, "y": 0})
        zoom = e.get("zoom", [1.06, 1.2])
        pan = e.get("pan", 34 if self.n % 2 else -34)      # nenhuma foto fica parada
        start = {"scale": zoom[0], "x": 0}
        self.set(f"#{ident} img", s["start"], **start)
        begin = when(s, {"on": e["zoomOn"]}) if "zoomOn" in e else at
        span = max(TICK, min(e.get("zoomFor", 99), s["end"] - begin))
        self.go(f"#{ident} img", begin, span, start, {"scale": zoom[1], "x": pan if zoom[1] > 1.05 else 0})
        blend = "sky" if e.get("mode") == "sky" else ""
        return (f'<div class="el photo {blend}{" dots" if e.get("dots") else ""}" id="{ident}" data-layout-allow-overflow style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{cut}{mask}">'
                f'<img src="{name}" alt="" style="object-position:{fx}% {fy}%;transform-origin:{fx}% {fy}%"></div>')

    def strike(self, s, e):
        """Lista em que cada linha entra na palavra dita e é riscada depois."""
        ident, rows = self.uid("strike"), []
        for item in e["items"]:
            row, line = self.uid("row"), self.uid("line")
            self.show(f"#{row}", when(s, item), s)
            self.go(f"#{line}", when(s, {"on": item["cross"]}) + 0.0 if "cross" in item else when(s, item) + 0.5, 0.25, {"scaleX": 0}, {"scaleX": 1})
            rows.append(f'<div id="{row}">{esc(item["text"])}<u id="{line}"></u></div>')
        return f'<div class="el strike" id="{ident}" style="left:{e.get("x", 56)}px;top:{e["y"]}px;--size:{e.get("size", 100)}px">{"".join(rows)}</div>'

    def diagram(self, s, e):
        """Uma ideia no centro e o que ela organiza em volta."""
        cx, cy = e["center"]
        core, parts, lines = self.uid("node"), [], []
        self.show(f"#{core}", when(s, e), s)
        for item in e["nodes"]:
            node, line, at = self.uid("node"), self.uid("line"), when(s, item)
            x, y = item["at_px"]
            length = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            lines.append(f'<line id="{line}" x1="{cx}" y1="{cy}" x2="{x}" y2="{y}" stroke="currentColor" stroke-width="4" stroke-dasharray="{length:.0f}"/>')
            self.go(f"#{line}", at, 0.25, {"strokeDashoffset": round(length)}, {"strokeDashoffset": 0})
            self.show(f"#{node}", at + TICK, s)
            parts.append(f'<div class="node" id="{node}" style="left:{x}px;top:{y}px;translate:-50% -50%;font-size:{e.get("size", 46)}px">{esc(item["text"])}</div>')
        return (f'<svg class="el" style="left:0;top:0" width="{W}" height="{H}">{"".join(lines)}</svg>{"".join(parts)}'
                f'<div class="node core" id="{core}" style="left:{cx}px;top:{cy}px;translate:-50% -50%;font-size:{e.get("coreSize", 74)}px">{esc(e["text"])}</div>')

    def tag(self, s, e):
        ident, at = self.uid("tag"), when(s, e)
        self.show(f"#{ident}", at, s)
        self.go(f"#{ident}", at, 0.25, {"rotation": e.get("rot", -6) - 14, "y": -40}, {"rotation": e.get("rot", -6), "y": 0})
        return f'<div class="el tag" id="{ident}" style="left:{e["x"]}px;top:{e["y"]}px;font-size:{e.get("size", 80)}px">{esc(e["text"])}</div>'

    def echo(self, s, e):
        """A mesma frase repetida até encher a tela."""
        ident, at, rows = self.uid("echo"), when(s, e), []
        for k in range(e.get("rows", 8)):
            row = self.uid("row")
            self.show(f"#{row}", at + k * TICK, s)
            rows.append(f'<div id="{row}" style="margin-left:{-60 * (k % 3)}px;opacity:{1 if k == e.get("solid", 0) else .22}">{esc((e["text"] + "  ") * 3)}</div>')
            # a opacidade própria de cada linha volta quando ela aparece
            if at + k * TICK > s["start"] + 0.001:
                self.set(f"#{row}", at + k * TICK, opacity=1 if k == e.get("solid", 0) else 0.22)
        return f'<div class="el echo" id="{ident}" data-layout-allow-overflow style="left:{e.get("x", -30)}px;top:{e["y"]}px;--size:{e.get("size", 150)}px">{"".join(rows)}</div>'

    def insert(self, s, e):
        """Imagem recortada da biblioteca ou gerada. Entra seca e balança como papel."""
        path = Path(e["path"]).expanduser()
        path = path if path.is_absolute() else self.base / path
        if not path.is_file():
            raise StoryError(f"Insert não encontrado: {path}")
        if not e.get("source"):
            raise StoryError(f"Insert {path.name}: informe a origem em “source”.")
        ident, at = self.uid("insert"), when(s, e)
        with Image.open(path) as img:
            img = img.convert("RGBA")
            if not e.get("color"):      # meme e foto de fora entram na paleta da marca
                img = Image.merge("RGBA", [ImageOps.autocontrast(ImageOps.grayscale(img.convert("RGB")), 1)] * 3 + [img.getchannel("A")])
            img.thumbnail((1600, 1600))
            name = f"assets/{ident}.png"
            img.save(self.out / name)
        self.used.setdefault("inserts", []).append({"file": path.name, "source": e["source"], "generated": bool(e.get("generated"))})
        rot = e.get("rot", 0)
        self.show(f"#{ident}", at, s)
        self.go(f"#{ident}", at, 0.25, {"y": e.get("drop", -120), "rotation": rot + 8}, {"y": 0, "rotation": rot})
        k, t = 0, at + 0.5
        while t < s["end"] - TICK:
            k += 1
            self.set(f"#{ident}", snap(t), rotation=rot + (1.5 if k % 2 else -1.5))
            t += 0.5
        cut = "clip-path:polygon(" + ",".join(f"{a}% {b}%" for a, b in e["cut"]) + ")" if "cut" in e else ""
        return f'<img class="el" id="{ident}" src="{name}" alt="" style="left:{e["x"]}px;top:{e["y"]}px;width:{e["w"]}px;{cut}">'

    def footage(self, e, path, ident, w, h, length):
        """Prepara o vídeo de apoio: recorte, tom, 12 quadros por segundo no broll e quadros cheios na moldura."""
        if not path.is_file():
            raise StoryError(f"Vídeo não encontrado: {path}")
        if not e.get("source"):
            raise StoryError(f"Vídeo {path.name}: informe a origem em “source”.")
        name = f"assets/{ident}.mp4"
        tone = "" if e.get("color") else "hue=s=0,eq=contrast=1.12,"
        if e.get("light", 1) != 1:
            tone += f"colorchannelmixer=rr={e['light']}:gg={e['light']}:bb={e['light']},"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-ss", str(e.get("from", 0)), "-i", str(path), "-t", f"{length:.4f}", "-an",
                        "-vf", f"{tone}scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},{"" if e["type"] == "frame" else "fps=12,"}fps=30,format=yuv420p",
                        "-c:v", "libx264", "-crf", "18", "-g", "15", str(self.out / name)], check=True, env={**os.environ, "PATH": lipsync.PATH})
        self.used.setdefault("inserts", []).append({"file": path.name, "source": e["source"], "generated": bool(e.get("generated"))})
        return name

    def broll(self, s, e):
        """Vídeo de apoio: mudo, em preto e branco, a 12 quadros por segundo como o personagem."""
        path = Path(e["path"]).expanduser()
        path = path if path.is_absolute() else self.base / path
        if not path.is_file():
            raise StoryError(f"B-roll não encontrado: {path}")
        if not e.get("source"):
            raise StoryError(f"B-roll {path.name}: informe a origem em “source”.")
        ident, (x, y, w, h), at = self.uid("broll"), e["box"], when(s, e)
        name = self.footage(e, path, ident, w, h, s["end"] - at)
        length = round(s["end"] - at, 4)
        cut = "clip-path:polygon(" + ",".join(f"{a}% {b}%" for a, b in e["cut"]) + ")" if "cut" in e else ""
        if e.get("mode") == "fade":
            cut += ";mask-image:linear-gradient(to bottom,transparent,#000 24%,#000 78%,transparent)"
        return (f'<video id="{ident}" class="clip el" src="{name}" muted playsinline data-start="{at:.4f}" data-duration="{length:.4f}" data-track-index="0" '
                f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:cover;{cut}"></video>')

    def frame(self, s, e):
        """Moldura do KV: imagem ou vídeo em passe-partout, com etiqueta. Em "full" vira cartaz: ponta a ponta, com letra grande."""
        full = bool(e.get("full"))
        ident, (x, y, w, h), at = self.uid("frame"), e["box"], when(s, e)
        fx, fy = e.get("focus", [50, 50])
        source = Path(e["path"]).expanduser() if e.get("path") else None
        if source and source.suffix.lower() in VIDEO:
            length, name = round(s["end"] - at, 4), self.footage(e, source, ident, w, h, s["end"] - at)
            media = f'<video id="{ident}m" class="clip" src="{name}" muted playsinline data-start="{at:.4f}" data-duration="{length:.4f}" data-track-index="0"></video>'
        else:
            if source and not e.get("source"):
                raise StoryError(f"Moldura {source.name}: informe a origem em “source”.")
            name = self.picture({**e, "id": e.get("id") or f"arquivo:{source.name if source else ''}"})
            media = f'<img id="{ident}m" src="{name}" alt="" style="object-fit:{e.get("fit", "cover")};object-position:{fx}% {fy}%">'
        closed = {"baixo": "inset(100% 0 0 0)", "cima": "inset(0 0 100% 0)", "lado": "inset(0 100% 0 0)", "direita": "inset(0 0 0 100%)"}[e.get("enter", "baixo")]
        self.flow(f"#{ident} .mat", at, 0.4 if full else 0.6, {"clipPath": closed}, {"clipPath": "inset(0% 0% 0% 0%)"})
        zoom = e.get("zoom", [1.22, 1.06])
        self.flow(f"#{ident} .win", at, 0.95, {"scale": zoom[0]}, {"scale": zoom[1]}, "power2.out")
        drift = max(0.1, s["end"] - at)
        self.flow(f"#{ident} .drift", at, drift, {"x": 0, "scale": 1}, {"x": e.get("pan", 18 if self.n % 2 else -18), "scale": 1.07}, "sine.inOut")
        slot = (s["id"], x, y)
        if self.slots.get(slot):      # a moldura nova cobre a antiga: a etiqueta de baixo sai junto
            self.flow(f"#{self.slots[slot]} .tab", at, 0.2, {"opacity": 1}, {"opacity": 0})
        self.slots[slot] = ident if e.get("label") else None
        tab = ""
        if e.get("label"):
            self.flow(f"#{ident} .tab", at + (0.12 if full else 0.28), 0.3 if full else 0.42, {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0% 0 0)"})
            text = "".join(f"<span>{esc(line)}</span>" for line in e["label"].split("\n")) if full else esc(e["label"])
            tab = f'<div class="tab{" hot" if e.get("hot") else ""}"{f" style=--size:{e['size']}px" if e.get("size") else ""}>{text}</div>'
        return (f'<div class="el frame{" full" if full else ""}" id="{ident}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="mat"><div class="glass">'
                f'<div class="win"><div class="drift">{media}</div></div></div></div>{tab}</div>')

    def points(self, s, e):
        """Lista numerada: cada ponto desliza para o lugar na palavra em que é dito."""
        ident, rows = self.uid("points"), []
        for k, item in enumerate(e["items"], 1):
            row = self.uid("point")
            self.flow(f"#{row}", when(s, item), 0.5, {"x": -46, "opacity": 0}, {"x": 0, "opacity": 1})
            rows.append(f'<li id="{row}"><b>{esc(item.get("mark", k))}</b><span>{esc(item["text"])}</span></li>')
        return f'<ol class="el points" id="{ident}" style="left:{e.get("x", 56)}px;top:{e["y"]}px;width:{e.get("w", 968)}px;--size:{e.get("size", 50)}px;--gap:{e.get("gap", 26)}px">{"".join(rows)}</ol>'

    def ficha(self, s, e):
        """Receita para pausar e tirar print: foto, o que precisa e como faz. Cobre a cena e fica parada até o corte."""
        at = when(s, e)
        if s["end"] - at < 1.4:
            raise StoryError(f"Cena {s['id']}: a ficha fica só {s['end'] - at:.1f} s na tela. É 1,4 segundo, no mínimo, para dar tempo de pausar.")
        if not 1 <= len(e["needs"]) <= 6 or not 1 <= len(e["steps"]) <= 4:
            raise StoryError(f"Cena {s['id']}: a ficha leva até 6 ingredientes e até 4 passos.")
        ident, name, (fx, fy) = self.uid("ficha"), self.picture(e), e.get("focus", [50, 50])
        self.flow(f"#{ident}", at, 0.33, {"clipPath": "inset(100% 0 0 0)"}, {"clipPath": "inset(0% 0 0 0)"})
        needs, steps = ("".join(f"<li>{esc(t)}</li>" for t in e[k]) for k in ("needs", "steps"))
        return (f'<div class="el ficha" id="{ident}"><div class="nome"><b>{esc(e["title"])}</b>{f"<i>{esc(e['mark'])}</i>" if e.get("mark") else ""}</div>'
                f'<img src="{name}" alt="" style="object-position:{fx}% {fy}%"><div class="cols"><div><h3>Precisa</h3><ul>{needs}</ul></div>'
                f'<div><h3>Faz</h3><ol>{steps}</ol></div></div><p class="print">Pausa e printa</p></div>')

    def source(self, s, e):
        ident = self.uid("source")
        self.flow(f"#{ident}", when(s, e), 0.4, {"opacity": 0}, {"opacity": 1})
        return f'<p class="el source{" tarja" if e.get("bar") else ""}" id="{ident}" style="left:{e.get("x", 56)}px;top:{e["y"]}px;width:{e.get("w", 900)}px">{esc(e["text"])}</p>'

    def number(self, s, e):
        if not e.get("source"):
            raise StoryError(f"Cena {s['id']}: todo número leva fonte.")
        ident = self.uid("number")
        self.wipe(f"#{ident}", when(s, e), 0.33)
        return (f'<div class="el number" id="{ident}" style="left:{e.get("x", 56)}px;top:{e["y"]}px;--size:{e.get("size", 380)}px">{esc(e["text"])}</div>'
                f'<p class="el source" style="left:{e.get("x", 56)}px;top:{e["y"] + e.get("size", 380)}px">Fonte: {esc(e["source"])}</p>')

    def signature(self, s, e):
        ident, tone = self.uid("sig"), "white" if s.get("theme", "ink") == "ink" else "black"
        self.wipe(f"#{ident}", when(s, e), 0.75)
        return f'<img class="el" id="{ident}" src="assets/signature-{tone}.png" alt="Assinatura de Lierson" style="left:{e.get("x", 56)}px;top:{e["y"]}px;width:{e.get("w", 620)}px">'


def is_footage(e):
    return e["type"] == "broll" or e["type"] == "frame" and Path(e.get("path") or "").suffix.lower() in VIDEO


def uncovered(scenes, total):
    """Fala sem imagem, imagem parada por tempo demais, cor e preto e branco sem equilíbrio, pouco vídeo de verdade."""
    out, marks = [], []
    for s in scenes:
        entries = sorted(when(s, e) for e in s.get("elements", []) if e["type"] in IMAGES)
        if not entries:
            out.append({"scene": s["id"], "say": s["say"], "why": "sem insert ou b-roll"})
        elif entries[0] - s["start"] > 2.5:
            out.append({"scene": s["id"], "why": f"{entries[0] - s['start']:.1f} s de fala antes da primeira imagem"})
        marks += [(t, s["id"]) for t in entries]
    for (a, scene), (b, _) in zip(marks, marks[1:] + [(total, "")]):
        if b - a > HOLD:
            out.append({"scene": scene, "from": a, "to": b, "why": f"a mesma imagem por {b - a:.1f} s"})
    used = [e for s in scenes for e in s.get("elements", []) if e["type"] in IMAGES]
    color = sum(bool(e.get("color")) for e in used)
    if used and abs(2 * color - len(used)) > max(1, 0.2 * len(used)):
        out.append({"scene": "vídeo todo", "why": f"{color} imagens em cor e {len(used) - color} em preto e branco, falta equilíbrio"})
    footage = sum(is_footage(e) for e in used)
    if footage < int(total // FOOTAGE):
        out.append({"scene": "vídeo todo", "why": f"{footage} b-roll em vídeo, precisa de {int(total // FOOTAGE)}"})
    return out


def host_moves(stage, scenes):
    """Posição por cena, aproximações e um salto curto nas palavras fortes."""
    def place(spot):
        x, y, size = SPOTS[spot] if isinstance(spot, str) else spot
        k = size / 640
        # transform-origin 50% 80%: compensa para que x e y sejam o canto do quadro
        return {"x": round(x + 320 * (k - 1), 1), "y": round(y + 512 * (k - 1), 1), "scale": round(k, 4)}
    for s in scenes:
        h = s.get("host") or {}
        spot = h.get("spot", "canto")
        if not h or not isinstance(spot, list) and spot not in SPOTS:
            raise StoryError(f"Cena {s['id']}: o personagem precisa estar em cena durante a fala (host.spot).")
        here = place(spot)
        enter = h.get("enter", "corte")
        if enter == "lado":
            side = -900 if here["x"] < 300 else 900
            stage.go("#hostmove", s["start"], 0.33, {**here, "x": here["x"] + side, "rotation": -8}, {**here, "rotation": 0})
        elif enter == "baixo":
            stage.go("#hostmove", s["start"], 0.33, {**here, "y": here["y"] + 900, "rotation": 0}, {**here, "rotation": 0})
        else:
            stage.set("#hostmove", s["start"], **here, rotation=0)
        for m in h.get("moves", []):
            at, to = when(s, m), place(m["spot"])
            stage.moves.append(f"tl.to('#hostmove',{json.dumps({**to, 'duration': 0.25, 'ease': 'steps(3)'})},{at:.4f});")
            here = to
        for word in h.get("beats", []):
            at = when(s, {"on": word})
            stage.set("#hostmove", at, rotation=h.get("tilt", -5))
            stage.set("#hostmove", at + 3 * TICK, rotation=0)


# ---------- montagem ----------

def validate(story):
    if not story.get("topic") or len(story["topic"]) > 30:
        raise StoryError("“topic” é obrigatório e tem até 30 caracteres.")
    if len(story.get("scenes", [])) < 2:
        raise StoryError("O Reel precisa de pelo menos duas cenas.")
    seen = {}
    for s in story["scenes"]:
        if not s.get("say", "").strip():
            raise StoryError(f"Cena {s.get('id')}: falta a fala (“say”).")
        for e in s.get("elements", []):
            if e.get("type") not in KINDS:
                raise StoryError(f"Cena {s['id']}: elemento desconhecido “{e.get('type')}”. Use {', '.join(KINDS)}.")
            if e["type"] == "photo":
                if e.get("id") in seen and seen[e["id"]] != s["id"]:
                    raise StoryError(f"Cenas {seen[e['id']]} e {s['id']}: mesma fotografia ({e['id']}).")
                seen[e.get("id")] = s["id"]
    if not story.get("test") and not re.search(r"\b(manda|envia|compartilh|marca)", story["scenes"][-1]["say"], re.I):
        raise StoryError("A última cena pede compartilhamento.")


def build(story_file, out, audio=None, sprites=None, gsap=None):
    story = json.loads(story_file.read_text(encoding="utf-8"))
    validate(story)
    brand = json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))
    who = brand["attribution"]
    script = " ".join(s["say"] for s in story["scenes"])
    timing = lipsync.analyse(audio, script, story_file.parent / ".transcricoes")
    scenes = schedule(story, timing)
    bare = uncovered(scenes, timing["duration"])
    if audio and bare and not story.get("test"):
        raise StoryError("Imagens fora da regra: " + "; ".join(f"{b['scene']} ({b['why']})" for b in bare))

    if ((out / "index.html").exists() or (out / "assets").exists()) and not (out / "motion-report.json").exists():
        raise StoryError(f"{out} tem outro projeto. Escolha outra pasta.")
    out.mkdir(parents=True, exist_ok=True)
    (out / "motion-report.json").write_text('{"finalApproved": false, "status": "incompleto"}\n', encoding="utf-8")   # marca a pasta como nossa
    shutil.rmtree(out / "assets", ignore_errors=True)
    (out / "assets/fonts").mkdir(parents=True)
    for font in (ROOT / "assets/fonts").glob("*.woff2"):
        shutil.copy2(font, out / "assets/fonts")
    shutil.copy2(ROOT / "assets/textures/concreto.jpg", out / "assets")
    for tone in ("black", "white"):
        shutil.copy2(ROOT / f"assets/signature/signature-{tone}.png", out / "assets")
    shutil.copy2(gsap or STUDIO / "gsap/dist/gsap.min.js", out / "assets/gsap.min.js")

    stage, sections = Stage(out, story_file.parent), []
    total = timing["duration"]
    for s in scenes:
        inner = "".join(getattr(stage, e["type"])(s, e) for e in s.get("elements", []))
        theme = s.get("theme", "ink")
        base = s.get("footer") or ("ink" if theme == "ink" else "paper")
        header = f'<div class="top"{" style=--top:var(--paper)" if s.get("header") == "claro" else ""}><b>{esc(who["handle"])}</b><span>{esc(who["site"])}</span><i>{esc(story["topic"])}</i></div>'
        tone = "white" if base in ("ink", "claro") else "black"
        footer = (f'<div class="foot"{" style=--base:var(--paper)" if base == "claro" else ""}><p><strong>{esc(who["name"])}</strong>{esc(who["descriptor"])}</p>'
                  f'<img src="assets/signature-{tone}.png" alt="Assinatura"></div>')
        ground = '<div class="ground" data-layout-allow-overflow></div>' if theme == "paper" else ""
        timed = f'data-start="{s["start"]:.4f}" data-duration="{s["end"] - s["start"]:.4f}" data-track-index="1"'
        if any(is_footage(e) for e in s.get("elements", [])):    # vídeo não pode ficar dentro de cena com tempo próprio
            timed = ""
            stage.set(f"#{s['id']}", 0, autoAlpha=int(s["start"] == 0))
            if s["start"]:
                stage.set(f"#{s['id']}", s["start"], autoAlpha=1)
            if s["end"] < total:
                stage.set(f"#{s['id']}", s["end"], autoAlpha=0)
        sections.append(f'<section id="{esc(s["id"])}" class="{"clip " if timed else ""}scene {theme}" {timed}>{ground}{inner}{header}{footer}</section>')

    # personagem: todas as poses empilhadas, uma visível por vez
    frames, offsets = face(timing, story)
    files = {e["id"]: e["file"] for e in json.loads((ROOT / "motion/character-catalog.json").read_text(encoding="utf-8"))}
    folder = sprites_folder(sprites)
    order = sorted(set(frames))
    images = []
    for ident in order:
        shutil.copy2(folder / files[ident], out / "assets" / f"{ident}.png")
        dx, dy = offsets[ident]
        images.append(f'<img id="{ident}" src="assets/{ident}.png" alt="" style="left:{dx}px;top:{dy}px">')
    previous = None
    for i, ident in enumerate(frames):
        if ident != previous:
            if previous:
                stage.set(f"#{previous}", i / 12, opacity=0)
            stage.set(f"#{ident}", i / 12, opacity=1)
            previous = ident
    host_moves(stage, scenes)

    caps = "".join(f'<div class="clip cap" id="cap{i}" data-start="{c["start"]:.3f}" data-duration="{max(.1, min(c["end"], total) - c["start"]):.3f}" data-track-index="3"><span>{esc(c["text"])}</span></div>'
                   for i, c in enumerate(timing["captions"], 1))
    sound = ""
    if audio:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", str(out / "assets/narracao.wav")],
                       check=True, env={**os.environ, "PATH": lipsync.PATH})
        sound = f'<audio id="voz" src="assets/narracao.wav" data-start="0" data-duration="{total:.3f}" data-track-index="4" data-volume="1"></audio>'
    for k, a in enumerate(story.get("audio", []), 1):
        source = Path(a["path"]).expanduser()
        if not source.is_file():
            raise StoryError(f"Som não encontrado: {source}")
        shutil.copy2(source, out / "assets" / f"som{k}{source.suffix}")
        start = when(next(s for s in scenes if s["id"] == a["scene"]), a) if "scene" in a else a.get("at", 0)
        length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(source)], check=True,
                                      capture_output=True, text=True, env={**os.environ, "PATH": lipsync.PATH}).stdout)
        volume = a.get("volume", 0.3) * (1 if audio or not a.get("bed") else 2)
        sound += f'<audio id="som{k}" src="assets/som{k}{source.suffix}" data-start="{start:.3f}" data-duration="{min(a.get("for", length), length, total - start):.3f}" data-track-index="{4 + k}" data-volume="{min(1, volume)}"></audio>'
        stage.used.setdefault("audio", []).append(source.name)

    css = tokens.css(brand) + (ROOT / "templates/reel.css").read_text(encoding="utf-8")
    page = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width={W}, height={H}"><title>{esc(story["topic"])}</title>'
            f'<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.4f}" data-width="{W}" data-height="{H}" data-fps="30">'
            + "\n".join(sections) +
            f'\n<div id="host" class="clip" data-start="0" data-duration="{total:.4f}" data-track-index="2"><div id="hostmove">{"".join(images)}</div></div>\n{caps}\n{sound}</div>'
            "<script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});\n" + "\n".join(stage.moves) +
            '\nwindow.__timelines["main"]=tl;</script></body></html>')
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({"id": out.name, "name": story["topic"]}, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    report = {"topic": story["topic"], "duration": total, "voice": bool(audio), "lipSync": timing["method"], "scriptAgreement": timing["scriptAgreement"],
              "finalApproved": False, "scenes": [{k: s[k] for k in ("id", "start", "end")} for s in scenes], "poses": len(order),
              "mouthChanges": sum(a != b for a, b in zip(frames, frames[1:])), "captions": len(timing["captions"]), "used": stage.used, "withoutImage": bare,
              "review": ["sincronia", "expressões", "legendas", "áreas seguras", "português", "aprovação de Lierson"]}
    (out / "motion-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def hyperframes(*args):
    return subprocess.run([str(STUDIO / ".bin/hyperframes"), *map(str, args)], env={**os.environ, "PATH": lipsync.PATH})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("storyboard", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--audio", type=Path)
    p.add_argument("--sprites", type=Path)
    p.add_argument("--gsap", type=Path)
    p.add_argument("--render", action="store_true")
    a = p.parse_args()
    try:
        r = build(a.storyboard, a.output, a.audio, a.sprites, a.gsap)
    except StoryError as err:
        raise SystemExit(f"Storyboard reprovado: {err}")
    print(f"{r['duration']} s, {len(r['scenes'])} cenas, {r['poses']} poses, {r['mouthChanges']} trocas. " + ("" if r["voice"] else "PRÉVIA SEM VOZ: não é entrega final."))
    for b in json.loads((a.output / "motion-report.json").read_text(encoding="utf-8"))["withoutImage"]:
        print(f"IMAGENS  {b['scene']}: {b['why']}")
    if a.render:
        raise SystemExit(hyperframes("render", a.output, "--fps", "30", "-o", a.output / ("reel.mp4" if r["voice"] else "previa-sem-voz.mp4")).returncode)
