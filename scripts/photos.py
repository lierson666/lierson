"""Catálogo fotográfico: vincula as pastas do Drive, indexa, pesquisa e resolve imagens.

  python scripts/photos.py link favoritas "/caminho/da/pasta"
  python scripts/photos.py index favoritas
  python scripts/photos.py search fumaça retrato
"""
import argparse
import hashlib
import json
import subprocess
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "photography/photo-index.json"
LOCAL = ROOT / "photography/local.json"  # caminhos deste computador, fora do Git
EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic"}
CURATED = ("description", "category", "subject", "framing", "mood", "crops", "uses", "keywords")

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    EXTENSIONS.discard(".heic")


def read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def open_image(path):
    image = Image.open(path)
    image.draft("RGB", (2400, 2400))
    return ImageOps.exif_transpose(image).convert("RGB")


def resolve(photo_id):
    """Caminho local de uma foto do catálogo, ou None."""
    entry = next((e for e in read(INDEX, {"photos": []})["photos"] if photo_id in [e["id"], *e.get("duplicates", [])]), None)
    folders = {**read(LOCAL, {}), "licenciadas": ROOT / "photography/licensed"}
    folder = folders.get(entry["source"]) if entry else None
    return Path(folder) / entry["path"] if folder else None


def drive_id(path):
    """O Google Drive para macOS guarda o ID do arquivo em um atributo estendido."""
    r = subprocess.run(["xattr", "-p", "com.google.drivefs.item-id#S", str(path)], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def entry_for(source, folder, path):
    with Image.open(path) as im:
        w, h = im.size
        if im.getexif().get(274, 1) >= 5:
            w, h = h, w
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"id": drive_id(path) or f"sha256:{digest[:24]}", "source": source, "path": unicodedata.normalize("NFC", str(path.relative_to(folder))),
            "width": w, "height": h, "orientation": "vertical" if h > w else "horizontal" if w > h else "quadrada",
            "sha256": digest, "status": "acessível, não descrita", **{k: None for k in CURATED}}


def index(source, subfolder=""):
    folder = Path(read(LOCAL, {}).get(source) or exit(f"Vincule a pasta antes: photos.py link {source} <pasta>"))
    catalog = read(INDEX, {"photos": []})
    known = {i for e in catalog["photos"] for i in [e["id"], *e.get("duplicates", [])]}
    by_hash, added = {e["sha256"]: e for e in catalog["photos"]}, 0
    for path in sorted((folder / subfolder).rglob("*")):
        if path.suffix.lower() not in EXTENSIONS or drive_id(path) in known:
            continue
        try:
            e = entry_for(source, folder, path)
        except OSError as error:
            print(f"ignorada: {path.name} ({error})")
            continue
        if e["sha256"] in by_hash:
            by_hash[e["sha256"]].setdefault("duplicates", []).append(e["id"])
        else:
            by_hash[e["sha256"]] = e
            catalog["photos"].append(e)
            added += 1
        known.add(e["id"])
    write(INDEX, catalog)
    print(f"{added} fotos novas, {len(catalog['photos'])} no catálogo")


def plain(text):
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()


def search(terms):
    for e in read(INDEX, {"photos": []})["photos"]:
        text = plain(" ".join([e["path"], e["orientation"], *(json.dumps(e[k], ensure_ascii=False) for k in CURATED if e.get(k))]))
        if all(plain(t) in text for t in terms):
            print(f'{e["id"]}  {e["width"]}×{e["height"]}  {e["description"] or "(não descrita) " + e["path"]}')


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("link"); c.add_argument("source"); c.add_argument("folder", type=Path)
    c = sub.add_parser("index"); c.add_argument("source"); c.add_argument("--subfolder", default="")
    c = sub.add_parser("search"); c.add_argument("terms", nargs="+")
    a = p.parse_args()
    if a.cmd == "link":
        if not a.folder.is_dir():
            p.error(f"Pasta não encontrada: {a.folder}")
        write(LOCAL, {**read(LOCAL, {}), a.source: str(a.folder.resolve())})
        print(f"{a.source} vinculada")
    elif a.cmd == "index":
        index(a.source, a.subfolder)
    else:
        search(a.terms)
