# ADR 0002: Score phone posteriors, not decoded phones

Status: accepted
Date: 2026-12-14

## Context

`facebook/wav2vec2-lv-60-espeak-cv-ft` was fine-tuned on Common Voice with targets produced
by espeak from the transcript text. Every training label was a dictionary pronunciation.

Greedy decoding writes the dictionary form back: a Russian speaker's [zis] for "these"
decodes as `ð iː z`. It recalls 25.5% of the archive's errors on the dev speakers and 26.2%
on held-out ones (`results/spike.md`, `results/spike2.md`).

## Decision

Force-align the expected tokens, then score each targeted position by the best substitute's
peak log-posterior minus the expected token's (`spike/gop.py`). Flag when the score passes a
per-category threshold.

## Rationale

The argmax hides the competing phone, but its probability is still there. On the same
recordings, posterior scoring reaches 64.3% recall on held-out speakers against 26.2% for
greedy decoding.

Per-category thresholds dominate one global threshold on held-out speakers: 61.7% recall at
4.49 false flags per 100, against 60.6% at 5.90.

## Consequences

- The scorer needs the expected tokens for every sentence. They live in
  `bank/sentences.json`, in the checkpoint's espeak convention.
- Forced alignment gives word timestamps for free, which is what makes tap-a-word A/B
  possible.
- The scorer can only flag a substitution it was told to look for. An error outside the
  seven contrasts is invisible.
