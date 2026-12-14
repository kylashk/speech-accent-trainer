"""Fits per-category thresholds on all 57 spike speakers pooled and writes scorer/thresholds.json.

Usage: python -m scorer.fit_thresholds
"""
import json
import math
import subprocess
from pathlib import Path

from spike.thresholds import SEVEN, fit_per_category, load, natives, summarize

BUDGET_PER_100 = 3.0
SOURCES = [("results/spike_gop_scores.jsonl", "results/spike_flags.jsonl"),
           ("results/spike2_test_gop_scores.jsonl", "results/spike2_test_flags.jsonl")]
OUT = Path(__file__).parent / "thresholds.json"


def main():
    (dev, dev_gt), (test, test_gt) = (load(*paths) for paths in SOURCES)
    scores, gt = dev + test, dev_gt + test_gt
    russians = {s["speaker"] for s in scores if s["group"] == "russian"}
    assert (len(natives(scores)), len(russians)) == (26, 31)
    thresholds = fit_per_category(scores, gt, SEVEN, BUDGET_PER_100)
    assert all(math.isfinite(t) for t in thresholds.values()), thresholds
    in_sample = summarize(scores, gt, thresholds)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    OUT.write_text(json.dumps({
        "thresholds": thresholds,
        "provenance": {"method": "spike.thresholds.fit_per_category", "budget_per_100": BUDGET_PER_100,
                       "natives": len(natives(scores)), "russians": len(russians),
                       "sources": [p for paths in SOURCES for p in paths], "git_commit": commit},
        "in_sample": {"note": "fit and scored on the same 57 speakers, so optimistic",
                      "recall": in_sample["recall"],
                      "native_false_flags_per_100": in_sample["native_false_flags_per_100"]},
    }, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
