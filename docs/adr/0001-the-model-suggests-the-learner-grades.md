# ADR 0001: The model suggests, the learner grades

Status: accepted
Date: 2026-12-14

## Context

The coach has to tell a learner which words to look at, and the scheduler needs a rating
after every attempt. The obvious design lets the model produce that rating.

Measured against the Speech Accent Archive's narrow transcriptions on speakers the
thresholds never saw (`results/spike2.md`):

| | value |
|---|---|
| recall on the seven contrasts | 64.3% |
| precision against the archive | 45.1% |
| native false flags per 100 phones | 5.57 |

Cross-validated with more natives to fit on, precision is 53.0%.

## Decision

The scorer highlights words as "check this", with a one-line tip. The learner listens to
the target and to their own recording, then rates the contrast Again, Hard, Good or Easy.
That rating, not the model's output, drives the scheduler.

## Rationale

At 45 to 53% precision, about half of all flags on Russian speech do not match an error the
transcriber marked. A grade built on that would be wrong roughly as often as right, and it
would push contrasts the learner already has back into review. A suggestion that is wrong
half the time still saves the learner from listening to every word.

The learner hears the difference after an A/B comparison, which is the skill the product
is building anyway.

## Consequences

- No copy in the app says "wrong", "error" or "incorrect".
- A scorer failure does not block practice: the learner can still listen and rate.
- Ratings are self-reports. They measure how close the learner thinks they got, which is
  not the same as how a native listener would judge it.
