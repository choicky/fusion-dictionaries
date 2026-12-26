# Paired results

Accuracy percentages are sentence exact, weighted character and mean sentence character. Deltas are paired against the first local A. Empty files have no denominator. A prime denotes the second full run of the trained model.

## baidu_questions_answers_10M

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 151241 | 118871 | 78.597 | 96.876 | 96.657 | — | — | — |
| Wide | 151241 | 48622 | 32.149 | 85.498 | 84.774 | 3733 | 73982 | -70249 |
| Wide′ | 151241 | 48620 | 32.147 | 85.496 | 84.772 | 3730 | 73981 | -70251 |
| Compact | 151241 | 46417 | 30.691 | 84.961 | 84.255 | 3178 | 75632 | -72454 |
| Compact′ | 151241 | 46411 | 30.687 | 84.960 | 84.255 | 3173 | 75633 | -72460 |
| Simplified | 151241 | 103657 | 68.538 | 95.150 | 94.653 | 8427 | 23641 | -15214 |
| Simplified′ | 151241 | 103647 | 68.531 | 95.150 | 94.653 | 8425 | 23649 | -15224 |

## base

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 113 | 68 | 60.177 | 91.518 | 90.052 | — | — | — |
| Wide | 113 | 26 | 23.009 | 79.729 | 77.975 | 6 | 48 | -42 |
| Wide′ | 113 | 26 | 23.009 | 79.729 | 77.975 | 6 | 48 | -42 |
| Compact | 113 | 27 | 23.894 | 78.965 | 77.378 | 6 | 47 | -41 |
| Compact′ | 113 | 27 | 23.894 | 78.965 | 77.378 | 6 | 47 | -41 |
| Simplified | 113 | 63 | 55.752 | 89.822 | 87.885 | 12 | 17 | -5 |
| Simplified′ | 113 | 63 | 55.752 | 89.822 | 87.885 | 12 | 17 | -5 |

## model_evolution_data

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 0 | — | — | — | — | — | — |
| Wide | 0 | 0 | — | — | — | 0 | 0 | 0 |
| Wide′ | 0 | 0 | — | — | — | 0 | 0 | 0 |
| Compact | 0 | 0 | — | — | — | 0 | 0 | 0 |
| Compact′ | 0 | 0 | — | — | — | 0 | 0 | 0 |
| Simplified | 0 | 0 | — | — | — | 0 | 0 | 0 |
| Simplified′ | 0 | 0 | — | — | — | 0 | 0 | 0 |

## news

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 36 | 32 | 88.889 | 97.465 | 97.715 | — | — | — |
| Wide | 36 | 19 | 52.778 | 87.042 | 86.712 | 1 | 14 | -13 |
| Wide′ | 36 | 19 | 52.778 | 87.042 | 86.712 | 1 | 14 | -13 |
| Compact | 36 | 20 | 55.556 | 90.704 | 89.826 | 1 | 13 | -12 |
| Compact′ | 36 | 20 | 55.556 | 90.704 | 89.826 | 1 | 13 | -12 |
| Simplified | 36 | 27 | 75.000 | 95.211 | 94.202 | 2 | 7 | -5 |
| Simplified′ | 36 | 27 | 75.000 | 95.211 | 94.202 | 2 | 7 | -5 |

## novel

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 136 | 88 | 64.706 | 94.329 | 94.217 | — | — | — |
| Wide | 136 | 31 | 22.794 | 80.705 | 80.536 | 4 | 61 | -57 |
| Wide′ | 136 | 31 | 22.794 | 80.705 | 80.536 | 4 | 61 | -57 |
| Compact | 136 | 28 | 20.588 | 78.838 | 78.975 | 2 | 62 | -60 |
| Compact′ | 136 | 28 | 20.588 | 78.907 | 79.032 | 2 | 62 | -60 |
| Simplified | 136 | 70 | 51.471 | 91.079 | 90.650 | 10 | 28 | -18 |
| Simplified′ | 136 | 69 | 50.735 | 91.010 | 90.569 | 9 | 28 | -19 |

## output_5M

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 71935 | 42997 | 59.772 | 91.537 | 90.882 | — | — | — |
| Wide | 71935 | 14174 | 19.704 | 76.214 | 74.995 | 1519 | 30342 | -28823 |
| Wide′ | 71935 | 14176 | 19.707 | 76.215 | 74.996 | 1521 | 30342 | -28821 |
| Compact | 71935 | 14272 | 19.840 | 76.107 | 74.927 | 1524 | 30249 | -28725 |
| Compact′ | 71935 | 14272 | 19.840 | 76.110 | 74.929 | 1524 | 30249 | -28725 |
| Simplified | 71935 | 29408 | 40.881 | 85.793 | 84.456 | 3229 | 16818 | -13589 |
| Simplified′ | 71935 | 29412 | 40.887 | 85.794 | 84.456 | 3229 | 16814 | -13585 |

## prose

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 38 | 20 | 52.632 | 92.886 | 92.579 | — | — | — |
| Wide | 38 | 12 | 31.579 | 82.927 | 82.643 | 0 | 8 | -8 |
| Wide′ | 38 | 12 | 31.579 | 82.927 | 82.643 | 0 | 8 | -8 |
| Compact | 38 | 7 | 18.421 | 83.130 | 82.397 | 0 | 13 | -13 |
| Compact′ | 38 | 7 | 18.421 | 83.130 | 82.397 | 0 | 13 | -13 |
| Simplified | 38 | 16 | 42.105 | 89.431 | 89.214 | 1 | 5 | -4 |
| Simplified′ | 38 | 16 | 42.105 | 89.431 | 89.214 | 1 | 5 | -4 |

## tech

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 31 | 29 | 93.548 | 99.279 | 99.540 | — | — | — |
| Wide | 31 | 14 | 45.161 | 86.779 | 86.515 | 1 | 16 | -15 |
| Wide′ | 31 | 14 | 45.161 | 86.779 | 86.515 | 1 | 16 | -15 |
| Compact | 31 | 13 | 41.935 | 87.260 | 86.210 | 1 | 17 | -16 |
| Compact′ | 31 | 13 | 41.935 | 87.260 | 86.210 | 1 | 17 | -16 |
| Simplified | 31 | 24 | 77.419 | 97.356 | 97.274 | 1 | 6 | -5 |
| Simplified′ | 31 | 24 | 77.419 | 97.356 | 97.274 | 1 | 6 | -5 |

## test

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 5 | 4 | 80.000 | 96.825 | 97.143 | — | — | — |
| Wide | 5 | 2 | 40.000 | 82.540 | 85.075 | 0 | 2 | -2 |
| Wide′ | 5 | 2 | 40.000 | 82.540 | 85.075 | 0 | 2 | -2 |
| Compact | 5 | 2 | 40.000 | 88.889 | 91.266 | 0 | 2 | -2 |
| Compact′ | 5 | 2 | 40.000 | 88.889 | 91.266 | 0 | 2 | -2 |
| Simplified | 5 | 3 | 60.000 | 95.238 | 95.476 | 0 | 1 | -1 |
| Simplified′ | 5 | 3 | 60.000 | 95.238 | 95.476 | 0 | 1 | -1 |

## total

| Run | Rows | Exact | Sentence % | Weighted % | Mean % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 223535 | 162109 | 72.521 | 95.475 | 94.794 | — | — | — |
| Wide | 223535 | 62900 | 28.139 | 83.064 | 81.621 | 5264 | 104473 | -99209 |
| Wide′ | 223535 | 62900 | 28.139 | 83.063 | 81.621 | 5263 | 104472 | -99209 |
| Compact | 223535 | 60786 | 27.193 | 82.640 | 81.247 | 4712 | 106035 | -101323 |
| Compact′ | 223535 | 60780 | 27.190 | 82.640 | 81.248 | 4707 | 106036 | -101329 |
| Simplified | 223535 | 133268 | 59.618 | 92.697 | 91.365 | 11682 | 40523 | -28841 |
| Simplified′ | 223535 | 133261 | 59.615 | 92.697 | 91.365 | 11679 | 40527 | -28848 |

## Short examples

Numbers refer to the [six public cases in source order](../2026-12-06-sentence/run.py). The table gives normalized exact matches outside corpus scores.

| Run | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| A | miss | hit | hit | hit | hit | hit |
| A2 | miss | hit | hit | hit | hit | hit |
| A3 | miss | hit | hit | hit | hit | hit |
| A4 | miss | hit | hit | hit | hit | hit |
| Wide | miss | hit | miss | hit | hit | miss |
| Wide2 | miss | hit | miss | hit | hit | miss |
| Compact | miss | hit | miss | hit | miss | miss |
| Compact2 | miss | hit | miss | hit | miss | miss |
| Simplified | hit | hit | hit | hit | hit | miss |
| Simplified2 | hit | hit | hit | hit | hit | miss |

## Process measurements

Full-run load includes system dictionary, model and IME/context initialization. Peak RSS includes the whole decoder process. For decode speed see the paired sample below.

| Run | Load ms | Peak KiB | Rejected | No full result |
|---|---:|---:|---:|---:|
| A | 60.98 | 49952 | 0 | 0 |
| A2 | 24.11 | 50004 | 0 | 0 |
| A3 | 15.26 | 49988 | 0 | 0 |
| A4 | 18.52 | 49828 | 0 | 0 |
| Wide | 49.04 | 255368 | 0 | 0 |
| Wide2 | 46.71 | 256876 | 0 | 0 |
| Compact | 101.92 | 85244 | 0 | 0 |
| Compact2 | 18.73 | 85500 | 0 | 0 |
| Simplified | 18.31 | 135088 | 0 | 0 |
| Simplified2 | 13.99 | 135292 | 0 | 0 |

## Alternating sample

Each cell gives median [min, max] across five observations. CPU and wall are milliseconds per sentence including startup. Load average is the one-minute value at both boundaries of each process. All three load averages and each individual pair appear in [timing.json](timing.json).

| Comparison | Run | User CPU | Wall | Load ms | Peak KiB | 1 min load |
|---|---|---|---|---|---|---|
| Wide | A | 1.9520 [1.8600, 2.1260] | 1.9617 [1.8625, 2.1287] | 15.6160 [15.1826, 15.8087] | 48312.0000 [48040.0000, 48348.0000] | 5.0029 [4.2212, 6.5386] |
| Wide | Wide | 3.2480 [3.2000, 3.4300] | 3.2527 [3.2045, 3.4364] | 30.9860 [29.7219, 31.2570] | 254932.0000 [254880.0000, 255032.0000] | 4.8899 [4.2212, 5.9204] |
| Compact | A | 2.1500 [2.0400, 2.2380] | 2.1579 [2.0422, 2.2645] | 15.8886 [15.0037, 16.7132] | 48100.0000 [48088.0000, 48224.0000] | 4.2749 [3.8794, 5.0928] |
| Compact | Compact | 2.9320 [2.8400, 3.0600] | 2.9358 [2.8429, 3.0858] | 19.0906 [18.3643, 21.2119] | 83612.0000 [83228.0000, 83696.0000] | 4.5095 [3.8794, 5.1216] |
| Simplified | A | 2.2520 [1.9520, 3.6800] | 2.2552 [1.9554, 3.7375] | 16.8204 [15.7935, 26.8842] | 48428.0000 [48308.0000, 48516.0000] | 11.2800 [7.5869, 17.5044] |
| Simplified | Simplified | 3.3660 [2.5520, 4.4380] | 3.3718 [2.5538, 4.5282] | 14.6036 [14.3210, 22.3226] | 133500.0000 [133336.0000, 133652.0000] | 11.2800 [7.5869, 20.3115] |
