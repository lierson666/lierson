"""Sincronia de fala em português: da narração gravada às bocas do personagem. Tudo roda neste computador.

  python scripts/lipsync.py narracao.wav timing.json [--script roteiro.txt]

O início e o fim de cada PALAVRA vêm da transcrição do áudio (Whisper local). A posição de cada som DENTRO da
palavra é estimada pela escrita e pela duração, com o fechamento de M, B e P puxado para o vale de volume mais próximo.
Não é alinhamento fonético por modelo acústico: revise com os olhos antes de entregar.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import subprocess
import tempfile
import unicodedata
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FPS = 12            # poses por segundo, trocas secas
HOP = 0.01          # passo da medida de volume
PAUSE = 0.12        # silêncio mais curto que isto não fecha a boca
MODEL = "large-v3-turbo"
VOWELS = "aeiouáàâãéêíóôõúü"
PATH = os.pathsep.join([str(Path.home() / ".local/bin"), os.environ.get("PATH", ""), "/opt/homebrew/bin", "/usr/local/bin"])


def plain(word):
    """Sem acento nem pontuação, para comparar palavras."""
    word = unicodedata.normalize("NFD", word.lower())
    return "".join(c for c in word if c.isalnum())


# ---------- escrita → sons ----------

def stressed(word):
    """Índice da letra tônica, pelas regras de acentuação do português."""
    marks = [i for i, c in enumerate(word) if c in "áàâéêíóôú"]
    if marks:
        return marks[0]
    nuclei = [i for i, c in enumerate(word) if c in VOWELS and not (
        c in "iu" and i and word[i - 1] in "aeoáâãéêóôõ")          # semivogal: cai, pão, meu
        and not (c in "uü" and word[i - 1:i] in ("q", "g") and word[i + 1:i + 2] and word[i + 1] in VOWELS)]
    if not nuclei:
        return -1
    tilde = [i for i in nuclei if word[i] in "ãõ"]
    if tilde:
        return tilde[-1]
    weak_end = re.search(r"([aeo]s?|[ae]m|ens)$", word)
    return nuclei[-2] if weak_end and len(nuclei) > 1 else nuclei[-1]


def visemes(word):
    """[(som, peso)] de uma palavra. O peso é a duração relativa."""
    w = "".join(c for c in word.lower() if c.isalpha())
    tonic, out, i, n = stressed(w), [], 0, len(w)
    while i < n:
        c, nxt, two = w[i], w[i + 1:i + 2], w[i:i + 2]
        soft = nxt and nxt in "eiéêí"
        step = 1
        if two in ("ch", "lh", "nh", "rr", "ss"):
            out.append(({"ch": "CHJ", "lh": "L", "nh": "C", "rr": "C", "ss": "SZ"}[two], 0.8))
            step = 2
        elif two in ("qu", "gu") and w[i + 2:i + 3] and w[i + 2] in "eiéêí":
            out.append(("C", 0.6))
            step = 2
        elif c == "h":
            pass
        elif c in "mbp":
            nasal = c == "m" and i and w[i - 1] in VOWELS and (not nxt or nxt in "bp")   # bem, campo: não fecha
            if not nasal:
                out.append(("MBP", 0.8))
        elif c == "n":
            if not (i and w[i - 1] in VOWELS and nxt and nxt not in VOWELS):
                out.append(("C", 0.5))
        elif c in "fv":
            out.append(("FV", 0.8))
        elif c in "jx" or c == "g" and soft:
            out.append(("CHJ", 0.8))
        elif c in "çsz" or c == "c" and soft:
            out.append(("SZ", 0.8))
        elif c in "td" and (nxt in ("i", "í") or nxt == "e" and i + 2 == n and tonic != i + 1):   # noite, dia
            out.append(("CHJ", 0.7))
        elif c == "l":
            out.append(("L", 0.6) if nxt and nxt in VOWELS else ("U", 0.6))   # Brasil termina em U
        elif c in VOWELS:
            strong = i == tonic
            last = i == n - 1 or i == n - 2 and nxt == "s"
            if c in "aáàâã":
                sound = "A" if strong and c not in "âã" else "AS"
            elif c == "é":
                sound = "EH"
            elif c in "eê":
                sound = "I" if last and not strong and n > 1 else "E"
            elif c in "ií":
                sound = "I"
            elif c == "ó":
                sound = "OH"
            elif c in "oôõ":
                sound = "U" if last and not strong and n > 1 else "O"
            else:
                sound = "U"
            out.append((sound, 2.0 if strong else 0.9 if last else 1.2))
        else:
            out.append(("C", 0.5))
        i += step
    return out or [("C", 1.0)]


# ---------- áudio ----------

def load(audio):
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)],
                       check=True, env={**os.environ, "PATH": PATH})
        with wave.open(str(wav)) as w:
            samples = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
    if len(samples) < 8000:
        raise ValueError("Áudio muito curto.")
    return samples


def envelope(samples):
    """Volume a cada 10 ms e o que conta como voz."""
    size = int(16000 * HOP)
    n = len(samples) // size
    rms = np.sqrt((samples[:n * size].reshape(n, size) ** 2).mean(1))
    smooth = np.convolve(rms, np.ones(3) / 3, "same")
    loud = float(np.percentile(smooth, 95))
    if loud < 0.003:
        raise ValueError("O áudio está em silêncio.")
    voice = smooth > max(0.0025, loud * 0.07, float(np.percentile(smooth, 5)) * 2.5 if np.percentile(smooth, 5) < loud * 0.05 else 0)
    edges = np.flatnonzero(np.diff(np.r_[0, (~voice).astype(int), 0]))
    for a, b in zip(edges[::2], edges[1::2]):
        if (b - a) * HOP < PAUSE:
            voice[a:b] = True
    return smooth, voice


def transcribe(audio, cache):
    """Whisper local com tempo por palavra. Guarda o resultado para não transcrever o mesmo áudio duas vezes."""
    cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(Path(audio).read_bytes()).hexdigest()[:16]
    saved = cache / f"{key}.json"
    if not saved.exists():
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["whisper", str(audio), "--model", MODEL, "--language", "pt", "--word_timestamps", "True", "--fp16", "False",
                            "--condition_on_previous_text", "False", "--output_format", "json", "--output_dir", tmp],
                           check=True, capture_output=True, env={**os.environ, "PATH": PATH})
            saved.write_text(next(Path(tmp).glob("*.json")).read_text(encoding="utf-8"), encoding="utf-8")
    doc = json.loads(saved.read_text(encoding="utf-8"))
    return [{"word": w["word"].strip(), "start": w["start"], "end": w["end"]}
            for s in doc["segments"] for w in s.get("words", []) if plain(w["word"])]


def follow_script(heard, script):
    """Troca o que o Whisper ouviu pelo texto do roteiro, mantendo os tempos do áudio. Devolve também o quanto bateu."""
    wanted = [t for t in script.split() if plain(t)]
    match = difflib.SequenceMatcher(None, [plain(w["word"]) for w in heard], [plain(t) for t in wanted], autojunk=False)
    out = []
    for op, a, b, c, d in match.get_opcodes():
        if op == "equal":
            out += [{**heard[a + k], "word": wanted[c + k], "ref": c + k} for k in range(b - a)]
        elif op == "replace":          # reparte o intervalo ouvido entre as palavras do roteiro
            start, end = heard[a]["start"], heard[b - 1]["end"]
            weights = np.cumsum([0] + [max(1, len(plain(t))) for t in wanted[c:d]], dtype=float)
            at = start + (end - start) * weights / weights[-1]
            out += [{"word": t, "start": float(at[k]), "end": float(at[k + 1]), "ref": c + k} for k, t in enumerate(wanted[c:d])]
        elif op == "delete":           # ele improvisou: vale o que foi dito
            out += [{**w, "ref": None} for w in heard[a:b]]
    return out, round(match.ratio(), 3)


def estimate(script):
    """Tempos supostos para prévia, quando ainda não há voz."""
    t, out = 0.25, []
    for k, token in enumerate([x for x in script.split() if plain(x)]):
        syllables = max(1, sum(s in ("A", "AS", "E", "EH", "I", "O", "OH", "U") for s, _ in visemes(token)))
        length = 0.08 + 0.118 * syllables
        out.append({"word": token, "start": round(t, 3), "end": round(t + length, 3), "ref": k})
        t += length + (0.42 if token[-1] in ".?!" else 0.2 if token[-1] in ",:;" else 0.015)
    return out, t + 0.6


# ---------- linha do tempo ----------

def fit(words, voice, duration):
    """Encolhe cada palavra ao trecho em que há voz: o Whisper costuma esticá-la por cima da pausa."""
    out = []
    for w in words:
        a, b = int(w["start"] / HOP), min(len(voice), int(np.ceil(w["end"] / HOP)))
        on = np.flatnonzero(voice[a:b])
        start, end = (w["start"], w["end"]) if not len(on) else (max(w["start"], (a + on[0]) * HOP), min(w["end"], (a + on[-1] + 1) * HOP))
        if end - start < 0.05:
            end = start + 0.05
        out.append({**w, "start": round(start, 3), "end": round(min(end, duration), 3)})
    return out


def timeline(words, duration, smooth=None, voice=None):
    """Uma boca por tique de 1/12 s."""
    segments, closures = [], []
    loud = float(np.percentile([smooth[int(w["start"] / HOP):int(w["end"] / HOP) + 1].max(initial=0) for w in words], 85)) if smooth is not None and words else None
    for w in words:
        sounds = visemes(w["word"])
        edges = w["start"] + (w["end"] - w["start"]) * np.cumsum([0] + [p for _, p in sounds]) / sum(p for _, p in sounds)
        peak = float(smooth[int(w["start"] / HOP):int(w["end"] / HOP) + 1].max(initial=0)) if smooth is not None else 0
        for (sound, _), a, b in zip(sounds, edges, edges[1:]):
            if sound == "A" and loud and peak >= loud:
                sound = "AH"
            if sound == "MBP":
                at = (a + b) / 2
                if smooth is not None:
                    lo, hi = max(0, int((at - 0.06) / HOP)), int((at + 0.06) / HOP) + 1
                    if len(smooth[lo:hi]):
                        at = (lo + int(np.argmin(smooth[lo:hi]))) * HOP
                closures.append(at)
            segments.append((float(a), float(b), sound))
    ticks = ["REST"] * max(1, int(np.ceil(duration * FPS)))
    for i in range(len(ticks)):
        a, b = i / FPS, (i + 1) / FPS
        if voice is not None and voice[int(a / HOP):int(b / HOP) + 1].mean() < 0.5:
            continue
        overlap = [(min(b, e) - max(a, s), x) for s, e, x in segments if s < b and e > a and x != "MBP"]
        if overlap and max(overlap)[0] > 0.02:
            ticks[i] = max(overlap)[1]
    for at in closures:
        i = min(len(ticks) - 1, int(at * FPS))
        ticks[i] = "MBP"
    return calm(ticks)


def calm(ticks):
    """Boca de recorte, não de metralhadora: vale a vogal da sílaba, cada pose dura ao menos 1/4 s e só o M/B/P corta."""
    out = list(ticks)
    for i in range(len(out) - 1, -1, -1):           # consoante de passagem assume a boca da vogal seguinte
        if out[i] in ("C", "L") and i + 1 < len(out) and out[i + 1] not in ("REST", "MBP"):
            out[i] = out[i + 1]
    held = 0
    for i in range(1, len(out)):
        held = held + 1 if out[i - 1] == (out[i - 2] if i > 1 else out[i - 1]) else 1
        if out[i] != out[i - 1] and held < 3 and "REST" not in (out[i], out[i - 1]) and "MBP" not in (out[i], out[i - 1]):
            out[i] = out[i - 1]
    last = -9
    for i, v in enumerate(out):                     # dois fechamentos colados viram um
        if v == "MBP":
            if i - last < 4 and i:
                out[i] = out[i - 1]
            else:
                last = i
    return out


def captions(words, limit=26):
    """Legendas curtas, quebradas na pontuação."""
    out, group = [], []
    for k, w in enumerate(words):
        group.append(w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        text = " ".join(x["word"] for x in group)
        if nxt is None or w["word"][-1] in ".?!:;" or w["word"][-1] == "," and len(text) > 10 or len(text) + len(nxt["word"]) > limit or nxt["start"] - w["end"] > 0.45:
            out.append({"start": group[0]["start"], "end": w["end"], "text": text})
            group = []
    for i in range(len(out) - 1, 0, -1):      # palavra sozinha volta para a legenda anterior
        a, b = out[i - 1], out[i]
        if " " not in b["text"] and a["text"][-1] not in ".?!:;" and b["start"] - a["end"] < 0.45 and len(a["text"]) + len(b["text"]) < limit + 8:
            out[i - 1:i + 1] = [{"start": a["start"], "end": b["end"], "text": a["text"] + " " + b["text"]}]
    for a, b in zip(out, out[1:]):
        a["end"] = round(min(b["start"], a["end"] + 0.35), 3)
    return out


def runs(ticks, duration):
    """Junta tiques iguais no formato do timing.json."""
    ids = json.loads((ROOT / "motion/poses.json").read_text(encoding="utf-8"))["visemes"]
    out = []
    for i, v in enumerate(ticks):
        if out and out[-1]["v"] == v:
            out[-1]["end"] = round(min(duration, (i + 1) / FPS), 3)
        else:
            out.append({"start": round(i / FPS, 3), "end": round(min(duration, (i + 1) / FPS), 3), "v": v, "id": ids[v]})
    return out


def analyse(audio=None, script="", cache=None):
    if audio:
        samples = load(audio)
        smooth, voice = envelope(samples)
        duration = len(samples) / 16000
        words, agreement = transcribe(audio, cache or ROOT / "output/.transcricoes"), None
        if script:
            words, agreement = follow_script(words, script)
        words = fit(words, voice, duration)
        ticks, method = timeline(words, duration, smooth, voice), "palavras_do_audio_sons_estimados"
    elif script:
        words, duration = estimate(script)
        ticks, agreement, method = timeline(words, duration), None, "previa_sem_voz"
    else:
        raise ValueError("Informe o áudio ou o roteiro.")
    return {"duration": round(duration, 3), "method": method, "scriptAgreement": agreement, "fps": FPS,
            "words": words, "visemes": runs(ticks, duration), "captions": captions(words)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("audio", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--script", type=Path)
    a = p.parse_args()
    doc = analyse(a.audio, a.script.read_text(encoding="utf-8") if a.script else "")
    a.output.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(doc['words'])} palavras, {len(doc['visemes'])} trocas de boca em {doc['duration']} s. Concordância com o roteiro: {doc['scriptAgreement']}")
