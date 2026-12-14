# Accent Coach

A pronunciation coach for one real learner: a Russian speaker working toward California
General American English. It schedules practice over the seven sound contrasts a Russian
accent most often blurs (θ/ð, w/v, h/x, i/ɪ, æ/ɛ, final devoicing, ŋ/ŋg) with spaced
repetition. A speech model points at words worth a second listen, and the learner decides
how close they got.

Live: https://accent-coach.fly.dev (no signup; it opens on a practice sentence)

Built in about a day with Claude Code: two measurement spikes first, then the product on
what they found. The history is in the commits.

## How a practice turn works

1. The app picks the contrast that is most due for review and a sentence dense in it,
   for example "They think the bath is too hot." for θ/ð.
2. You play the native target, then record yourself.
3. A scorer aligns your recording to the expected sounds and highlights words to "check
   this", with a one-line tip for the contrast.
4. Tap a highlighted word to hear the native word and then yours, or replay both whole
   sentences.
5. You rate the contrast Again, Hard, Good or Easy. That rating schedules the next review
   of the contrast, not of the sentence.

The progress page shows each contrast's strength and when it is next due.

## Why the model suggests instead of grading

Two spikes measured whether a phoneme model can find this learner's errors, against the
Speech Accent Archive's narrow transcriptions of 31 Russian speakers and 26 California-born
natives.

- [`results/spike.md`](results/spike.md): greedy phone recognition with
  `facebook/wav2vec2-lv-60-espeak-cv-ft` caught 25.5% of transcribed errors against a 60%
  gate. The model was trained on dictionary pronunciations, so it writes "these" as
  `ð iː z` even when the speaker said [zis].
- [`results/spike2.md`](results/spike2.md): scoring the model's posteriors instead, with one
  threshold per contrast, reached 64.3% recall on held-out speakers. With thresholds fit on
  about 21 natives it cleared both gates: 65.0% recall at 4.12 false flags per 100 native
  phones.

Precision against the archive was 45 to 53%. About half the flags on Russian speech mark
something the transcriber did not. A grade built on that would be wrong about as often as
right, so the app never says "wrong": it says "check this", and the learner's own rating
drives the scheduler ([ADR 0001](docs/adr/0001-the-model-suggests-the-learner-grades.md)).

The deployed thresholds are fit on all 57 archive speakers at 3 false flags per 100,
favouring precision. The cross-validated estimate at that budget is 60.9% recall at 3.32
false flags per 100 ([ADR 0004](docs/adr/0004-thresholds-fit-on-all-archive-natives.md)).
Those numbers are for one read paragraph. Nothing is measured yet on the app's own sentences
or on a phone microphone.

Vowel reduction, r/ɹ and aspiration were dropped because the scorer could not see them (8%
and 12% recall, and no ground truth for aspiration). They are some of the most audible
features of a Russian accent, and the app says nothing about them
([ADR 0003](docs/adr/0003-seven-contrasts.md)).

## Prior art

[BoldVoice](https://www.boldvoice.com) (YC S21) already does phoneme-level accent coaching.
This project's wedge is narrower. It schedules spaced repetition over the learner's own
contrast errors rather than over lessons or sentences, and it is honest about what the model
can and cannot hear.

The target voice is a stock one: Kokoro-82M `af_heart`, pre-rendered
([ADR 0008](docs/adr/0008-pre-rendered-stock-voice-targets.md)). A "golden speaker", the
learner's own voice re-synthesised with a native accent, is an idea from
pronunciation-training research and is left for later.

## Architecture

| part | what | where |
|---|---|---|
| web | Rails 8.1, Postgres, React and TypeScript via vite_rails. Guest users by signed cookie; seven FSRS cards per user with the `fsrs` gem | `web/` |
| scorer | FastAPI service: decodes webm/opus or mp4/aac with ffmpeg, force-aligns the sentence, scores each contrast position | `scorer/` |
| sentence bank | 56 sentences, 8 per contrast, with checkpoint tokens, target audio and word times | `bank/` |
| spikes | the measurement code and results the product rests on, kept as evidence | `spike/`, `results/` |

The scorer imports the spike's scoring code rather than copying it, and its tests pin its
scores to the spike's raw output for the same recordings
([ADR 0006](docs/adr/0006-a-separate-python-scorer.md)). Contracts between the parts are in
[`docs/contracts.md`](docs/contracts.md). Every decision has an ADR in
[`docs/adr/`](docs/adr/).

## Run it locally

Requires Ruby 4.0, Postgres, Node, ffmpeg, espeak-ng and uv.

```bash
uv sync
```

```bash
uv run uvicorn scorer.app:app --port 8000
```

In a second terminal:

```bash
cd web && bundle install && npm install && bin/rails db:prepare && bin/dev
```

Then open http://localhost:3000. Tests: `uv run pytest` at the root, and `bin/rails test`,
`npx tsc --noEmit` and `npx vitest run` in `web/`.

## Deploy

Two Fly.io apps in San Jose. The scorer is private (Flycast), on a shared-cpu-2x machine
with 4 GB; the web app is on a 1 GB machine with a volume for recordings and Managed
Postgres. `scorer/fly.toml` and `web/fly.toml` hold the commands.

## Data and license

The thresholds are fit on the [Speech Accent Archive](https://accent.gmu.edu) (Weinberger,
Steven. 2015. Speech Accent Archive. George Mason University), licensed CC BY-NC-SA 4.0.
`data/`, `results/`, the scorer's test fixtures and `scorer/thresholds.json` carry that
license. This deployment is a non-commercial demo; a commercial version needs its own
calibration data ([ADR 0009](docs/adr/0009-archive-data-is-demo-only.md)).

## What I'd do with a week

1. **Calibrate on the product's own conditions.** Record 20 or more natives reading the 56
   sentences on phone and laptop microphones, and refit the thresholds on that. Spike 2 shows
   calibration size is what moves false flags. It also replaces the non-commercial archive
   data.
2. **Measure precision by ear.** Listen to 50 flags the archive did not confirm. If most
   are real, the model is better than 45 to 53%; if not, the gate is too loose.
3. **Use the learner's ratings as labels.** Every rating next to a set of flags is a
   judgement on those flags, so per-learner thresholds can adapt from them.
4. **Accept more native variants.** California raises ɪ before "ng" and æ before nasals
   ("thing", "hand"), and the scorer still checks those positions.
5. **Fix the progress page's strength.** It reads 100% right after any rating, even Again,
   because retrievability is computed at elapsed time zero.
6. **A detector for r/ɹ and vowel reduction.** Posteriors from this model cannot see them;
   formant or duration measures might.
7. **The golden speaker:** the learner's own voice with a native accent as the target.
