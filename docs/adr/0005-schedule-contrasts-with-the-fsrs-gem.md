# ADR 0005: Schedule contrasts, not sentences, with the fsrs gem

Status: accepted
Date: 2026-12-14

## Context

A learner does not forget a sentence; they slip back on a sound. The same contrast shows up
in many sentences, and practising one sentence until it is memorised says little about the
next.

## Decision

A card is one learner and one contrast, seven per learner. Each practice turn picks the
most-due card, then a sentence for that contrast the learner has attempted least recently.
The learner's Again/Hard/Good/Easy rating updates the card.

Scheduling uses the `fsrs` gem 0.9.2 from open-spaced-repetition with default parameters.

## Rationale

The plan was to use the Ruby port if it installed cleanly and to port FSRS-6 otherwise. It
installed cleanly on Ruby 4.0 with only ActiveSupport as a dependency.

The gem implements FSRS-4.5: 17 default weights, with learning steps of 1, 5 and 10 minutes.
FSRS-6 adds 4 weights and refits the defaults. With one learner and no review history,
there is nothing to fit either version's weights to, so the defaults are what
either version would use.

## Consequences

- A rating of Again brings the contrast back within minutes, which fits a single practice
  session. Good on a new card is due in 10 minutes; Easy is due in 6 days.
- Moving to FSRS-6 means porting it or waiting for the gem, then migrating stored stability
  and difficulty. Each review stores the card state before and after, so the history can be
  replayed through a new scheduler.
