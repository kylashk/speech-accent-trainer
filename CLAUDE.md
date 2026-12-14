# speech-accent-trainer

## Why this exists
Portfolio piece for a Product Engineer role on YC's software team (workatastartup.com;
their stack: Rails, Postgres, React/TypeScript, AWS). Due end of Mon Dec 14, 2026.
It must show product judgment + full-stack shipping, not ML depth (that's shown by
github.com/kylashk/coral-e2e-speech). Framing is honest: built in ~1 day with Claude Code.

## The product
Pronunciation coach for one real user: a Russian L1 speaker targeting California
General American. Spaced repetition over phoneme CONTRASTS (not sentences).

## Decisions already made (don't relitigate)
- Phoneme posteriors (wav2vec2 espeak CTC + per-category GOP thresholds), never waveform diffs.
- Seven contrasts only: θ/ð, w/v, h/x, i/ɪ, æ/ɛ, final devoicing, ŋ/ŋg.
  Vowel reduction, r/ɹ, aspiration are out (see spikes).
- The model SUGGESTS, the learner GRADES. results/spike2.md: precision ~45–53%, too low
  to auto-grade. Flags are worded "check this", never "wrong".
- Accepted variants are not errors: flapping, glottal T, nasal-T deletion, cot–caught merger.
- Target audio is a stock native voice. "Golden speaker" (learner's own voice, native
  accent) is future work, not v1.
- Prior art: BoldVoice (YC S21) does phoneme-level coaching. Our wedge: SRS over the
  learner's own contrast errors + honest model-suggests UX. Say so in the README.

## Ground rules
- results/spike*.md and spike/ are evidence: don't edit them. Import from spike/ instead.
- Commit at every milestone. Results and decisions go in docs/adr/ and results/, same
  style as coral-e2e-speech: claim narrowed to what's measured, evidence committed.
- Speech Accent Archive data and anything fit on it is CC BY-NC-SA 4.0: demo only.