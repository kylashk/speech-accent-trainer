# ADR 0003: Seven contrasts in v1

Status: accepted
Date: 2026-12-14

## Context

The spike targeted eleven contrast categories. Four could not be scored:

| category | held-out evidence |
|---|---|
| vowel reduction | 8% recall at 5 false flags per 100 (spike 1 probe) |
| r/ɹ | 12% recall at the same point |
| aspiration | no ground truth: 3 of 6 native transcriptions never mark it; the model emits no aspirated English tokens |
| ʌ/ɑ | 1 archive error in 10 speakers, too few to measure |

## Decision

v1 drills θ/ð, w/v, h/x, i/ɪ, æ/ɛ, final devoicing and ŋ/ŋg.

## Rationale

A contrast the scorer cannot see would always come back clean, and the learner would read
that as progress. For vowel reduction and r/ɹ the model's English prior restores the schwa
and the r whether or not they were spoken, so the failure is systematic, not noise.

## Consequences

- r/ɹ and vowel reduction are among the most audible Russian-accent features, and the
  product says nothing about them. The README says so.
- Aspiration needs a voice-onset-time measurement, which is outside phone recognition.
