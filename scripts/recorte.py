"""Recorta arte de fundo liso (Midjourney ou foto) em peças com transparência, para montar no palco.

  python scripts/recorte.py folha.png output/<tema>/pecas            uma peça por objeto separado
  python scripts/recorte.py prato.png output/<tema>/pecas --inteira  a imagem toda como uma peça só
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


class CutError(ValueError):
    """A imagem não permite um recorte limpo."""


def cutout(image, tolerance=34):
    """Apaga só o fundo ligado à borda: o branco de dentro da peça fica."""
    rgb = image.convert("RGB")
    px = np.asarray(rgb, dtype=np.int16)
    edge = np.concatenate([px[:4].reshape(-1, 3), px[-4:].reshape(-1, 3), px[:, :4].reshape(-1, 3), px[:, -4:].reshape(-1, 3)])
    ground = np.median(edge, axis=0)
    if (np.abs(edge - ground).max(1) > tolerance).mean() > 0.12:
        raise CutError("O fundo não é liso até a borda. Gere de novo com fundo branco liso.")
    near = Image.fromarray(((np.abs(px - ground).max(2) <= tolerance) * 255).astype(np.uint8))
    near = ImageOps.expand(near, 1, 255)            # uma borda de fundo liga todos os cantos
    ImageDraw.floodfill(near, (0, 0), 128)
    keep = near.point(lambda v: 0 if v == 128 else 255).crop((1, 1, rgb.width + 1, rgb.height + 1))
    alpha = keep.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))    # entra 1 px para não sobrar halo
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def pieces(image, least=0.002):
    """Separa os objetos que não se tocam, da esquerda para a direita, de cima para baixo."""
    k = min(1, 700 / max(image.size))
    small = image.getchannel("A").resize((max(1, round(image.width * k)), max(1, round(image.height * k)))).point(lambda v: 255 if v > 90 else 0)
    small = small.filter(ImageFilter.MaxFilter(3))
    found = []
    while (spot := np.argwhere(np.asarray(small) == 255)).size:
        y, x = (int(v) for v in spot[0])
        ImageDraw.floodfill(small, (x, y), 128)
        mask = small.point(lambda v: 255 if v == 128 else 0)
        small = small.point(lambda v: 0 if v == 128 else v)
        if np.asarray(mask).mean() / 255 < least:
            continue
        full = mask.resize(image.size, Image.NEAREST).filter(ImageFilter.MaxFilter(5))
        piece = image.copy()
        piece.putalpha(ImageChops.multiply(image.getchannel("A"), full))
        found.append(piece.crop(piece.getbbox()))
    return found


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--inteira", action="store_true")
    p.add_argument("--tolerancia", type=int, default=34)
    a = p.parse_args()
    try:
        whole = cutout(Image.open(a.image), a.tolerancia)
    except CutError as err:
        raise SystemExit(str(err))
    parts = [whole.crop(whole.getbbox())] if a.inteira else pieces(whole)
    a.output.mkdir(parents=True, exist_ok=True)
    for i, part in enumerate(parts, 1):
        part.save(a.output / f"{a.image.stem}-{i:02d}.png")
    print(f"{len(parts)} peças em {a.output}")
