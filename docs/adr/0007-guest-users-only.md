# ADR 0007: Guest users only

Status: accepted
Date: 2026-12-14

## Context

The first users are one learner and whoever reviews the project. A reviewer who meets a
signup form often leaves before seeing the product.

## Decision

A visitor gets a guest user on first request, identified by a permanent signed cookie. There
is no signup, password or email.

## Consequences

- Progress lives in one browser. Clearing cookies or switching devices starts over.
- Recordings are tied to a guest row, not a person. Nothing collected identifies anyone
  beyond the voice itself.
- Real accounts are a later migration: attach an email to an existing guest row.
