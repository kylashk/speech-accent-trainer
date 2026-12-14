# ADR 0010: Accept California pre-nasal raising

Status: accepted
Date: 2026-12-14

## Context

California English raises ɪ before ŋ ("thing" sounds closer to [θiŋ]) and æ before a nasal
("hand" closer to [hɛənd]). The spike's candidates (`spike/gop.py`) score those positions as
i/ɪ and æ/ɛ like any other, so a native Californian can be flagged there.

The archive's own California transcriptions show it: in five of the six dev native readings,
at least one "and" is written [ɛ̃n] (`results/spike.md`).

The sentence bank has 33 such positions: 25 ɪ before ŋ and 8 æ before a nasal. None is a
primary-contrast position in an i/ɪ or æ/ɛ sentence.

## Decision

The scorer drops i/ɪ candidates on ɪ before ŋ and æ/ɛ candidates on æ before n, m or ŋ,
within a word (`scorer/variants.py`). This joins the four accepted variants already in
CLAUDE.md: flapping, glottal T, nasal-T deletion and the cot-caught merger.

## Rationale

The target is California General American, and in that accent these vowels are raised.
Flagging them would teach the learner to sound less like the target.

The rule lives in the API layer, not in `scorer/pipeline.py`, so the pipeline still
reproduces the spike's scores exactly and the thresholds stay comparable.

## Consequences

- A Russian speaker's i for ɪ in "thing" is no longer flagged. In California GA that vowel is
  raised anyway, so it is the least audible place for that error.
- The thresholds were fit with these positions included, so dropping them can only remove
  flags. The change is not measured against the archive.
- The bank's candidate counts exclude these positions; the scorer and `bank/build.py` share
  the same function.
