dev: 6 natives, test: 20 natives; Russian archive errors in the seven categories: dev 275, test 462

| thresholds | dev budget /100 | dev recall | dev false flags /100 | test recall | test false flags /100 | test natives over 5 | test precision | gate on test |
|---|---|---|---|---|---|---|---|---|
| global | 3.0 | 61.5% | 2.94 | 52.6% | 3.74 | 3 of 20 | 45.9% | NO-GO |
| global | 4.0 | 65.8% | 3.96 | 56.3% | 4.76 | 8 of 20 | 44.0% | NO-GO |
| global | 5.0 | 70.2% | 4.99 | 60.6% | 5.9 | 13 of 20 | 42.8% | NO-GO |
| per category | 3.0 | 68.4% | 2.94 | 61.7% | 4.49 | 8 of 20 | 46.0% | GO |
| **per category** | 4.0 | 74.6% | 3.96 | **64.3%** | **5.57** | 14 of 20 | 45.1% | NO-GO |
| per category | 5.0 | 77.1% | 4.92 | 65.4% | 7.09 | 16 of 20 | 40.7% | NO-GO |

### per category, per category thresholds at 4.0 per 100 on dev

| category | threshold | dev recall | test archive errors | test recall | test precision | test native flags /100 |
|---|---|---|---|---|---|---|
| θ/ð | -3.58 | 77% | 65 | 65% | 40% | 1.41 |
| w/v | -4.63 | 95% | 17 | 94% | 29% | 0.26 |
| h/x | -2.27 | 56% | 18 | 44% | 62% | 0.07 |
| i/ɪ | -2.16 | 65% | 77 | 61% | 28% | 1.08 |
| æ/ɛ | -1.53 | 48% | 28 | 50% | 26% | 0.70 |
| final devoicing | -2.85 | 78% | 228 | 68% | 65% | 2.05 |
| ŋ/ŋg | -3.61 | 100% | 29 | 52% | 58% | 0.00 |

| test native | false flags /100 |
|---|---|
| english315 | 8.81 |
| english200 | 8.37 |
| english252 | 6.61 |
| english316 | 6.61 |
| english435 | 6.61 |
| english220 | 6.17 |
| english387 | 6.17 |
| english408 | 6.17 |
| english539 | 6.17 |
| english219 | 5.73 |
| english376 | 5.73 |
| english645 | 5.73 |
| english386 | 5.29 |
| english584 | 5.29 |
| english303 | 4.85 |
| english246 | 4.41 |
| english257 | 3.96 |
| english577 | 3.52 |
| english445 | 2.64 |
| english71 | 2.64 |
5-fold, 26 natives and 31 Russians pooled

| fit budget /100 | recall | native false flags /100 | natives over 5 | precision vs archive |
|---|---|---|---|---|
| 3.0 | 60.9% | 3.32 | 2 of 26 | 54.4% |
| 4.0 | 65.0% | 4.12 | 5 of 26 | 53.0% |
| 5.0 | 69.1% | 5.15 | 14 of 26 | 50.6% |
