# ADR 0009: Archive data is demo-only

Status: accepted
Date: 2026-12-14

## Context

The thresholds are fit on the Speech Accent Archive (Weinberger, 2015, George Mason
University), licensed CC BY-NC-SA 4.0. The repository includes archive recordings and
transcription-derived files under `data/` and `results/`.

## Decision

This deployment is a non-commercial demo. The archive data, and the thresholds fit on it
(`scorer/thresholds.json`), carry the archive's license and attribution.

## Consequences

- A commercial version needs its own calibration data: native readings of the product's own
  sentences on the microphones learners use, which `results/spike2.md` also shows is what
  thresholds need most.
- Anything published from this repository that contains archive material must keep the
  attribution and the same license.
