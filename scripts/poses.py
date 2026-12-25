"""Monta motion/poses.json: quais sprites servem a cada som e emoção, e quanto cada cabeça desloca.

  python scripts/poses.py "/pasta/SPRITES PNG"
A escolha das poses foi feita olhando os 135 rostos, não pelos nomes. Rode de novo só se os sprites mudarem.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = "f1_r01_c01"

# Sons. C é a consoante de língua ou garganta (T, D, N, K, G, R); AH é o A gritado; AS, o A átono.
NEUTRAL = {"REST": "f1_r01_c01", "MBP": "f1_r02_c03", "A": "f1_r02_c08", "AH": "f3_r05_c06", "E": "f1_r01_c07",
           "EH": "f2_r03_c05", "I": "f3_r01_c01", "O": "f2_r02_c05", "OH": "f3_r04_c04", "U": "f2_r05_c01",
           "AS": "f1_r05_c05", "FV": "f1_r02_c09", "L": "f1_r01_c02", "SZ": "f1_r03_c08", "CHJ": "f3_r03_c06", "C": "f3_r05_c01"}
# Cada emoção troca só as poses que existem com aquele olhar; o resto vem do neutro.
EMOTIONS = {
    "neutro": {},
    "serio": {"REST": "f2_r01_c04", "MBP": "f2_r02_c01"},
    "reflexivo": {"REST": "f1_r05_c02", "MBP": "f3_r02_c05"},
    "ironico": {"REST": "f1_r01_c06", "MBP": "f1_r02_c05", "I": "f1_r05_c04", "SZ": "f3_r03_c05"},
    "desconfiado": {"REST": "f1_r04_c04", "MBP": "f1_r03_c01", "O": "f1_r04_c05", "A": "f3_r03_c07"},
    "provocativo": {"REST": "f3_r01_c05", "MBP": "f1_r05_c01", "A": "f3_r03_c02", "E": "f1_r03_c02", "I": "f1_r05_c04"},
    "irritado": {"REST": "f2_r01_c06", "MBP": "f2_r02_c09", "A": "f2_r05_c02", "AH": "f3_r05_c04", "E": "f2_r05_c08",
                 "O": "f1_r05_c08", "OH": "f1_r05_c08", "U": "f2_r03_c01"},
    "feliz": {"REST": "f1_r02_c04", "MBP": "f2_r01_c05", "A": "f3_r03_c04", "AH": "f1_r05_c06", "I": "f3_r02_c08", "SZ": "f3_r03_c05"},
    "surpreso": {"REST": "f3_r05_c05", "MBP": "f3_r05_c05", "A": "f1_r03_c05", "AH": "f1_r01_c09", "E": "f1_r03_c09", "EH": "f1_r03_c09",
                 "I": "f1_r03_c09", "O": "f3_r04_c09", "OH": "f3_r04_c05", "U": "f1_r04_c08", "C": "f1_r03_c05",
                 "AS": "f1_r03_c05", "L": "f1_r03_c05", "FV": "f3_r05_c05", "CHJ": "f3_r05_c05", "SZ": "f1_r03_c09"},
}
# Poses seguradas nas pausas, sem fala.
REACTIONS = {"gargalhada": "f1_r05_c07", "risada": "f1_r04_c07", "sorriso": "f1_r05_c04", "piscadela": "f2_r04_c04", "piscar": "f2_r01_c02",
             "espanto": "f3_r04_c05", "choque": "f1_r05_c09", "indignado": "f3_r05_c04", "olhar_cima": "f3_r04_c03",
             "olhar_canto": "f1_r04_c04", "confuso": "f3_r04_c08", "surpresa_alegre": "f3_r05_c09"}
LIMITS = [
    "F e V: não há dentes sobre o lábio inferior; usa a fresta com dentes de cima.",
    "S e Z: usa dentes à mostra, sem distinguir os dois sons.",
    "CH e J: usa a abertura pequena arredondada.",
    "Surpreso: não existe boca fechada com olho arregalado; a mais contida é uma abertura média.",
]
# Nome do arquivo que não descreve a boca. O arquivo não muda; vale esta leitura.
READINGS = {"f3_r05_c01": "abertura pequena com dentes, não O", "f3_r05_c05": "abertura média sem dentes",
            "f1_r05_c05": "A médio com língua, não O", "f3_r04_c08": "língua para fora, expressão confusa",
            "f2_r02_c03": "sorriso contido, olhos abertos", "f3_r02_c05": "neutro, olhar para a frente"}


def plane(path):
    a = np.asarray(Image.open(path).convert("RGBA"), np.float32)
    alpha = a[..., 3:] / 255
    return (a[..., :3] * alpha + 128 * (1 - alpha)).mean(2)


def shift(img, ref, reach=14):
    """Deslocamento que melhor encaixa cabelo, orelha e olhos na pose de referência."""
    box = np.s_[60:300, 150:480]
    r, best = ref[box][::2, ::2], None
    for dy in range(-reach, reach + 1, 1):
        for dx in range(-reach, reach + 1, 1):
            c = img[60 + dy:300 + dy, 150 + dx:480 + dx][::2, ::2]
            d = float(np.abs(c - r).mean())
            if best is None or d < best[0]:
                best = (d, -dx, -dy)
    return [best[1], best[2]]


def used():
    ids = {*NEUTRAL.values(), *REACTIONS.values()}
    return sorted(ids.union(*(e.values() for e in EMOTIONS.values())))


def main(sprites):
    files = {e["id"]: e["file"] for e in json.loads((ROOT / "motion/character-catalog.json").read_text(encoding="utf-8"))}
    ref = plane(sprites / files[REFERENCE])
    doc = {"visemes": NEUTRAL, "emotions": EMOTIONS, "reactions": REACTIONS, "limits": LIMITS, "readings": READINGS,
           "offsets": {i: shift(plane(sprites / files[i]), ref) for i in used()}}
    (ROOT / "motion/poses.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(doc["offsets"]), "poses;", "maior deslocamento:", max(max(map(abs, v)) for v in doc["offsets"].values()), "px")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
