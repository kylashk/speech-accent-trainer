# ADR 0008: Pre-rendered stock-voice targets

Status: accepted
Date: 2026-12-14

## Context

Every sentence needs a native target the learner can compare against, word by word. The
target set is fixed (56 sentences in `bank/sentences.json`), and the scorer needs word times
in the target clip for tap-a-word A/B.

## Decision

Target audio is rendered once, offline, with Kokoro-82M (open weights, Apache-2.0) in the
`af_heart` American English voice (`bank/render_tts.py`), and committed as 56 mp3 files of
1.1 MB in total. Word times come from the scorer's own forced alignment of each clip
(`bank/align_targets.py`). There is no TTS at runtime.

## Rationale

A fixed bank needs no runtime synthesis, so the deployed app has no TTS model, no GPU and no
synthesis latency. Rendering is seeded and reproducible.

The voice was chosen by what the scorer's checkpoint hears. Four voices were rendered and
decoded greedily; `af_heart`, `af_bella` and `am_michael` tied at 4.3 to 4.5% phone error
rate, and `af_heart` had the best grade in Kokoro's own voice notes. In the final bank, mean
phone error rate is 3.9%, and 245 of 246 primary-contrast positions decode as the expected
token (`bank/qa.md`).

Aligning the targets with the same model that scores the learner puts both clips' word times
in one convention.

## Consequences

- Greedy decoding writes the dictionary form (`results/spike.md`), so a low phone error rate
  is weak evidence that the clip sounds right. Nobody has listened to all 56 clips.
- A stock voice is not the learner's voice. The "golden speaker" idea, the learner's own
  voice with a native accent, is future work.
- CTC word spans are tight (a short word can span 60 ms), so the player cuts each word at
  the midpoints of the gaps around it, with at least 0.3 s per word.
- New sentences need a render, an alignment and a QA pass before they ship.
