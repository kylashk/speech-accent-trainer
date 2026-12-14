**NO-GO, narrowly, at the pre-registered point.** On held-out speakers, recall is 64.3% (passes 60%), but native false flags are 5.57 per 100 (fails 5). Cross-validated with 21 natives per fit instead of 6, the same method passes both gates: 65.0% recall at 4.12 false flags per 100.

# Spike 2: posterior scoring on seven contrasts, held-out speakers

14 December 2026. Follows `results/spike.md`, which found greedy decoding recalls 25.5% of
the archive's errors, and that a posterior probe reached 68.5% on a reduced set of categories.
That probe fit its threshold on the same 6 natives it was scored on. This spike asks whether
the result survives speakers it has never seen.

Three changes from the spike 1 probe:

- **Seven categories:** θ/ð, w/v, h/x, i/ɪ, æ/ɛ, final devoicing, ŋ/ŋg. Vowel reduction,
  r/ɹ, ʌ/ɑ and aspiration are out of scope.
- **One threshold per category.** A greedy fit spends the native false-flag budget on
  whichever category buys the most Russian detections per false flag.
- **A held-out test set.** Thresholds are fit on the 16 speakers from spike 1 (10 Russian,
  6 California natives). They are scored on 21 more transcribed Russian speakers and 20 more
  California-born natives from the Speech Accent Archive.

The primary operating point was fixed in code (`PRIMARY` in `spike/thresholds.py`) before
the test set was scored: per-category thresholds fit at 4 false flags per 100 on dev. That
leaves one flag per 100 of margin under the gate. Raw data in `results/spike2_fit.jsonl`.

## The gate, on held-out speakers

| gate | threshold | measured | |
|---|---|---|---|
| recall on the seven categories | ≥ 60% | **64.3%** | pass |
| native false flags per 100 phones | ≤ 5 | **5.57** | fail |

462 archive errors across the 21 held-out Russian readings. 20 held-out native readings of
227 expected phones each.

## Thresholds from 6 natives drift upward on 20

| thresholds | dev budget /100 | dev recall | dev false flags | test recall | test false flags | test natives over 5 | test precision | gate |
|---|---|---|---|---|---|---|---|---|
| global | 3.0 | 61.5% | 2.94 | 52.6% | 3.74 | 3 of 20 | 45.9% | NO-GO |
| global | 4.0 | 65.8% | 3.96 | 56.3% | 4.76 | 8 of 20 | 44.0% | NO-GO |
| global | 5.0 | 70.2% | 4.99 | 60.6% | 5.90 | 13 of 20 | 42.8% | NO-GO |
| per category | 3.0 | 68.4% | 2.94 | 61.7% | 4.49 | 8 of 20 | 46.0% | GO |
| **per category** | **4.0** | 74.6% | 3.96 | **64.3%** | **5.57** | 14 of 20 | 45.1% | **NO-GO** |
| per category | 5.0 | 77.1% | 4.92 | 65.4% | 7.09 | 16 of 20 | 40.7% | NO-GO |

Every row loses 7 to 12 points of recall and gains 0.8 to 2.2 false flags per 100 between
dev and test. Six natives are not enough to place a threshold: the per-category fit sets
seven thresholds from about 54 native flags, so each one rests on a handful of points.

The per-category row at 3.0 passes both gates on test, by 1.7 points of recall and 0.51
flags. It was not the pre-registered point, and choosing it now would be choosing on the
test set, so it does not change the verdict.

Per-category thresholds beat one global threshold on both axes at once: 61.7% recall at
4.49 false flags, against 60.6% at 5.90.

## With more natives to fit on, it passes

This is secondary evidence, run after the test result was known. Pool all 57 speakers
(26 natives, 31 Russians) and fit per-category thresholds on four folds, then score the
fifth. Each fit sees about 21 natives instead of 6. Raw data in `results/spike2_cv.jsonl`.

| fit budget /100 | recall | native false flags /100 | natives over 5 | precision vs archive |
|---|---|---|---|---|
| 3.0 | 60.9% | 3.32 | 2 of 26 | 54.4% |
| **4.0** | **65.0%** | **4.12** | 5 of 26 | 53.0% |
| 5.0 | 69.1% | 5.15 | 14 of 26 | 50.6% |

At the pre-registered budget of 4, held-out false flags land 1.61 per 100 above the budget
when the fit sees 6 natives, and 0.12 above it when the fit sees about 21. Both gates pass. The method holds up. What failed
was the calibration set.

Five of 26 natives still exceed 5 per 100 on their own. The gate is an average, and about one
native reader in five would see more than 5 flags per 100 phones.

## Per category, held out

Primary thresholds, held-out speakers.

| category | threshold | dev recall | test archive errors | test recall | test precision | test native flags /100 |
|---|---|---|---|---|---|---|
| w/v | -4.63 | 95% | 17 | **94%** | 29% | 0.26 |
| final devoicing | -2.85 | 78% | 228 | 68% | 65% | 2.05 |
| θ/ð | -3.58 | 77% | 65 | 65% | 40% | 1.41 |
| i/ɪ | -2.16 | 65% | 77 | 61% | 28% | 1.08 |
| ŋ/ŋg | -3.61 | 100% | 29 | 52% | 58% | 0.00 |
| æ/ɛ | -1.53 | 48% | 28 | 50% | 26% | 0.70 |
| h/x | -2.27 | 56% | 18 | 44% | 62% | 0.07 |

Final devoicing is half the archive's errors (228 of 462) and over a third of the native
false flags (2.05 of 5.57 per 100). Natives partially devoice final z (the archive writes [z̥]
for them), so the posteriors overlap.

ŋ/ŋg fell from 100% to 52%: its dev threshold came from 11 archive errors.

w/v is nearly always caught, but only 29% of its flags match the archive. Low precision
runs through every category: 45% of all flags on Russian speech match an archive error.
Some of the rest may be errors the transcriber did not mark. That needs listening to check.

## Greedy decoding replicates

The spike 1 pipeline on the held-out speakers: 26.2% recall at 0.57 false flags per 100,
against 25.5% and 0.37 on dev. The finding that argmax decoding writes the dictionary form
holds on 21 new Russian speakers. Tables in `results/spike2_test_greedy_tables.md`.

## Not yet verified

- **Your readings.** `data/native/` was still empty, so every native here is an archive
  speaker. Archive recordings come from many microphones and rooms. The product will hear one
  user's laptop or phone, so channel mismatch is untested.
- **Native misreadings.** Only 1 of the 20 held-out natives has a transcription. Their false
  flags assume they read the paragraph as written; a skipped or swapped word counts against
  the system.
- **russian4** is a 66 s, very slow reading with a 1.4 s pause, the worst alignment in either
  set. It was kept, since dropping it after the fact would be cherry-picking.
- One transcriber per speaker, matching by speaker, word and category. The same caveats as
  spike 1.
- Nobody has listened to the unconfirmed flags.

## What would move it

1. **Calibrate on 20 or more native readings.** Cross-validation says this alone clears the
   gate at the pre-registered budget. Ideally the recordings use the kind of microphone the
   product will hear, which is the strongest reason to record your own and a few friends'.
2. **Listen to 50 unconfirmed flags** on Russian speech. If most are real errors the
   archive missed, precision is better than 45%. If they are not, the 5-per-100 gate is too
   loose for a product that tells a learner they are wrong.
3. **Treat final devoicing separately.** It carries half the errors and over a third of the
   native false flags. A duration or voicing-ratio cue on the final segment may separate partial
   native devoicing from full Russian devoicing better than a phone posterior does.

## Reproduce

Dev scores come from spike 1 (`results/spike_gop_scores.jsonl`, `results/spike_flags.jsonl`).

```bash
uv run python spike/recognize.py results/spike2_test_recognized.jsonl data/saa_test/russian data/saa_test/english_ca
```

```bash
uv run python -m spike.evaluate results/spike2_test_recognized.jsonl data/saa_test results/spike2_test_flags.jsonl results/spike2_test_summary.jsonl
```

```bash
uv run python -m spike.gop results/spike2_test_recognized.jsonl results/spike2_test_gop_scores.jsonl
```

```bash
uv run python -m spike.thresholds fit results/spike_gop_scores.jsonl results/spike_flags.jsonl results/spike2_test_gop_scores.jsonl results/spike2_test_flags.jsonl results/spike2_fit.jsonl
```

```bash
uv run python -m spike.thresholds cv results/spike_gop_scores.jsonl results/spike_flags.jsonl results/spike2_test_gop_scores.jsonl results/spike2_test_flags.jsonl results/spike2_cv.jsonl
```

To add your readings as held-out natives, put them in `data/native/`, add that folder to the
first command, and rerun all five.

| file | contents |
|---|---|
| `results/spike2_fit.jsonl` | thresholds, dev and test metrics, per category and per native, for every operating point |
| `results/spike2_cv.jsonl` | cross-validated metrics per fit budget |
| `results/spike2_test_gop_scores.jsonl` | posterior score for every targeted position, held-out speakers |
| `results/spike2_test_recognized.jsonl` | raw model tokens per held-out recording |
| `results/spike2_test_flags.jsonl` | per speaker and word: archive phones, model phones, flags |
| `results/spike2_test_summary.jsonl` | greedy-decoding gate metrics on the held-out speakers |
| `results/spike2_tables.md` | every table the fit and cross-validation print |
| `results/spike2_test_greedy_tables.md` | every table the greedy evaluation prints |

## Attribution

Weinberger, Steven. (2015). Speech Accent Archive. George Mason University. Retrieved from
http://accent.gmu.edu. Licensed CC BY-NC-SA 4.0. Held-out speakers: russian2, 4, 5, 6, 9, 10,
11, 13, 15, 16, 17, 19, 21, 22, 24, 26, 27, 28, 29, 30, 31; english71, 200, 219, 220, 246,
252, 257, 303, 315, 316, 376, 386, 387, 408, 435, 445, 539, 577, 584, 645. Dev speakers are
listed in `results/spike.md`. Files derived from the archive's transcriptions carry the same
license, and the non-commercial clause applies as described there.
