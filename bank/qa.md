# Sentence bank QA

14 December 2026. Checks that each target clip says what its tokens say, using the scorer's own
checkpoint (`facebook/wav2vec2-lv-60-espeak-cv-ft`). Each `audio/<id>.mp3` is decoded greedily, as in
`spike/recognize.py`, and compared with the sentence's tokens. Phone error rate (PER) is the token
edit distance divided by the number of expected tokens. Raw rows are in `qa.jsonl`.

**No clip is above 25% PER.** The worst is hx-02 at 18.8%. Of the 246 primary-contrast positions,
245 decode as the expected token.

## PER distribution, final bank

56 clips, Kokoro-82M `af_heart`, 1,234 expected tokens. Mean 3.9%, median 4.3%.

| PER | clips |
|---|---|
| 0% | 22 |
| over 0 to 5% | 16 |
| over 5 to 10% | 16 |
| over 10 to 15% | 1 |
| over 15 to 25% | 1 |
| over 25% | 0 |

| contrast | sentences | primary candidates, min per sentence | primary candidates, total | primary positions decoded | mean PER | max PER |
|---|---|---|---|---|---|---|
| th (θ/ð) | 8 | 4 | 37 | 37 | 5.9% | 15.0% |
| wv (w/v) | 8 | 4 | 41 | 41 | 2.8% | 9.1% |
| hx (h/x) | 8 | 4 | 33 | 32 | 4.9% | 18.8% |
| ii (i/ɪ) | 8 | 4 | 42 | 42 | 3.8% | 10.0% |
| ae (æ/ɛ) | 8 | 3 | 32 | 32 | 2.8% | 8.3% |
| dv (final devoicing) | 8 | 3 | 34 | 34 | 2.5% | 5.9% |
| ng (ŋ/ŋg) | 8 | 3 | 27 | 27 | 4.6% | 8.3% |

Clips run 1.9 to 3.1 s, mean 2.4 s.

The two highest:

- **hx-02, 18.8%.** "hot is" decodes with a flap and "here" as `h iː ɹ` against the bank's `h ɪɹ`.
  The bank keeps `ɪɹ` on purpose: it is espeak's own NEAR token and carries no i/ɪ candidate, so a
  native who says [hɪɹ] or [hiɹ] is not scored on it. Both differences are accepted GA forms.
- **th-07, 15.0%.** "the other" decodes `ð iː` against the bank's `ð i`, and "there" as `ð ɛ ɹ`
  against `ð ɛɹ`. Neither touches a θ/ð position.

The one primary position that does not decode is the h of "behind" in hx-08. Between vowels GA h
is weak and voiced, and the clip realizes it that way. It is kept as a natural model.

## Voice choice

All four candidate American voices were rendered on the first-draft bank (before the rewrites
below) and decoded the same way. Grades are from Kokoro's `VOICES.md`.

| voice | VOICES.md grade | mean PER | median PER | max PER | primary positions decoded | duration |
|---|---|---|---|---|---|---|
| **af_heart** | A | 4.5% | 4.3% | 20.0% | 251 / 253 | 1.9 to 3.1 s |
| af_bella | A- | 4.4% | 4.2% | 19.0% | 250 / 253 | 2.0 to 3.5 s |
| am_michael | C+ | 4.3% | 4.2% | 19.0% | 251 / 253 | 2.2 to 3.6 s |
| am_fenrir | C+ | 5.2% | 4.3% | 25.0% | 245 / 253 | 1.7 to 3.0 s |

The first three are tied on what the checkpoint hears. `af_heart` has the highest grade, so it is
the bank voice. `am_michael` is the pick if a slower or male reference is wanted: it fits the
2 to 4 s target better and decodes as well.

## Sentences changed after QA or review

None crossed 25%. These were rewritten because a primary target did not survive in the clip, or
because a candidate sat on an accepted GA variant. Each sentence's `notes` field says the same.

| id | before | after | why |
|---|---|---|---|
| th-08 | Is that the thing they gave you? | They think this thing is worth more. | The ð of "the" after t did not decode in 3 of 4 voices. A second draft, "than they think", lost the ð of "they" after n. |
| wv-02 | Why would you wave from the window? | Why were you waving from the window? | "would you" merges into [wʊdʒu] in GA and in every voice. |
| dv-05 | She saved the bread for the kids. | Save the bread for the kids. | The d of "saved" before "the" was elided in the clip, a normal GA elision. |
| th-02 | My brother went north with our father. | Both brothers went north for the weekend. | "with": candidates() puts final devoicing on its ð, and GA often says it with θ. |
| th-04 | Both of them brush their teeth with care. | Both of them brush their teeth at night. | Same "with" issue. |
| wv-06 | Will you wash the windows with warm water? | Will you wash the windows this weekend? | Same "with" issue. |
| ii-02 | The kids eat cheese with every meal. | The kids eat cheese at every meal. | Same "with" issue. |
| hx-04 | ... while we head up the hill. | ... while we hike up the hill. | Final-devoicing target on a d that GA flaps between vowels. |
| ii-07 | ... need a pinch of salt. | ... need more salt. | Same flap issue. |
| ae-03 | I had a bad headache after lunch. | I get bad headaches after lunch. | Same flap issue. |
| ae-04 | Get the red apple ... | Get the green apple ... | Same flap issue. |
| ae-07 | She packed a fresh salad as a snack. | She packed a fresh salad for the trip. | Same flap issue. |

Token overrides, where espeak's form is not what GA speakers say (in `build.py` `OVERRIDES`):

| id | word | espeak | bank | why |
|---|---|---|---|---|
| th-07 | the | ð ɪ | ð i | "the" before a vowel is [ði] (CMUdict DH IY0); ðɪ would be an i/ɪ target. |
| hx-02 | here | h ɪ ɹ | h ɪɹ | espeak's NEAR token, as it writes "hear" and "near". |
| hx-05, ae-05, dv-08 | has | h ɐ z | h æ z | Main-verb "has" keeps the strong form (CMUdict HH AE1 Z). |
| ii-06 | your | j ʊɹ | j ɚ | Unstressed "your" is weak [jɚ] in GA. CMUdict lists only strong forms. |

## Tokenization

Tokens follow `spike/gop.py` `espeak_words` with one change: espeak's phone separator (`--sep=_`)
sets token boundaries before the vocab lookup. Plain longest match fuses neighbouring phones into
non-English vocab entries: "you" `juː` has no tokenization at all ("ju" then a bare "ː"), and "cats"
would become `k æ ts`. On the spike paragraph the two methods give identical tokens for all 69 words.

Every word was compared with CMUdict through `spike.phonemes.model_units`. Apart from the overrides
above, the remaining differences are GA forms the bank keeps: flaps (better, city, little, meeting,
waiter, "it" and "at" before a vowel), espeak's NEAR token in "hear", the cot-caught vowel in
"across", espeak's ʌ for "was", and unstressed ɪ for ə in "pocket".

## Limits

- **Greedy PER is weak evidence.** Spikes 1 and 2 found that argmax decoding writes the dictionary
  form. A low PER says the clip is intelligible to the checkpoint and consistent with the tokens,
  not that every target is phonetically canonical. Nobody has listened to the clips.
- **California raising on secondary candidates.** 25 i/ɪ candidates sit on ɪ before ŋ ("thing",
  "morning"), which California speakers raise toward [i], and 8 æ/ɛ candidates sit on æ before a
  nasal ("hand", "man", "sang"), which they raise toward [eə]. None is in an ii or ae sentence, but
  the scorer will flag them unless it skips those positions.
- **Final z.** Spike 2 found natives partially devoice final z. The dv sentences lean on b, d, ɡ and
  v, but z still appears in plurals and "is", "was", "has".
- Playback of 24 kHz mono MP3 on iOS Safari and Chrome is not tested on a device here.

## Reproduce

```bash
uv run --no-sync python -m bank.build
uv run --python 3.12 bank/render_tts.py
uv run --no-sync python -m bank.qa
```

`render_tts.py` seeds torch before each sentence, because Kokoro's vocoder draws random phase and
noise. With the seed, a second render of the same text is byte-identical.
