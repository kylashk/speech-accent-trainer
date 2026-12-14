"""Fills target_words with word times from the scorer's forced alignment of each target clip.

Usage: uv run python -m bank.align_targets
"""
import json
from pathlib import Path

from scorer import pipeline

BANK = Path(__file__).parent / "sentences.json"


def main():
    bank = json.loads(BANK.read_text())
    scorer = pipeline.load()
    for s in bank["sentences"]:
        audio = pipeline.decode((BANK.parent / s["audio"]).read_bytes())
        words = scorer.score(audio, [w["tokens"] for w in s["words"]])
        s["target_words"] = [{"start_s": w.start_s, "end_s": w.end_s} for w in words]
        assert all(a["end_s"] <= b["start_s"] for a, b in zip(s["target_words"], s["target_words"][1:])), s["id"]
    BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
