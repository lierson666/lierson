"""Renderiza um briefing JSON do KV em HTML editável, PNG, prévia e relatório de QA."""
import argparse
import base64
import html
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

import photos
import qa
from tokens import ROOT

LAYOUTS = ("monument", "cover", "essay", "statement", "photo", "provocation", "reflection", "data", "case", "collage", "cta")
BLEED = ("cover", "photo")
PHOTO_COUNT = {"collage": (3, 3), "monument": (1, 3)}
FORMATS = {"feed": (1080, 1350), "story": (1080, 1920), "reel": (1080, 1920)}
CSS_CLASS = {"photo": "photo-lead"}


class BriefError(ValueError):
    """O briefing não atende às regras do KV."""


def uri(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def stylesheet():
    css = "\n".join((ROOT / "templates" / f).read_text(encoding="utf-8") for f in ("tokens.css", "base.css", "layouts.css"))
    css = css.replace("@concrete", uri((ROOT / "assets/textures/concreto.jpg").read_bytes(), "image/jpeg"))
    return re.sub(r"@fonts/([\w-]+\.woff2)",
                  lambda m: uri((ROOT / "assets/fonts" / m[1]).read_bytes(), "font/woff2"), css)


def slide_photos(slide):
    """Normaliza a foto única e a lista da colagem para o mesmo formato."""
    if "photos" in slide:
        return slide["photos"]
    return [{k: slide[v] for k, v in
             {"path": "photo", "id": "photoSourceId", "focus": "focus", "zoom": "zoom", "light": "light",
              "contrast": "contrast", "mode": "mode", "box": "box", "cut": "cut", "levels": "levels", "channel": "channel", "color": "color"}.items() if v in slide}]


def load_photos(doc, brief_dir):
    """Resolve, valida e reduz as fotos. Cada uma só pode aparecer uma vez na peça inteira."""
    loaded, seen = [], []
    for i, slide in enumerate(doc["slides"], 1):
        items = slide_photos(slide)
        low, high = PHOTO_COUNT.get(slide.get("layout"), (1, 1))
        if not low <= len(items) <= high:
            raise BriefError(f"Slide {i}: este layout usa de {low} a {high} foto(s), recebeu {len(items)}")
        group = []
        for item in items:
            source = str(item.get("id", "")).strip()
            if not source or source.startswith("PREENCHER"):
                raise BriefError(f"Slide {i}: informe o photoSourceId (ID do Drive) de uma imagem autorizada")
            path = brief_dir / item["path"] if item.get("path") else photos.resolve(source)
            if not path or not path.is_file():
                raise BriefError(f"Slide {i}: imagem {source} indisponível neste computador ({path})")
            image = photos.open_image(path)
            image.thumbnail((2400, 2400))
            for j, other_id, other in seen:
                if other_id == source:
                    raise BriefError(f"Slides {j} e {i}: mesma fotografia ({source})")
                if qa.same_photo(image, other):
                    raise BriefError(f"Slides {j} e {i}: parecem recortes ou versões da mesma fotografia")
            seen.append((i, source, image))
            if item.get("mode") == "sky":
                image = plate(image, item)
            buffer = io.BytesIO()
            image.save(buffer, "JPEG", quality=90)
            group.append((uri(buffer.getvalue(), "image/jpeg"), item))
        loaded.append(group)
    return loaded


def plate(image, item):
    """Apaga o céu para a foto se fundir ao papel.

    O canal azul clareia céu azul e preserva o cinza do concreto; os níveis levam
    o que sobrou do céu ao branco, que desaparece na multiplicação.
    """
    black, white = item.get("levels", [10, 200])
    channel = image.getchannel({"red": "R", "green": "G", "blue": "B"}[item.get("channel", "blue")])
    return channel.point(lambda v: max(0, min(255, round((v - black) * 255 / (white - black))))).convert("RGB")


def rich(text, accent_block=False):
    """Escapa o texto. *trecho* fica laranja; [[trecho]] vira tarja em itálico, uma por linha."""
    def bars(match):
        lines = "".join(f"<span>{line}</span>" for line in match[1].split("\n"))
        return f'<i class="bar{" hot" if accent_block else ""}">{lines}</i>'
    text = re.sub(r"\n?\[\[(.+?)\]\]", bars, html.escape(text), flags=re.S)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)


def figure(data, item, grid=""):
    x, y = item.get("focus", [50, 50])
    style = f"--fx:{x}%;--fy:{y}%;--zoom:{item.get('zoom', 1)};--light:{item.get('light', 1)};--contrast:{item.get('contrast', 1.06)};{grid}"
    if "box" in item:
        left, top, width, height = item["box"]
        style += f"left:{left}%;top:{top}%;width:{width}%;height:{height}%;"
    if "cut" in item:
        style += "clip-path:polygon(" + ",".join(f"{px}% {py}%" for px, py in item["cut"]) + ");"
    return f'<figure class="photo {item.get("mode", "")}{" color" if item.get("color") else ""}" style="{style}"><img alt="{html.escape(item.get("alt", ""))}" src="{data}"></figure>'


def markup(doc, index, slide, images, brand, css):
    who, layout, fmt = brand["attribution"], slide["layout"], doc.get("format", "feed")
    theme, total = slide.get("theme", "dark"), len(doc["slides"])
    grid = slide.get("grid", {})
    area = lambda key: f"grid-area:{grid[key]};margin:{grid.get(key + 'Margin', '0')};" if key in grid else ""
    pictures = "".join(figure(data, item, area("photo") if len(images) == 1 else "") for data, item in images)
    if layout == "monument":
        backdrop, inside = pictures.replace('class="photo ', 'class="photo free ') + '<div class="ground"></div>', ""
    elif layout in BLEED:
        backdrop, inside = pictures.replace('class="photo ', 'class="photo bleed '), ""
    else:
        backdrop, inside = "", pictures

    title = f'<h1>{rich(slide["title"], slide.get("accentBar"))}</h1>'
    body = f'<p>{rich(slide["body"])}</p>' if slide.get("body") else ""
    rule = f'<div class="rule{" hot" if slide["rule"] == "accent" else ""}"></div>' if slide.get("rule") else ""
    if layout == "data":
        text = (f'<div class="figure">{rich(slide["figure"])}</div><div class="reading">{title}{body}'
                f'<div class="source">Fonte: {html.escape(slide["source"])}</div></div>')
    elif layout == "case":
        rows = "".join(f"<dt>{rich(k)}</dt><dd>{rich(v)}</dd>" for k, v in slide["items"])
        text = f"{rule}{title}{body}<dl>{rows}</dl>"
    else:
        text = f"{title}{rule}{body}"
    size = f"--size:{slide['size']}px;" if "size" in slide else ""
    signature = uri((ROOT / "assets/signature" / f"signature-{'black' if theme == 'light' and layout != 'monument' else 'white'}.svg").read_bytes(), "image/svg+xml")
    # Stories e Reels: chamada da aula à esquerda; a direita fica livre para a figurinha de link.
    cta = slide.get("cta") if fmt != "feed" else None
    call = f'<aside class="cta"><p>{html.escape(cta["text"])}</p><strong>{html.escape(cta["name"])}</strong></aside>' if cta else ""
    number = f"{index:02d} / {total:02d}"
    pagination = f"<em>{number}</em>" if slide.get("accentPagination") else number
    return (
        f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Lierson {number}</title><style>{css}</style></head><body>'
        f'<article class="slide {fmt} {theme} {CSS_CLASS.get(layout, layout)}" style="{size}">{backdrop}'
        f'<header><span class="handle">{html.escape(who["handle"])}</span><span class="site">{html.escape(who["site"])}</span><span class="label">{html.escape(doc["topic"])}</span>'
        f'<span class="pagination">{pagination if total > 1 else ""}</span></header>'
        f'<main>{inside}<div class="text" style="{area("text")}{"justify-content:" + slide["align"] + ";" if "align" in slide else ""}">{text}</div></main>{call}'
        f'<footer><div class="credit"><strong>{html.escape(who["name"])}</strong>{html.escape(who["descriptor"])}</div>'
        f'<img class="signature" alt="Assinatura de Lierson Mattenhauer Jr" src="{signature}"></footer></article></body></html>')


def preview(files, output, size):
    w, h = 540, round(540 * size[1] / size[0])
    cols = min(3, len(files))
    rows = -(-len(files) // cols)
    sheet = Image.new("RGB", (cols * (w + 24) + 24, rows * (h + 24) + 24), "#D5D2CB")
    for i, f in enumerate(files):
        sheet.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), (24 + i % cols * (w + 24), 24 + i // cols * (h + 24)))
    sheet.save(output / "preview.png")


def render(brief, output, scale=1):
    doc = json.loads(brief.read_text(encoding="utf-8"))
    brand = json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))
    if brand["accentPolicy"]["status"] != "verified":
        raise BriefError("Laranja oficial ainda não verificado. Execute scripts/set_accent.py.")
    fmt = doc.get("format", "feed")
    if fmt not in FORMATS:
        raise BriefError(f"Formato desconhecido: {fmt}")
    for i, s in enumerate(doc["slides"], 1):
        if s.get("layout") not in LAYOUTS or s.get("theme", "dark") not in ("dark", "light"):
            raise BriefError(f"Slide {i}: layout ou tema desconhecido")
    if not str(doc.get("topic", "")).strip():
        raise BriefError("Informe em topic o tema do post: ele fica no topo de todos os slides")
    problems = qa.check_copy(doc) + qa.check_color(doc)
    images = load_photos(doc, brief.parent)
    css, size = stylesheet(), FORMATS[fmt]
    output.mkdir(parents=True, exist_ok=True)
    files, report = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
        for i, slide in enumerate(doc["slides"], 1):
            page.set_content(markup(doc, i, slide, images[i - 1], brand, css), wait_until="load")
            page.evaluate("document.fonts.ready")
            fit = qa.fit(page)
            (output / f"{i:02d}.html").write_text(page.content(), encoding="utf-8")
            target = output / f"{i:02d}.png"
            page.screenshot(path=str(target))
            files.append(target)
            found, metrics = qa.check_slide(page, target, brand, size, scale)
            problems += [f"Slide {i}: {m}" for m in found]
            report.append({"slide": i, "layout": slide["layout"], "photos": [x["id"] for x in slide_photos(slide)], "typeScale": fit, **metrics})
        browser.close()
    preview(files, output, size)
    (output / "brief.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "report.json").write_text(json.dumps(
        {"kv": brand["version"], "format": fmt, "size": [d * scale for d in size], "approved": not problems, "problems": problems, "slides": report},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return problems


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--scale", type=int, choices=(1, 2), default=1, help="2 exporta em alta resolução (2160 px de largura)")
    a = p.parse_args()
    try:
        problems = render(a.brief, a.output, a.scale)
    except BriefError as e:
        sys.exit(f"Briefing recusado: {e}")
    if problems:
        sys.exit("Reprovado no QA:\n- " + "\n- ".join(problems))
    print(f"Aprovado no QA automático. Revise {a.output / 'preview.png'} antes de entregar.")


if __name__ == "__main__":
    main()
