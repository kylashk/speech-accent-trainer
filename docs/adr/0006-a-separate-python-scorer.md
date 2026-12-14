# ADR 0006: A separate Python scorer service

Status: accepted
Date: 2026-12-14

## Context

The scorer is a 300M-parameter PyTorch model plus ffmpeg and espeak-ng. The product is a
Rails and React app with Postgres.

## Decision

The scorer is its own FastAPI service (`scorer/`) with one endpoint, `POST /score`. Rails
calls it synchronously when an attempt is uploaded and stores the JSON it returns. The
contract is in `docs/contracts.md`. The scorer imports the spike code (`spike/gop.py`,
`spike/thresholds.py`) rather than copying it.

## Rationale

Inference on CPU took 0.063 of real time in the spike, so a 4 second sentence returns in well
under a second on a laptop and synchronous calls are simpler than a job queue. Deployed on
Fly's shared-cpu-2x, a whole attempt (upload, store, score, respond) takes 1.1 to 1.5 s.

Keeping the model out of Rails means the web app deploys on a small machine and the scorer
gets the memory it needs. Importing the spike code means the scores the app shows are the
scores the thresholds were fit on, not a reimplementation of them.

## Consequences

- Two deployables. The scorer checks a shared token so it is not an open inference endpoint.
- The first decode and inference on a cold machine took over 30 s, so the scorer runs both
  once at startup before its health check passes. Rails gives the scorer 15 s, then shows the
  attempt as unscored and lets the learner rate it anyway.
- Synchronous scoring ties up a Rails thread for the call. At one learner that is fine; at
  scale it becomes a background job.
- The scorer's tests pin its scores to the spike's raw output for the same recordings.
