**NO-GO.** Greedy phone recognition catches 25.5% of the archive's targeted errors against a 60% gate, because the model writes the dictionary pronunciation instead of what the speaker said.

# Spike: phoneme-level mispronunciation detection, Russian L1 against California GA

13 December 2026, about 2.5 hours of a 3 hour box. The question was whether a wav2vec2
phoneme CTC model can find the errors a Russian speaker makes against California General
American, map them to the contrasts the product drills, and stay quiet on native speech.

Checkpoint `facebook/wav2vec2-lv-60-espeak-cv-ft`, greedy CTC decoding on CPU. Ground truth is
the Speech Accent Archive's narrow transcriptions of "Please call Stella" for 10 Russian L1
speakers. The native control is 6 California-born archive speakers (see "The native control
is a proxy" below). Raw data in `results/spike_flags.jsonl` and `results/spike_summary.jsonl`.

## The gate

| gate | threshold | measured | |
|---|---|---|---|
| recall on targeted categories | ≥ 60% | **25.5%** | fail |
| native false flags per 100 phones | ≤ 5 | 0.37 | pass |

Recall counts an archive error as detected when the system flags the same contrast category
in the same word for the same speaker. 384 archive errors across the 10 Russian readings.
Each reading is 227 expected phones.

Two configurations of the accepted-variants table were run. Both fail.

| accepted variants | recall | word-level hit rate | precision vs archive | native false flags /100 |
|---|---|---|---|---|
| the spec's four rules only | 33.9% | 60.4% | 73.4% | 2.35 |
| four rules + hand-checked additions | **25.5%** | 44.8% | 65.5% | **0.37** |

The additions (listed in "Accepted variants" below) cost recall because they stop flagging
strong forms like `and` [ænd], which the model emits for every speaker, native or not. The
spec-only row looks better on recall only because those strong forms happen to match the
archive's Russian transcriptions. It flags natives 6 times as often for the same reason.

Word-level hit rate ignores category: of the Russian words holding a targeted archive error,
how many got any flag at all. At 44.8%, better category mapping cannot reach 60%.

## The model writes the dictionary, not the speaker

| speaker | word | archive | model |
|---|---|---|---|
| russian1 | these | [zis] | ð iː z |
| russian1 | the | [zə] | ð ə |
| russian14 | these | [d̪is] | ð iː z |
| russian18 | things | [t̪ɪ̃ŋs] | θ ɪ ŋ z |
| russian12 | brother | [brɑðɛ] | b ɹ ʌ ð ɚ |
| russian12 | for | [fɔ] | f ɔːɹ |

The vocabulary is espeak's symbol set, and on the native readings the output matches
`espeak-ng -v en-us`'s rendering of this paragraph almost token for token (`ɐ` for "a",
`hɜː` for "her", `fɔːɹ`). That fits what the checkpoint name says: fine-tuned on Common Voice
with targets produced by espeak from the transcript text. Every training label was the
dictionary form, so the model learned to recover the dictionary form from accented audio.
That is right for speech recognition and wrong for this product.

## Per category, greedy decoding

Four rules plus additions, the configuration in the gate.

| category | archive errors | detected | recall | system flags | precision |
|---|---|---|---|---|---|
| θ/ð | 44 | 15 | 34% | 20 | 75% |
| w/v | 20 | 9 | 45% | 9 | 100% |
| h/x | 9 | 1 | 11% | 3 | 33% |
| i/ɪ | 49 | 18 | 37% | 25 | 72% |
| æ/ɛ | 23 | 2 | 9% | 7 | 29% |
| ʌ/ɑ | 1 | 0 | 0% | 0 | n/a |
| final devoicing | 119 | 40 | 34% | 49 | 82% |
| aspiration | n/a | | | 0 | |
| ŋ/ŋg | 11 | 4 | 36% | 8 | 50% |
| vowel reduction | 48 | 1 | 2% | 13 | 8% |
| r/ɹ | 41 | 3 | 7% | 8 | 38% |

When it does flag, it is usually right: 82% of final-devoicing flags and all 9 w/v flags match
the archive. The failure is silence. Vowel reduction and r/ɹ are where the English prior is
strongest: it restores the schwa and the r in "brother" whether or not they were spoken.

Per-speaker rows are in `results/spike_tables.md`.

## The signal is partly in the posteriors

This is a probe outside the specified pipeline, run because it decides whether the NO-GO is
about the approach or only about argmax decoding. Forced-align espeak's tokens for the
paragraph, then score each targeted position by the best substitute's peak log-posterior minus
the expected token's (`ð` against `d z v`, final `z` against `s`, and so on). One global
threshold, set on the 6 natives. Raw scores in `results/spike_gop_scores.jsonl`.

| native false flags /100 | recall | recall without vowel reduction and r/ɹ | precision vs archive |
|---|---|---|---|
| 0.95 | 36.4% | 47.8% | 56.4% |
| 1.98 | 41.9% | 54.0% | 51.9% |
| **4.99** | **54.2%** | **68.5%** | 46.1% |
| 9.99 | 66.0% | 79.0% | 42.1% |

At the gate's 5 false flags per 100:

| category | archive errors | recall |
|---|---|---|
| ŋ/ŋg | 11 | 82% |
| w/v | 20 | 80% |
| final devoicing | 119 | 72% |
| i/ɪ | 49 | 69% |
| æ/ɛ | 23 | 61% |
| h/x | 9 | 56% |
| θ/ð | 44 | 55% |
| r/ɹ | 41 | 12% |
| vowel reduction | 48 | 8% |

The whole set still misses the gate at 54.2%. Without vowel reduction and r/ɹ it clears it at
68.5%. Two cautions before reading that as a GO:

- The threshold is fit on the same natives it is scored on. Leave one native out and the
  held-out speaker gets 3.96, 3.96, 5.29, 7.93, 6.61 and 2.64 false flags per 100, mean 5.07.
  Two of six exceed the gate.
- Precision against the archive falls to 46%. Some of those flags may be errors the
  transcriber did not mark, but that is not checked.

## Accepted variants

| rule | accepts | source | fired on the 6 natives (archive / model) |
|---|---|---|---|
| cot-caught merger | ɑ, ɔ, ɒ for ɑ or ɔ | spec | 11 / 9 |
| flapping | ɾ for intervocalic t, d; d for t | spec | 2 / 2 |
| glottal T | ʔ or nothing for t before a consonant or word end | spec | 0 / 2 |
| nasal-T deletion | nothing for t after n | spec | 0 / 0 |
| ʌ/ə | either, stress-only difference | added | 4 / 0 |
| syllabic consonant | ə dropped before n, l, ɹ (`station` [steɪʃn̩]) | added | |
| retroflex r | ɻ for ɹ | added | |
| function-word forms | weak and strong `a the to of and for her from can at into will with`, h-dropped `her`, `Wednesday` [-di] | added | |

Expected phones come from CMUdict's first pronunciation, mapped ARPAbet to IPA, then hand-checked.
Function words were overridden to their weak forms, with strong forms accepted.

Scoring the archive's own native transcriptions against this table is a check on the table
itself. It first gave 2.42 targeted "errors" per 100 phones, 33 in all. Three forms explained
23 of them: `and` as [ɛ̃n] (California pre-nasal æ raising), `a` as [e], and `for` as [fə]
before "the". With those added it gives 0.73, 10 in all. Five are stopped [d̪] for ð in
`these` and `the`, or a dental [s̪] for θ in one speaker's `things`. Three are [ɛ] in `her`
and `can`. Those stay errors, so the table is slightly strict on natives.

## Aspiration cannot be scored

| group | archive marks ʰ on target onsets | aspirated tokens the model emitted |
|---|---|---|
| California natives | 18 of 44 | 0 |
| Russian | 7 of 76 | 0 |

Three of the six native transcriptions never mark aspiration, so a missing ʰ is not evidence
of an error, and there is no ground truth. The model has no aspiration contrast for English
either. Aspiration is left out of every recall figure above. Detecting it would need a
voice-onset-time measurement, not phone recognition.

## The native control is a proxy

`data/native/` and `data/friend/` were empty when the spike ran, so your two readings are not
in these numbers. The 6 California-born archive readers stand in for them. Rerun with your
recordings:

```bash
uv run python spike/recognize.py results/spike_recognized.jsonl data/saa/russian data/saa/english_ca data/native
```

Then rerun the scoring commands under "Reproduce". `evaluate.py` treats any group other
than `russian` as native.

## Cost

CPU only, Apple M1 Pro. 446 seconds of audio in 28 seconds of inference, 0.063 of real
time. The slowest file took 4.6 seconds, including the first-call warm-up. RunPod was not
needed.

## Not yet verified

- Ground truth is one transcriber per speaker, and conventions vary between transcribers
  (aspiration, dental marks). ʌ/ɑ has 1 archive error and h/x has 9, too few to read.
- Matching is per speaker, word and category, not per phone position.
- Russian readers restart words (`russian25`) and add words ("call me Stella",
  `russian8`). Transcriptions are aligned word by word. Model output has no word boundaries
  and is aligned as one phone sequence, which can misplace a restart.
- Nothing was listened to. Every claim about what a speaker said comes from the archive.

## What would move it

Ordered by expected gain for the least work.

1. Score posteriors instead of the argmax, and narrow v1 to the seven categories that
   survive (ŋ/ŋg, w/v, final devoicing, i/ɪ, æ/ɛ, h/x, θ/ð). This needs held-out native
   speech to set thresholds, which your two readings provide. Per-category thresholds are the
   next thing to try. Done in `results/spike2.md`.
2. A recognizer trained on what was said rather than on G2P labels: human phone
   transcriptions such as TIMIT or the annotated part of L2-ARCTIC. L2-ARCTIC has no Russian
   speakers, so it would teach the task, not this accent.
3. Vowel reduction and r/ɹ need a different detector. Neither greedy decoding nor posteriors
   find them here.

## Reproduce

```bash
uv run python spike/recognize.py results/spike_recognized.jsonl data/saa/russian data/saa/english_ca
```

```bash
uv run python -m spike.evaluate results/spike_recognized.jsonl data/saa results/spike_flags.jsonl results/spike_summary.jsonl
```

```bash
uv run python -m spike.gop results/spike_recognized.jsonl results/spike_gop_scores.jsonl
```

```bash
uv run python -m spike.thresholds sweep results/spike_gop_scores.jsonl results/spike_flags.jsonl results/spike_gop.jsonl
```

| file | contents |
|---|---|
| `results/spike_recognized.jsonl` | raw model tokens, audio length and CPU time per recording |
| `results/spike_flags.jsonl` | per speaker and word: accepted form, archive phones, model phones, flags, accepted variants |
| `results/spike_summary.jsonl` | gate metrics, per category and per speaker, for both variant configurations |
| `results/spike_gop.jsonl` | posterior probe at each false-flag rate |
| `results/spike_gop_scores.jsonl` | posterior probe score for every targeted position |
| `results/spike_tables.md` | every table the scripts print, including per speaker |

## Attribution

Weinberger, Steven. (2015). Speech Accent Archive. George Mason University. Retrieved from
http://accent.gmu.edu. Licensed CC BY-NC-SA 4.0. Speakers: russian1, 3, 7, 8, 12, 14, 18, 20,
23, 25; english32, 33, 49, 106, 147, 155. `results/spike_flags.jsonl` contains phones derived
from the archive's transcriptions and carries the same license. The non-commercial clause
means this data can back a research spike but not a commercial product's training or
evaluation set without permission.
