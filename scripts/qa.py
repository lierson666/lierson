"""Controle de qualidade do KV: texto, autoria, composição, paleta, contraste e fotos repetidas."""
import base64
import colorsys
import io
import re

import numpy as np
from PIL import Image, ImageOps

from tokens import ROOT

EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B55]")
SHARE = re.compile(r"\b(compartilh|mand[ae]|envi[ae]|encaminh|repass)", re.I)
MAX_ACCENT = 0.12


def check_copy(doc):
    out, slides = [], doc["slides"]
    for i, s in enumerate(slides, 1):
        if not s.get("title", "").strip():
            out.append(f"Slide {i}: sem título")
        text = "\n".join([s.get("title", ""), s.get("body", ""), s.get("figure", "")] + [t for row in s.get("items", []) for t in row])
        if EMOJI.search(text):
            out.append(f"Slide {i}: emoji decorativo")
        if re.search(r"PREENCHER|lorem ipsum|TODO", text):
            out.append(f"Slide {i}: texto provisório")
        if re.search(r" {2,}| [,.;:!?]", text):
            out.append(f"Slide {i}: espaço indevido")
        if '"' in text:
            out.append(f"Slide {i}: use aspas tipográficas")
        if s.get("layout") == "data" and not s.get("source", "").strip():
            out.append(f"Slide {i}: dado sem fonte")
    if len(slides) > 1:
        last = f"{slides[-1].get('title', '')} {slides[-1].get('body', '')}"
        if not SHARE.search(last):
            out.append("Último slide sem pedido explícito de compartilhamento")
    return out


def check_color(doc):
    """Foto em cor é só para comida e alterna com preto e branco: nunca em dois slides seguidos nem na peça toda."""
    colored = [any(p.get("color") for p in s.get("photos", [s])) for s in doc["slides"]]
    out = [f"Slides {i} e {i + 1}: duas fotos em cor seguidas" for i in range(1, len(colored)) if colored[i - 1] and colored[i]]
    for i, s in enumerate(doc["slides"], 1):
        out += [f"Slide {i}: foto em cor não funde com o papel, tire mode sky" for p in s.get("photos", [s]) if p.get("color") and p.get("mode") == "sky"]
    return out


# ---------- fotografias ----------

def _gray(image, side):
    w, h = image.size
    k = side / max(w, h)
    return np.asarray(image.convert("L").resize((max(1, round(w * k)), max(1, round(h * k))), Image.BILINEAR), dtype=np.float32)


def _correlate(template, field):
    """Maior correlação normalizada do modelo no campo e a posição em que ocorre."""
    th, tw = template.shape
    if th > field.shape[0] or tw > field.shape[1]:
        return 0.0, (0, 0)
    win = np.lib.stride_tricks.sliding_window_view(field, (th, tw))
    shape = win.shape[:2]
    win = win.reshape(-1, th * tw)
    t = (template - template.mean()).ravel()
    win = win - win.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(win, axis=1) * np.linalg.norm(t)
    score = np.where(norm > 1e-3, win @ t / np.maximum(norm, 1e-3), 0)
    best = int(score.argmax())
    return float(score[best]), np.unravel_index(best, shape)


def _edges(gray):
    gy, gx = np.gradient(gray)
    return np.hypot(gx, gy)


def same_photo(a, b, coarse=0.88, fine=0.72):
    """Detecta a mesma foto mesmo recortada, reduzida, espelhada ou em outro tratamento.

    A busca grossa acha onde o miolo de uma imagem poderia estar na outra; a fina
    compara contornos ali, o que descarta cenas apenas parecidas em luz.
    """
    zoom = 3
    for x, y in ((a, b), (b, a)):
        w, h = x.size
        core = x.crop((int(w * .2), int(h * .2), int(w * .8), int(h * .8)))
        for flip in (False, True):
            target = ImageOps.mirror(y) if flip else y
            field, detail = _gray(target, 72), _edges(_gray(target, 72 * zoom))
            for side in (12, 14, 16, 18, 21, 24, 28, 32, 37, 40, 43):
                score, (r, c) = _correlate(_gray(core, side), field)
                if score < coarse:
                    continue
                for fine_side in range(int(side * zoom * .92), int(side * zoom * 1.09) + 1, 2):
                    t = _edges(_gray(core, fine_side))
                    r0, c0 = max(0, r * zoom - 6), max(0, c * zoom - 6)
                    if _correlate(t, detail[r0:r0 + t.shape[0] + 12, c0:c0 + t.shape[1] + 12])[0] >= fine:
                        return True
    return False


# ---------- slide renderizado ----------

FIT_JS = """() => {
  const s = document.querySelector('.slide'), t = document.querySelector('.text');
  const cell = t.getBoundingClientRect();
  const over = () => [...t.querySelectorAll('h1,p,.figure,dd,dt,.source')].some(e => {
      const r = document.createRange(); r.selectNodeContents(e);
      const b = r.getBoundingClientRect();
      return b.right > cell.right + 1 || b.left < cell.left - 1 || e.getBoundingClientRect().bottom > cell.bottom + 1 || e.getBoundingClientRect().top < cell.top - 1;
    });
  let k = 1;
  while (over() && k > .72) { k = Math.round((k - .04) * 100) / 100; s.style.setProperty('--fit', k); }
  return over() ? 0 : k;
}"""

DOM_JS = """() => {
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const q = s => document.querySelector(s);
  // A caixa da fonte é mais alta que a tarja: mede só o que está dentro dela.
  const clip = (n, b) => { const s = n.parentElement.closest('.bar span'), c = s ? s.getBoundingClientRect() : b;
    return [Math.max(b.left, c.left), Math.max(b.top, c.top), Math.min(b.right, c.right), Math.min(b.bottom, c.bottom)]; };
  const texts = [];
  const walk = document.createTreeWalker(q('.slide'), NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const n = walk.currentNode; if (!n.textContent.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const c = getComputedStyle(n.parentElement);
    texts.push({text: n.textContent.trim().slice(0, 40), color: c.color, size: parseFloat(c.fontSize), weight: parseInt(c.fontWeight),
      inMain: !!n.parentElement.closest('main'), rects: [...r.getClientRects()].map(b => clip(n, b))});
  }
  const sig = q('.signature');
  return {handle: q('.handle').textContent, handleBox: box(q('.handle')), site: q('.site').textContent, siteBox: box(q('.site')), labelBox: box(q('.label')), credit: q('.credit').innerText.replace(/\\s+/g, ' ').trim(),
    creditBox: box(q('.credit')), sigBox: box(sig), sigSrc: sig.src, sigRatio: sig.naturalWidth / sig.naturalHeight,
    dark: q('.slide').matches('.dark,.monument'), photos: [...document.querySelectorAll('.photo')].map(e => ({box: box(e), bleed: e.matches('.bleed,.free')})),
    broken: [...document.images].filter(i => !i.naturalWidth).length, fonts: [...document.fonts].filter(f => f.status === 'error').length, texts};
}"""


def fit(page):
    """Reduz o corpo do texto até caber na célula. Retorna 0 se não couber com dignidade."""
    return page.evaluate(FIT_JS)


def luminance(rgb):
    c = np.asarray(rgb, dtype=np.float64) / 255
    c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722])


def ratio(a, b):
    hi, lo = np.maximum(a, b), np.minimum(a, b)
    return (hi + .05) / (lo + .05)


def _worst(background, rect, color, scale):
    x0, y0, x1, y1 = (int(max(0, v) * scale) for v in rect)
    patch = background[y0:y1, x0:x1].reshape(-1, 3)
    # Percentil 5: ignora ruído de grão, mas reprova qualquer área clara relevante sob a letra.
    return float(np.percentile(ratio(luminance(patch), luminance(color)), 5)) if len(patch) else 99.0


def _overlap(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def accent_share(pixels, accent):
    """Fração de pixels no laranja oficial e fração de qualquer outra cor."""
    px = pixels.reshape(-1, 3).astype(np.int16)
    colored = px[(px.max(1) - px.min(1)) > 40]
    if not len(colored):
        return 0.0, 0.0
    hue = colorsys.rgb_to_hsv(*[int(accent[i:i + 2], 16) / 255 for i in (1, 3, 5)])[0]
    f = colored / 255.0
    mx, mn = f.max(1), f.min(1)
    d, (r, g, b) = mx - mn, f.T
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    ok = np.abs((h - hue + .5) % 1 - .5) < 8 / 360
    return float(ok.sum() / len(px)), float((~ok).sum() / len(px))


def check_slide(page, png, brand, size, scale):
    out, d, who = [], page.evaluate(DOM_JS), brand["attribution"]
    w, h = size
    shot = Image.open(png).convert("RGB")
    if shot.size != (w * scale, h * scale):
        out.append(f"dimensão {shot.size}, esperado {(w * scale, h * scale)}")
    if not float(page.evaluate("getComputedStyle(document.querySelector('.slide')).getPropertyValue('--fit')")) or page.evaluate(FIT_JS) == 0:
        out.append("texto não cabe na composição")
    if d["broken"] or d["fonts"]:
        out.append("imagem ou fonte não carregou")

    if d["handle"] != who["handle"] or d["handleBox"][0] > w * .15 or d["handleBox"][1] > h * .2:
        out.append("@lierson ausente ou fora do canto superior esquerdo")
    s, a = d["siteBox"], d["handleBox"]
    if d["site"] != who["site"] or s[0] < a[2] or s[2] > d["labelBox"][0] or s[1] >= a[3] or s[3] <= a[1]:
        out.append(f'{who["site"]} ausente ou fora do lugar, ao lado do @lierson')
    if d["credit"] != f'{who["name"]} {who["descriptor"]}' or d["creditBox"][0] > w * .15 or d["creditBox"][3] < h * .75:
        out.append("crédito institucional incorreto ou fora do rodapé esquerdo")
    official = "white" if d["dark"] else "black"
    x0, y0, x1, y1 = d["sigBox"]
    if base64.b64decode(d["sigSrc"].partition(",")[2]) != (ROOT / f"assets/signature/signature-{official}.svg").read_bytes():
        out.append("assinatura manuscrita não é o arquivo original")
    if x1 < w * .85 or y1 < h * .75 or abs((x1 - x0) / (y1 - y0) / d["sigRatio"] - 1) > .01:
        out.append("assinatura manuscrita deslocada ou distorcida")

    framed = [p["box"] for p in d["photos"] if not p["bleed"]]
    if not d["photos"]:
        out.append("slide sem fotografia")
    for t in d["texts"]:
        for r in t["rects"]:
            if r[0] < 0 or r[1] < 0 or r[2] > w or r[3] > h:
                out.append(f'texto cortado: "{t["text"]}"')
            if any(_overlap(r, p) > 4 for p in framed):
                out.append(f'texto sobre a foto: "{t["text"]}"')
    if any(_overlap(framed[i], framed[j]) > 4 for i in range(len(framed)) for j in range(i)):
        out.append("fotos sobrepostas")

    page.add_style_tag(content=".slide *{color:transparent!important}.signature{visibility:hidden}")
    background = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
    lowest = 99.0
    for t in d["texts"]:
        color = [float(v) for v in re.findall(r"[\d.]+", t["color"])[:3]]
        need = 3.0 if t["size"] >= 32 or (t["size"] >= 25 and t["weight"] >= 700) else 4.5
        for r in t["rects"]:
            c = _worst(background, r, color, scale)
            lowest = min(lowest, c)
            if c < need:
                out.append(f'contraste {c:.1f}:1 em "{t["text"]}" (mínimo {need}:1)')
    c = _worst(background, d["sigBox"], [255] * 3 if d["dark"] else [0] * 3, scale)
    if c < 4.5:
        out.append(f"contraste {c:.1f}:1 sob a assinatura")

    # A foto de comida em cor fica fora da conta da paleta; todo o resto do slide continua nela.
    colored = page.evaluate("[...document.querySelectorAll('.photo.color')].map(e => {const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]})")
    palette = np.asarray(shot).copy()
    for box in colored:
        x0, y0, x1, y1 = (int(max(0, v) * scale) for v in box)
        palette[y0:y1 + 1, x0:x1 + 1] = 0
    accent, foreign = accent_share(palette, brand["colors"]["accent"])
    if foreign > .0005:
        out.append(f"{foreign:.2%} de cor fora da paleta")
    if accent > MAX_ACCENT:
        out.append(f"laranja ocupa {accent:.0%} da peça (máximo {MAX_ACCENT:.0%})")
    return list(dict.fromkeys(out)), {"accentShare": round(accent, 4), "lowestContrast": round(min(lowest, c), 2)}
