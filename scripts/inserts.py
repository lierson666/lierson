"""Inserts: procura primeiro na Biblioteca compartilhada, prepara o pedido ao Midjourney e guarda o que foi aprovado.

  python scripts/inserts.py buscar luminaria neon                  o que já existe, antes de gerar de novo
  python scripts/inserts.py fila output/<tema>/inserts.json        escreve os prompts em output/<tema>/midjourney.md
  python scripts/inserts.py guardar arquivo.png --dados ficha.json entrega à Biblioteca, com origem e aprovação

A Biblioteca é a mesma do RAIZ STUDIO e do Ghost Editor (~/.lierson-midia). Este script não abre o Midjourney:
quem gera, escolhe e baixa é Lierson, no Chrome.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

import midjourney

BASE = Path(os.environ.get("LIERSON_MEDIA") or Path.home() / ".lierson-midia")
CATEGORIES = ("editorial", "humor", "objetos", "arquitetura", "colagem", "texturas", "tipografia")
REQUIRED = ("nome", "categoria", "descricao", "origem", "licenca", "etiquetas", "aplicacoes", "aprovado")


def inbox():
    """Pasta ENTRADA que a Biblioteca vigia."""
    if os.environ.get("LIERSON_ENTRADA"):
        return Path(os.environ["LIERSON_ENTRADA"])
    found = next(Path.home().glob("Library/CloudStorage/GoogleDrive-*/*/Lierson Jr/LIERSON/INSTAGRAM/BIBLIOTECA/ENTRADA"), None)
    if not found:
        raise SystemExit("Biblioteca não encontrada no Drive.")
    return found


def search(words):
    tool = BASE / "codigo/midia.py"
    if not tool.is_file():
        raise SystemExit("Biblioteca não instalada em ~/.lierson-midia.")
    return subprocess.run([sys.executable, str(tool), "buscar", *words, "--tipo", "imagem"], capture_output=True, text=True).stdout.strip()


def queue(plan, out):
    """plan: lista de {cena, uso, busca, assunto, preset, formato, laranja}. Só pede ao Midjourney o que a busca não achou."""
    lines = ["# Inserts para gerar no Midjourney", "",
             "Gere em https://www.midjourney.com/create, baixe a escolhida e me diga o nome do arquivo e a cena.", ""]
    for i, item in enumerate(plan, 1):
        prompt = midjourney.make(item["assunto"], item.get("preset", "metafora"), item.get("formato", "insert"), item.get("laranja", False))
        lines += [f"## {i}. Cena “{item['cena']}”", "", f"**Para quê:** {item['uso']}", ""]
        found = search(item["busca"]) if item.get("busca") else ""
        if found:
            lines += ["**Já existe algo parecido na Biblioteca:**", "", "```", found[:600], "```", ""]
        lines += ["```", prompt, "```", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def store(file, data):
    missing = [k for k in REQUIRED if data.get(k) in (None, "", [])]
    if missing:
        raise SystemExit(f"Ficha incompleta: falta {', '.join(missing)}.")
    if data["categoria"] not in CATEGORIES:
        raise SystemExit(f"Categoria desconhecida. Use {', '.join(CATEGORIES)}.")
    if data["origem"].lower() == "midjourney" and not data.get("prompt"):
        raise SystemExit("Imagem do Midjourney leva o prompt usado.")
    if data["aprovado"] is not True:
        raise SystemExit("Só entra na Biblioteca o que Lierson aprovou.")
    with Image.open(file) as img:
        alpha = img.convert("RGBA").getchannel("A").getextrema()[0] < 250
        size = img.size
    record = {**data, "tipo": "imagem", "fornecedor": data["origem"], "transparencia": alpha, "proporcao": f"{size[0]}x{size[1]}",
              "etiquetas": sorted({*data["etiquetas"], "insert", data["categoria"]})}
    folder = inbox()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / file.name
    if target.exists():
        raise SystemExit(f"{file.name} já está na ENTRADA.")
    # a ficha vai antes: a Biblioteca lê "nome.ext.json" junto com o arquivo
    (folder / (file.name + ".json")).write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(file, target)
    return target


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="do", required=True)
    b = sub.add_parser("buscar")
    b.add_argument("palavras", nargs="+")
    f = sub.add_parser("fila")
    f.add_argument("plano", type=Path)
    g = sub.add_parser("guardar")
    g.add_argument("arquivo", type=Path)
    g.add_argument("--dados", type=Path, required=True)
    a = p.parse_args()
    if a.do == "buscar":
        print(search(a.palavras) or "Nada na Biblioteca.")
    elif a.do == "fila":
        print(queue(json.loads(a.plano.read_text(encoding="utf-8")), a.plano.with_name("midjourney.md")))
    else:
        print(store(a.arquivo, json.loads(a.dados.read_text(encoding="utf-8"))))
