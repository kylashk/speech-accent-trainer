expected phones per reading: 227

| config | recall | word-level hit rate | precision vs archive | native false flags /100 | native all mismatches /100 | archive's own native flags /100 | gate |
|---|---|---|---|---|---|---|---|
| spec rules only | 33.9% | 60.4% | 73.4% | 2.35 | 7.49 | 3.23 | NO-GO |
| spec rules + extras | 25.5% | 44.8% | 65.5% | 0.37 | 2.57 | 0.73 | NO-GO |

### per category (spec only)

| category | archive errors | detected | recall | system flags | precision |
|---|---|---|---|---|---|
| θ/ð | 44 | 15 | 34% | 20 | 75% |
| w/v | 20 | 9 | 45% | 9 | 100% |
| h/x | 9 | 1 | 11% | 3 | 33% |
| i/ɪ | 47 | 17 | 36% | 24 | 71% |
| æ/ɛ | 23 | 2 | 9% | 7 | 29% |
| ʌ/ɑ | 1 | 0 | 0% | 0 | n/a |
| final devoicing | 125 | 41 | 33% | 50 | 82% |
| aspiration | 0 | 0 | n/a | 0 | n/a |
| ŋ/ŋg | 11 | 4 | 36% | 8 | 50% |
| vowel reduction | 101 | 54 | 53% | 70 | 77% |
| r/ɹ | 50 | 3 | 6% | 8 | 38% |

| speaker | group | archive flags | system flags | detected | all system mismatches |
|---|---|---|---|---|---|
| russian1 | russian | 50 | 39 | 26 | 70 |
| russian12 | russian | 62 | 38 | 24 | 82 |
| russian14 | russian | 46 | 13 | 11 | 44 |
| russian18 | russian | 48 | 21 | 14 | 47 |
| russian20 | russian | 29 | 8 | 6 | 25 |
| russian23 | russian | 31 | 15 | 10 | 34 |
| russian25 | russian | 59 | 26 | 21 | 71 |
| russian3 | russian | 33 | 8 | 8 | 22 |
| russian7 | russian | 34 | 17 | 13 | 35 |
| russian8 | russian | 39 | 14 | 13 | 49 |
| english106 | english_ca | 6 | 6 | 0 | 15 |
| english147 | english_ca | 9 | 5 | 0 | 12 |
| english155 | english_ca | 3 | 6 | 0 | 20 |
| english32 | english_ca | 6 | 6 | 0 | 24 |
| english33 | english_ca | 12 | 6 | 0 | 18 |
| english49 | english_ca | 8 | 3 | 0 | 13 |

### per category (extras)

| category | archive errors | detected | recall | system flags | precision |
|---|---|---|---|---|---|
| θ/ð | 44 | 15 | 34% | 20 | 75% |
| w/v | 20 | 9 | 45% | 9 | 100% |
| h/x | 9 | 1 | 11% | 3 | 33% |
| i/ɪ | 49 | 18 | 37% | 25 | 72% |
| æ/ɛ | 23 | 2 | 9% | 7 | 29% |
| ʌ/ɑ | 1 | 0 | 0% | 0 | n/a |
| final devoicing | 119 | 40 | 34% | 49 | 82% |
| aspiration | 0 | 0 | n/a | 0 | n/a |
| ŋ/ŋg | 11 | 4 | 36% | 8 | 50% |
| vowel reduction | 48 | 1 | 2% | 13 | 8% |
| r/ɹ | 41 | 3 | 7% | 8 | 38% |

| speaker | group | archive flags | system flags | detected | all system mismatches |
|---|---|---|---|---|---|
| russian1 | russian | 43 | 33 | 20 | 59 |
| russian12 | russian | 56 | 34 | 20 | 74 |
| russian14 | russian | 39 | 7 | 5 | 34 |
| russian18 | russian | 42 | 16 | 9 | 36 |
| russian20 | russian | 22 | 1 | 0 | 11 |
| russian23 | russian | 25 | 9 | 4 | 24 |
| russian25 | russian | 55 | 21 | 17 | 61 |
| russian3 | russian | 27 | 3 | 3 | 11 |
| russian7 | russian | 28 | 11 | 9 | 25 |
| russian8 | russian | 28 | 7 | 6 | 37 |
| english106 | english_ca | 0 | 1 | 0 | 4 |
| english147 | english_ca | 2 | 1 | 0 | 3 |
| english155 | english_ca | 0 | 2 | 0 | 8 |
| english32 | english_ca | 1 | 1 | 0 | 11 |
| english33 | english_ca | 3 | 0 | 0 | 6 |
| english49 | english_ca | 4 | 0 | 0 | 3 |

### aspiration evidence

| group | speakers | archive ʰ on target onsets | model aspirated tokens emitted |
|---|---|---|---|
| english_ca | 6 | 18 of 44 | 0 |
| russian | 10 | 7 of 76 | 0 |
leave-one-native-out false flags /100 at the 5.0 threshold: [3.96, 3.96, 5.29, 7.93, 6.61, 2.64]

| native false flags /100 | threshold | recall | recall without reduction and r/ɹ | precision vs archive |
|---|---|---|---|---|
| 0.95 | -1.08 | 36.4% | 47.8% | 56.4% |
| 1.98 | -1.59 | 41.9% | 54.0% | 51.9% |
| 4.99 | -2.59 | 54.2% | 68.5% | 46.1% |
| 9.99 | -3.21 | 66.0% | 79.0% | 42.1% |

| category | archive errors | recall @0.95 | recall @1.98 | recall @4.99 | recall @9.99 |
|---|---|---|---|---|---|
| θ/ð | 44 | 45% | 45% | 55% | 70% |
| w/v | 20 | 60% | 60% | 80% | 85% |
| h/x | 9 | 22% | 44% | 56% | 56% |
| i/ɪ | 49 | 47% | 53% | 69% | 78% |
| æ/ɛ | 23 | 35% | 48% | 61% | 78% |
| ʌ/ɑ | 1 | 0% | 100% | 100% | 100% |
| final devoicing | 119 | 52% | 58% | 72% | 83% |
| aspiration | 0 | n/a | n/a | n/a | n/a |
| ŋ/ŋg | 11 | 45% | 55% | 82% | 82% |
| vowel reduction | 48 | 2% | 4% | 8% | 19% |
| r/ɹ | 41 | 0% | 5% | 12% | 34% |
