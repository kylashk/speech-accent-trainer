"""Scores recognized phones against SAA narrow transcriptions and prints markdown tables.

Usage: evaluate.py RECOGNIZED_JSONL SAA_DIR FLAGS_JSONL SUMMARY_JSONL
"""
import collections
import json
import sys
from pathlib import Path

from spike.phonemes import ASPIRATION_TARGETS, TARGETED, WORDS, align, ipa_units, model_units, score_word, segment, \
    word_forms

GATE_RECALL, GATE_FALSE_FLAGS = 0.60, 5.0
EXPECTED_PHONES = sum(len(word_forms(w)[0]) for w in WORDS)
ASPIRATED_TOKENS = {"kh", "th", "ph", "kʰ", "tʰ", "pʰ"}


def transcription(path):
    text = path.read_text().replace("\r", "\n")
    return text[text.index("[") + 1:text.index("]")].split()


def align_words(saa_words):
    """Maps transcription words onto paragraph words. Restarts and fillers are dropped."""
    saa = [ipa_units(w)[0] for w in saa_words]
    n, m = len(WORDS), len(saa)

    def sub(i, j):
        return min(align(f, saa[j])[0] for f in word_forms(WORDS[i])) / max(len(word_forms(WORDS[i])[0]), len(saa[j]))

    d = [[float(i + j) if not i or not j else 0.0 for j in range(m + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j - 1] + sub(i - 1, j - 1), d[i - 1][j] + 1, d[i][j - 1] + 1)
    out, i, j = [[] for _ in WORDS], n, m
    while i and j:
        if d[i][j] == d[i - 1][j - 1] + sub(i - 1, j - 1):
            out[i - 1] = saa[j - 1]
            i, j = i - 1, j - 1
        elif d[i][j] == d[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return out


def counts(flags):
    return collections.Counter(c for c, _, _ in flags if c in TARGETED)


def main(recognized_path, saa_dir, flags_path, summary_path):
    recognized = [json.loads(line) for line in open(recognized_path)]
    rows, summary = [], []
    for extras in (False, True):
        hit, gt_total, sys_total = collections.Counter(), collections.Counter(), collections.Counter()
        word_hit = collections.Counter()
        per_speaker = []
        for rec in recognized:
            sys_words = segment(model_units(rec["tokens"]))
            saa_path = Path(saa_dir) / rec["group"] / "transcription" / f"{rec['speaker']}.txt"
            gt_words = align_words(transcription(saa_path)) if saa_path.exists() else None
            spk = {"speaker": rec["speaker"], "group": rec["group"], "extras": extras, "gt": 0, "sys": 0, "hit": 0,
                   "sys_all": 0, "gt_all": 0}
            for w in range(len(WORDS)):
                s = score_word(w, sys_words[w], extras)
                g = score_word(w, gt_words[w], extras) if gt_words else None
                sc, gc = counts(s["flags"]), counts(g["flags"]) if g else collections.Counter()
                spk["sys"] += sum(sc.values())
                spk["sys_all"] += len(s["flags"])
                spk["gt_all"] += len(g["flags"]) if g else 0
                if rec["group"] == "russian":
                    word_hit[bool(gc), bool(s["flags"])] += 1
                    for c in gc:
                        hit[c] += min(gc[c], sc[c])
                        gt_total[c] += gc[c]
                        spk["hit"] += min(gc[c], sc[c])
                    for c in sc:
                        sys_total[c] += sc[c]
                spk["gt"] += sum(gc.values())
                if extras:
                    rows.append({"speaker": rec["speaker"], "group": rec["group"], "word_idx": w, "word": WORDS[w],
                                 "form": " ".join(s["form"]), "sys": " ".join(sys_words[w]),
                                 "gt": " ".join(gt_words[w]) if gt_words else None, "sys_flags": s["flags"],
                                 "gt_flags": g["flags"] if g else None, "sys_accepted": s["accepted"],
                                 "gt_accepted": g["accepted"] if g else None})
            per_speaker.append(spk)
        natives = [p for p in per_speaker if p["group"] != "russian"]
        recall = sum(hit.values()) / sum(gt_total.values())
        false_flags = 100 * sum(p["sys"] for p in natives) / (EXPECTED_PHONES * len(natives))
        summary.append({
            "extras": extras, "recall": round(recall, 4), "native_false_flags_per_100": round(false_flags, 2),
            "native_all_mismatches_per_100": round(100 * sum(p["sys_all"] for p in natives)
                                                   / (EXPECTED_PHONES * len(natives)), 2),
            "native_archive_flags_per_100": round(100 * sum(p["gt"] for p in natives)
                                                  / (EXPECTED_PHONES * len(natives)), 2),
            "precision_vs_archive": round(sum(hit.values()) / sum(sys_total.values()), 4),
            # Russian words with a targeted archive error in which the system flagged anything at all.
            "word_level_hit_rate": round(word_hit[True, True] / (word_hit[True, True] + word_hit[True, False]), 4),
            "go": recall >= GATE_RECALL and false_flags <= GATE_FALSE_FLAGS,
            "per_category": {c: {"archive": gt_total[c], "detected": hit[c], "system_flags": sys_total[c]}
                             for c in TARGETED},
            "per_speaker": per_speaker,
        })
    with open(flags_path, "w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    with open(summary_path, "w") as f:
        f.writelines(json.dumps(s, ensure_ascii=False) + "\n" for s in summary)

    print(f"expected phones per reading: {EXPECTED_PHONES}\n")
    print("| config | recall | word-level hit rate | precision vs archive | native false flags /100 "
          "| native all mismatches /100 | archive's own native flags /100 | gate |")
    print("|---|---|---|---|---|---|---|---|")
    for s in summary:
        print(f"| {'spec rules + extras' if s['extras'] else 'spec rules only'} | {s['recall']:.1%} "
              f"| {s['word_level_hit_rate']:.1%} "
              f"| {s['precision_vs_archive']:.1%} | {s['native_false_flags_per_100']} "
              f"| {s['native_all_mismatches_per_100']} | {s['native_archive_flags_per_100']} "
              f"| {'GO' if s['go'] else 'NO-GO'} |")
    for s in summary:
        print(f"\n### per category ({'extras' if s['extras'] else 'spec only'})\n")
        print("| category | archive errors | detected | recall | system flags | precision |")
        print("|---|---|---|---|---|---|")
        for c, v in s["per_category"].items():
            r = f"{v['detected'] / v['archive']:.0%}" if v["archive"] else "n/a"
            p = f"{v['detected'] / v['system_flags']:.0%}" if v["system_flags"] else "n/a"
            print(f"| {c} | {v['archive']} | {v['detected']} | {r} | {v['system_flags']} | {p} |")
        print("\n| speaker | group | archive flags | system flags | detected | all system mismatches |")
        print("|---|---|---|---|---|---|")
        for p in s["per_speaker"]:
            print(f"| {p['speaker']} | {p['group']} | {p['gt']} | {p['sys']} | {p['hit']} | {p['sys_all']} |")

    print("\n### aspiration evidence\n")
    print("| group | speakers | archive ʰ on target onsets | model aspirated tokens emitted |")
    print("|---|---|---|---|")
    for group in sorted({r["group"] for r in recognized}):
        recs = [r for r in recognized if r["group"] == group]
        marked = total = 0
        for r in recs:
            path = Path(saa_dir) / group / "transcription" / f"{r['speaker']}.txt"
            for w in transcription(path) if path.exists() else []:
                phones, asp = ipa_units(w)
                if phones and phones[0] in {"p", "t", "k"} and any(
                        word_forms(t)[0] == phones or align(word_forms(t)[0], phones)[0] <= 1.5 for t in ASPIRATION_TARGETS):
                    total += 1
                    marked += asp[0]
        emitted = sum(t in ASPIRATED_TOKENS for r in recs for t in r["tokens"])
        print(f"| {group} | {len(recs)} | {marked} of {total} | {emitted} |")


if __name__ == "__main__":
    main(*sys.argv[1:])
