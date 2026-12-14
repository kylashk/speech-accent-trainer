# Contracts between the scorer, the sentence bank and the web app

## Contrast keys

| key | category (scorer) | example |
|---|---|---|
| `th` | `θ/ð` | think, this |
| `wv` | `w/v` | wine, vine |
| `hx` | `h/x` | house |
| `ii` | `i/ɪ` | sheep, ship |
| `ae` | `æ/ɛ` | bad, bed |
| `dv` | `final devoicing` | bag, back |
| `ng` | `ŋ/ŋg` | sing, singer |

## bank/sentences.json

Source of truth for sentences. The scorer loads it at startup; the web app seeds from it.

```json
{
  "voice": "Kokoro-82M af_heart",
  "contrasts": [
    {"key": "th", "category": "θ/ð", "name": "TH sounds", "example": "think / this",
     "tip": "One line, worded as a suggestion: what to try with tongue, lips or voicing."}
  ],
  "sentences": [
    {"id": "th-01", "contrast": "th", "text": "Three thin threads.",
     "words": [{"text": "Three", "tokens": ["θ", "ɹ", "iː"]}],
     "tags": ["θ/ð", "i/ɪ"], "candidates": {"θ/ð": 3, "i/ɪ": 1},
     "audio": "audio/th-01.mp3",
     "target_words": [{"start_s": 0.10, "end_s": 0.42}],
     "notes": ""}
  ]
}
```

- `words[].text` is the display word with its punctuation; `tokens` are checkpoint vocabulary
  tokens (espeak en-us convention, as in `spike/gop.py`).
- `target_words` are word times in the target audio, filled by the scorer's aligner.

## Scorer API

`POST /score`, multipart: `audio` (file: webm/opus, mp4/aac, wav, mp3), `sentence_id` (form).
Header `X-Scorer-Token` must equal env `SCORER_TOKEN` when that is set.

```json
{"sentence_id": "th-01", "duration_s": 2.9,
 "words": [
   {"index": 0, "text": "Three", "category": "θ/ð", "score": -1.2, "threshold": -3.1,
    "flagged": true, "start_s": 0.10, "end_s": 0.42,
    "flags": [{"category": "θ/ð", "score": -1.2, "threshold": -3.1}]}
 ]}
```

- Per word, `category`, `score` and `threshold` come from the candidate with the largest
  `score - threshold`; `flagged` is that margin > 0. Words without a candidate in the seven
  categories have `category`, `score` and `threshold` null and `flagged` false.
- Errors: 404 unknown sentence, 413 audio too large, 422 undecodable or too long audio.

`GET /healthz` returns `{"ok": true}` once the model is loaded.
