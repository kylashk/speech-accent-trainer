# ADR 0004: Thresholds fit on all 26 archive natives, at 3 false flags per 100

Status: accepted
Date: 2026-12-14

## Context

`results/spike2.md` showed thresholds fit on 6 natives drift upward on new speakers: fit at 4
false flags per 100, they gave 5.57 on 20 held-out natives. Cross-validated with about 21
natives per fit, the drift almost disappears:

| fit budget per 100 | recall | native false flags per 100 | natives over 5 |
|---|---|---|---|
| 3.0 | 60.9% | 3.32 | 2 of 26 |
| 4.0 | 65.0% | 4.12 | 5 of 26 |

## Decision

The deployed thresholds (`scorer/thresholds.json`) are fit with
`spike.thresholds.fit_per_category` on all 57 archive speakers pooled (26 natives, 31
Russians) at a budget of 3 false flags per 100 native phones.

| category | threshold |
|---|---|
| θ/ð | -0.739 |
| w/v | -4.635 |
| h/x | -5.18 |
| i/ɪ | -1.103 |
| æ/ɛ | 0.262 |
| final devoicing | -2.781 |
| ŋ/ŋg | -3.714 |

## Rationale

Every native available goes into the fit, because the calibration set size was what failed in
spike 2. The budget is 3, not 4, because flags drive suggestions that cost the learner
attention, so a false flag is more expensive than a miss. The cross-validated estimate at
this budget is 60.9% recall at 3.32 false flags per 100. In-sample on the pooled speakers it
is 62.7% at 2.95; the cross-validated figure is the one to quote.

## Consequences

- No archive speaker is left to test these exact thresholds on. The cross-validated estimate
  is the only out-of-sample number.
- The thresholds were fit on readings of one paragraph. The app's sentences are different
  text, denser in each contrast, read one at a time and spoken over the learner's own
  microphone. None of that is measured.
- Candidates do not know about accepted variants beyond the four rules: word-final θ in
  "with" is counted as final devoicing. The sentence bank avoids such words where it can.
