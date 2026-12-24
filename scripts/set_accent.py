"""Registra o HEX institucional já verificado no site; não faz amostragem nem adivinhação."""
import argparse
import datetime
import json
import re

from tokens import ROOT, sync

p = argparse.ArgumentParser()
p.add_argument("hex")
p.add_argument("--evidence", required=True, help="Seletor/token e URL do CSS ou estilo computado verificado")
a = p.parse_args()
if not re.fullmatch(r"#[0-9a-fA-F]{6}", a.hex):
    p.error("Informe HEX #RRGGBB")
if not a.evidence.strip():
    p.error("Registre a evidência real")

value = a.hex.upper()
f = ROOT / "brand.json"
b = json.loads(f.read_text(encoding="utf-8"))
b["colors"]["accent"] = value
b["accentPolicy"].update(
    status="verified", verifiedHex=value,
    verifiedRgb=[int(value[i:i + 2], 16) for i in (1, 3, 5)],
    verificationEvidence=a.evidence, verifiedAt=datetime.date.today().isoformat())
f.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
sync()
print(value)
