"""Fits posterior-score thresholds on one set of speakers and scores another.

Usage:
  thresholds.py sweep SCORES FLAGS OUT
      One global threshold, fit and scored on the same speakers (spike 1).
  thresholds.py fit DEV_SCORES DEV_FLAGS TEST_SCORES TEST_FLAGS OUT
      Global and per-category thresholds fit on dev, scored on test (spike 2).
  thresholds.py cv DEV_SCORES DEV_FLAGS TEST_SCORES TEST_FLAGS OUT
      Per-category thresholds, cross-validated over dev and test pooled (spike 2, secondary).
"""
import collections
import functools
import json
import sys

from spike.evaluate import EXPECTED_PHONES, GATE_FALSE_FLAGS, GATE_RECALL
from spike.phonemes import TARGETED

SEVEN = ["θ/ð", "w/v", "h/x", "i/ɪ", "æ/ɛ", "final devoicing", "ŋ/ŋg"]
SWEEP_RATES = [1.0, 2.0, 5.0, 10.0]
FIT_RATES = [3.0, 4.0, 5.0]
# Fixed before the test split was scored: one false flag per 100 phones of margin under the gate.
PRIMARY = ("per category", 4.0)
MAX_STEP = 20
FOLDS = 5


def load(scores_path, flags_path):
    scores = [json.loads(line) for line in open(scores_path)]
    gt = collections.Counter()
    for line in open(flags_path):
        r = json.loads(line)
        for c, _, _ in r["gt_flags"] or []:
            gt[r["speaker"], r["word_idx"], c] += r["group"] == "russian" and c in TARGETED
    return scores, gt


def natives(scores):
    return sorted({s["speaker"] for s in scores if s["group"] != "russian"})


def tally(scores, gt, taus):
    """Per category: [archive errors, detected, flagged on Russians, flagged on natives]."""
    flagged = collections.Counter((s["speaker"], s["word_idx"], s["category"]) for s in scores
                                  if s["category"] in taus and s["score"] > taus[s["category"]])
    russian = {s["speaker"] for s in scores if s["group"] == "russian"}
    per_cat = {c: [0, 0, 0, 0] for c in taus}
    for (spk, w, c), n in gt.items():
        if c in taus and spk in russian:
            per_cat[c][0] += n
            per_cat[c][1] += min(n, flagged[spk, w, c])
    for (spk, w, c), n in flagged.items():
        per_cat[c][2 if spk in russian else 3] += n
    return per_cat


def native_rate(scores, speaker, taus):
    return 100 * sum(s["score"] > taus[s["category"]] for s in scores
                     if s["speaker"] == speaker and s["category"] in taus) / EXPECTED_PHONES


def summarize(scores, gt, taus):
    per_cat = tally(scores, gt, taus)
    archive, detected, flagged, native_flags = (sum(v[i] for v in per_cat.values()) for i in range(4))
    per_native = {spk: native_rate(scores, spk, taus) for spk in natives(scores)}
    return {"recall": round(detected / archive, 4), "precision_vs_archive": round(detected / max(1, flagged), 4),
            "native_false_flags_per_100": round(100 * native_flags / (EXPECTED_PHONES * len(per_native)), 2),
            "natives_over_gate": sum(v > GATE_FALSE_FLAGS for v in per_native.values()),
            "per_native": {k: round(v, 2) for k, v in per_native.items()}, "per_category": per_cat}


def fit_global(scores, categories, rate):
    pool = sorted((s["score"] for s in scores if s["group"] != "russian" and s["category"] in categories), reverse=True)
    allowed = int(rate / 100 * EXPECTED_PHONES * len(natives(scores)))
    tau = pool[allowed] if allowed < len(pool) else float("-inf")
    return dict.fromkeys(categories, tau)


def fit_per_category(scores, gt, categories, rate):
    """Spends a native false-flag budget across categories, greedily by detections gained per flag."""
    by_cat = {c: [s for s in scores if s["category"] == c] for c in categories}
    pool = {c: sorted((s["score"] for s in by_cat[c] if s["group"] != "russian"), reverse=True) for c in categories}
    budget = int(rate / 100 * EXPECTED_PHONES * len(natives(scores)))

    def tau(c, n):
        return pool[c][n] if n < len(pool[c]) else float("-inf")

    @functools.cache
    def detected(c, n):
        return tally(by_cat[c], gt, {c: tau(c, n)})[c][1]

    spent = dict.fromkeys(categories, 0)
    while (left := budget - sum(spent.values())) > 0:
        moves = [((detected(c, spent[c] + step) - detected(c, spent[c])) / step, -step, c)
                 for c in categories for step in range(1, min(MAX_STEP, left, len(pool[c]) - spent[c]) + 1)]
        gain, neg_step, c = max(moves, default=(0, 0, None))
        if gain <= 0:
            break
        spent[c] -= neg_step
    return {c: tau(c, spent[c]) for c in categories}


def sweep(scores_path, flags_path, out_path):
    scores, gt = load(scores_path, flags_path)
    held_out = [round(native_rate(scores, spk, fit_global([s for s in scores if s["speaker"] != spk], TARGETED, 5.0)), 2)
                for spk in natives(scores)]
    print(f"leave-one-native-out false flags /100 at the 5.0 threshold: {held_out}\n")
    rest = [c for c in TARGETED if c not in {"vowel reduction", "r/ɹ"}]
    rows = []
    for rate in SWEEP_RATES:
        row = summarize(scores, gt, fit_global(scores, TARGETED, rate))
        row["recall_without_reduction_and_r"] = round(
            sum(row["per_category"][c][1] for c in rest) / sum(row["per_category"][c][0] for c in rest), 4)
        rows.append(row)
    with open(out_path, "w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print("| native false flags /100 | recall | recall without reduction and r/ɹ | precision vs archive |")
    print("|---|---|---|---|")
    for r in rows:
        print(f"| {r['native_false_flags_per_100']} | {r['recall']:.1%} | {r['recall_without_reduction_and_r']:.1%} "
              f"| {r['precision_vs_archive']:.1%} |")
    print("\n| category | archive errors | " + " | ".join(f"recall @{r['native_false_flags_per_100']}" for r in rows) + " |")
    print("|---|---|" + "---|" * len(rows))
    for c in TARGETED:
        a = rows[0]["per_category"][c][0]
        print(f"| {c} | {a} | " + " | ".join(f"{r['per_category'][c][1] / a:.0%}" if a else "n/a" for r in rows) + " |")


def fit(dev_scores_path, dev_flags_path, test_scores_path, test_flags_path, out_path):
    dev, dev_gt = load(dev_scores_path, dev_flags_path)
    test, test_gt = load(test_scores_path, test_flags_path)
    rows = []
    for method in ("global", "per category"):
        for rate in FIT_RATES:
            taus = fit_global(dev, SEVEN, rate) if method == "global" else fit_per_category(dev, dev_gt, SEVEN, rate)
            d, t = summarize(dev, dev_gt, taus), summarize(test, test_gt, taus)
            rows.append({"method": method, "dev_budget_per_100": rate, "thresholds": taus, "dev": d, "test": t,
                         "go": t["recall"] >= GATE_RECALL and t["native_false_flags_per_100"] <= GATE_FALSE_FLAGS})
    with open(out_path, "w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)

    print(f"dev: {len(natives(dev))} natives, test: {len(natives(test))} natives; "
          f"Russian archive errors in the seven categories: dev {sum(v[0] for v in rows[0]['dev']['per_category'].values())}, "
          f"test {sum(v[0] for v in rows[0]['test']['per_category'].values())}\n")
    print("| thresholds | dev budget /100 | dev recall | dev false flags /100 | test recall | test false flags /100 "
          "| test natives over 5 | test precision | gate on test |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        d, t = r["dev"], r["test"]
        mark = "**" if (r["method"], r["dev_budget_per_100"]) == PRIMARY else ""
        print(f"| {mark}{r['method']}{mark} | {r['dev_budget_per_100']} | {d['recall']:.1%} "
              f"| {d['native_false_flags_per_100']} | {mark}{t['recall']:.1%}{mark} "
              f"| {mark}{t['native_false_flags_per_100']}{mark} | {t['natives_over_gate']} of {len(t['per_native'])} "
              f"| {t['precision_vs_archive']:.1%} | {'GO' if r['go'] else 'NO-GO'} |")
    primary = next(r for r in rows if (r["method"], r["dev_budget_per_100"]) == PRIMARY)
    print(f"\n### per category, {PRIMARY[0]} thresholds at {PRIMARY[1]} per 100 on dev\n")
    print("| category | threshold | dev recall | test archive errors | test recall | test precision "
          "| test native flags /100 |")
    print("|---|---|---|---|---|---|---|")
    n_test = len(natives(test))
    for c in SEVEN:
        d, t = primary["dev"]["per_category"][c], primary["test"]["per_category"][c]
        print(f"| {c} | {primary['thresholds'][c]:.2f} | {d[1] / d[0]:.0%} | {t[0]} "
              f"| {t[1] / t[0]:.0%} | {t[1] / max(1, t[2]):.0%} | {100 * t[3] / (EXPECTED_PHONES * n_test):.2f} |")
    print("\n| test native | false flags /100 |")
    print("|---|---|")
    for spk, v in sorted(primary["test"]["per_native"].items(), key=lambda kv: -kv[1]):
        print(f"| {spk} | {v} |")


def cv(dev_scores_path, dev_flags_path, test_scores_path, test_flags_path, out_path):
    """Pools dev and test, then fits per-category thresholds on four folds and scores the fifth."""
    dev, dev_gt = load(dev_scores_path, dev_flags_path)
    test, test_gt = load(test_scores_path, test_flags_path)
    scores, gt = dev + test, dev_gt + test_gt
    groups = collections.defaultdict(list)
    for spk, group in sorted({(s["speaker"], s["group"] == "russian") for s in scores}):
        groups[group].append(spk)
    fold = {spk: i % FOLDS for members in groups.values() for i, spk in enumerate(members)}
    rows = []
    for rate in FIT_RATES:
        per_cat, per_native = {c: [0, 0, 0, 0] for c in SEVEN}, {}
        for k in range(FOLDS):
            train = [s for s in scores if fold[s["speaker"]] != k]
            held = [s for s in scores if fold[s["speaker"]] == k]
            taus = fit_per_category(train, gt, SEVEN, rate)
            for c, v in tally(held, gt, taus).items():
                per_cat[c] = [a + b for a, b in zip(per_cat[c], v)]
            per_native |= {spk: native_rate(held, spk, taus) for spk in natives(held)}
        archive, detected, flagged, native_flags = (sum(v[i] for v in per_cat.values()) for i in range(4))
        rows.append({"fit_budget_per_100": rate, "recall": round(detected / archive, 4),
                     "native_false_flags_per_100": round(100 * native_flags / (EXPECTED_PHONES * len(per_native)), 2),
                     "natives_over_gate": sum(v > GATE_FALSE_FLAGS for v in per_native.values()),
                     "precision_vs_archive": round(detected / flagged, 4), "per_category": per_cat})
    with open(out_path, "w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"{FOLDS}-fold, {len(groups[False])} natives and {len(groups[True])} Russians pooled\n")
    print("| fit budget /100 | recall | native false flags /100 | natives over 5 | precision vs archive |")
    print("|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['fit_budget_per_100']} | {r['recall']:.1%} | {r['native_false_flags_per_100']} "
              f"| {r['natives_over_gate']} of {len(groups[False])} | {r['precision_vs_archive']:.1%} |")


if __name__ == "__main__":
    {"sweep": sweep, "fit": fit, "cv": cv}[sys.argv[1]](*sys.argv[2:])
