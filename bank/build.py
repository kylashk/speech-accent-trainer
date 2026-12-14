"""Regenerates words, tags, candidates and audio paths in bank/sentences.json from each text.

Tokens follow spike/gop.py espeak_words: espeak-ng en-us on the whole sentence (connected-speech
weak forms), stress marks stripped, merged function words split, checkpoint vocab tokens. One
change: espeak's own phone separator (--sep) sets the token boundaries, because longest match
alone fuses phones into non-English vocab entries ("juː" -> "ju ː", "kæts" -> "k æ ts"). On the
spike paragraph both give the same tokens. Text, notes, voice, contrasts and target_words are kept.

Usage: uv run --no-sync python -m bank.build
"""
import json
import subprocess
from collections import Counter
from pathlib import Path

from huggingface_hub import hf_hub_download

from scorer.variants import accepted
from spike.gop import candidates
from spike.recognize import CHECKPOINT

BANK = Path(__file__).parent / "sentences.json"
CATEGORIES = ["θ/ð", "w/v", "h/x", "i/ɪ", "æ/ɛ", "final devoicing", "ŋ/ŋg"]
# espeak writes some function words into the previous word, e.g. "ɪnðə" for "in the".
MERGED = {"the": (["ð", "ə"], ["ð", "ɪ"], ["ð", "i"]), "a": (["ɐ"], ["ə"]), "an": (["ɐ", "n"], ["ə", "n"])}
# (sentence id, word index) -> (word, tokens), where espeak's form is not what California GA speakers
# say. Each override is explained in that sentence's notes.
OVERRIDES = {
    ("th-07", 2): ("the", "ð i"),
    ("hx-02", 4): ("here", "h ɪɹ"),
    ("hx-05", 4): ("has", "h æ z"),
    ("ii-06", 4): ("your", "j ɚ"),
    ("ae-05", 3): ("has", "h æ z"),
    ("dv-08", 2): ("has", "h æ z"),
}
VOCAB = json.loads(Path(hf_hub_download(CHECKPOINT, "vocab.json")).read_text())


def espeak_words(text):
    ipa = subprocess.run(["espeak-ng", "-v", "en-us", "-q", "--ipa", "--sep=_", text], capture_output=True,
                         text=True, check=True).stdout
    chunks = [[p for p in c.split("_") if p] for c in ipa.replace("ˈ", "").replace("ˌ", "").split()]
    words = [w.strip(".,?!;:").lower() for w in text.split()]
    out = []
    for k in range(len(words)):
        assert chunks, ("espeak merged a word MERGED does not split", text, ipa)
        chunk = chunks.pop(0)
        forms = MERGED.get(words[k + 1], ()) if len(chunks) < len(words) - k - 1 else ()
        form = next((f for f in forms if chunk[-len(f):] == f and len(chunk) > len(f)), None)
        if form:
            chunk = chunk[:-len(form)]
            chunks.insert(0, form)
        assert all(p in VOCAB for p in chunk), (text, chunk)
        out.append(chunk)
    assert not chunks, (text, ipa)
    return out


def analyse(sid, primary, text):
    words = []
    for k, (w, tokens) in enumerate(zip(text.split(), espeak_words(text))):
        if (sid, k) in OVERRIDES:
            word, form = OVERRIDES[sid, k]
            tokens = form.split()
            assert w.strip(".,?!;:").lower() == word and all(t in VOCAB for t in tokens), (sid, k, w)
        words.append({"text": w, "tokens": tokens})
    counts = Counter(c for w in words for i, c, _ in candidates(w["tokens"])
                     if c in CATEGORIES and not accepted(w["tokens"], i, c))
    order = [primary] + [c for c in CATEGORIES if c != primary and counts[c]]
    return words, {c: counts[c] for c in order}


def main():
    bank = json.loads(BANK.read_text())
    category = {c["key"]: c["category"] for c in bank["contrasts"]}
    for s in bank["sentences"]:
        s["words"], s["candidates"] = analyse(s["id"], category[s["contrast"]], s["text"])
        s["tags"] = list(s["candidates"])
        s["audio"] = f"audio/{s['id']}.mp3"
    keys = ["id", "contrast", "text", "words", "tags", "candidates", "audio", "target_words", "notes"]
    bank["sentences"] = [{k: s[k] for k in keys} for s in bank["sentences"]]
    BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
