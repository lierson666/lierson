"""Sincroniza templates/tokens.css com brand.json, a fonte única da identidade."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def css(brand):
    c, t = brand["colors"], brand["typography"]
    values = {
        "ink": c["ink"], "paper": c["paper"], "concrete": c["concrete"],
        "warm-gray": c["warmGray"], "accent": c["accent"] or c["ink"],
        "font": t["family"],
    }
    body = "\n".join(f"  --{k}: {v};" for k, v in values.items())
    return ("/* Gerado por scripts/tokens.py a partir de brand.json. Não edite à mão. */\n"
            f":root {{\n{body}\n}}\n")


def sync():
    brand = json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))
    (ROOT / "templates/tokens.css").write_text(css(brand), encoding="utf-8")


if __name__ == "__main__":
    sync()
    print("templates/tokens.css sincronizado")
