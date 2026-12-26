# Larger language models for sentence input · December 27, 2026

**Keep the current model.** None of the three larger models recovered the baseline's sentence accuracy. Even the best replacement missed 28,841 more sentences on balance, would add about 79 MB of compressed data, and used about 83 MiB more peak resident memory in this Linux decoder. There is no pin, product or release change.

[Source and licence survey](survey.md) · [Per-file, example and timing results](results.md) · [Replay](replay.md) · [Task and review decisions](https://github.com/choicky/fusion-controller/issues/180)

## First full runs

All 223,535 scored rows use the same [December 6 decoder](../2026-12-06-sentence/sentence_bench.cpp), verified system dictionary, pinyin and gold hashes, empty history and default options. Scores use the original synonym normalization. Character accuracy is one minus edits divided by gold length, clamped at zero, either pooled or averaged over sentences. The six examples run separately from the scores. All ten full runs returned a full candidate for every row.

| Model | Exact | Sentence % | Weighted char % | Mean char % | Corrected | Newly missed | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| A, local reference | 162,109 | 72.521 | 95.475 | 94.794 | — | — | — |
| Wide | 62,900 | 28.139 | 83.064 | 81.621 | 5,264 | 104,473 | −99,209 |
| Compact | 60,786 | 27.193 | 82.640 | 81.247 | 4,712 | 106,035 | −101,323 |
| Simplified | 133,268 | 59.618 | 92.697 | 91.365 | 11,682 | 40,523 | −28,841 |

The question-and-answer file and output_5M account for 223,176 rows. Simplified lost 15,214 and 13,589 net there respectively. Small files carry little weight. One file contributes no scored rows. Simplified gets the first short example right but loses the sixth, leaving five hits like A. See [all nine files and the six example IDs](results.md). Only aggregate results and public case numbers are recorded.

## Baseline discrepancy and repeats

The [December 6 count](https://github.com/choicky/fusion-dictionaries/pull/3) of 162,140 was **not reproduced**. The first A was 31 lower (0.0139 percentage points below the old exact fraction). The reviewer [revised the gate](https://github.com/choicky/fusion-controller/issues/180#issuecomment-8099232442) to within 0.05 percentage points of 72.53% with variation documented. A2 and A3 gave 162,108 and 162,112. One additional process with address randomization disabled gave 162,143. It is diagnostic only. The original A digest was f87bd92dc65bb56bce08b5af851f776f72a58534d3185ab31b0096d2adac42c6. Old and new builds used GCC 15.2.0, Boost 1.90, LibIME 1.1.17 and the same dependency sonames. The decoder executable and Pinyin library code sections matched. Core and Fcitx Utils code sections differed. Those differences cannot explain variation between runs of the same binary by themselves.

A and A2 differed on 684 predictions, 212 corrected and 213 lost. [Decoder frames](https://github.com/fcitx/libime/blob/171edcf137001e8eb8274f53ec010058cda70b09/src/libime/core/decoder.cpp#L107-L170) are inserted into the lattice in pointer-keyed unordered-map order. [Forward search](https://github.com/fcitx/libime/blob/171edcf137001e8eb8274f53ec010058cda70b09/src/libime/core/decoder.cpp#L212-L252) retains the first equally scoring parent. In 50 short replays of the first 30 differing rows, 28 competing pairs tied exactly. This is consistent with order affecting the first candidate. [Scores](scores.json) are from replays where the respective surfaces appeared. One-based rows 279 (−29.44919 vs −29.72212) and 5822 (−44.08195 vs −44.27072) remain unexplained.

[Repeat evidence](repeat.json) gives the prediction digests and paired totals. Ordinary runs had exact-count ranges of 4 for A, 0 for Wide, 6 for Compact and 7 for Simplified. Even Wide changed 401 individual predictions. Treat a difference within the larger same-model range as no demonstrated difference. All three aggregate deficits exceed that range. These are observations from a few repeats, without a population-level significance claim.

## Training and overlap

Three word trigrams were trained locally from one pinned Chinese Wikipedia snapshot, using KenLM 4cb443e from the LibIME pin and libime_slm_build_binary -s -a 22 -q 4 trie. The original LibIME and fcitx5 trees are unchanged.

- Scan all six shards in order. Keep continuous Han spans of at least five characters. Build an exclusion index from all nine original files using the benchmark splitter and Han-only normalization, plus every scored gold string and the six example targets. Apply the benchmark synonym mapping. Reject any span containing a complete indexed string anywhere. Count rejected training spans once even if they match several references.
- Out of 53,792,566 eligible spans, [160,912 were removed](training.json), covering 2,162,316 characters. Greedy longest matches in the 293,008 distinct Han entries from sc.dict yielded 388,175,801 tokens. Unmatched characters break a sequence. Short remnants drop out. No test line was added to training. This is a normalized substring check, with no claim about paraphrases or the training history of the shipped model.
- Wide pruned counts at 0/0/1 for unigrams, bigrams and trigrams. Compact used 0/2/4. Both retain the source's mix of scripts. As a separate diagnostic, converting Wide output to simplified changed 127,166 rows and raised exact matches to 133,505. That result informed an exploratory third run and is excluded from the comparison.
- Simplified removed token spaces, applied OpenCC t2s to each retained training line and repeated the same overlap and vocabulary filters. This excluded [90,438 additional spans](simplified.json), leaving 307,375,877 tokens. Pruning was 0/1/2. Both preprocessing and pruning changed, so their effects cannot be separated. No output-side conversion was applied for any headline score.

## Size and speed

[Byte counts and hashes](sizes.json) use raw bytes and level-six raw DEFLATE as a rough Android download proxy. APK storage, alignment, installed memory and real-device latency were not measured. Peak RSS here includes the whole Linux process.

| Model | File MB | Compressed MB | First full peak KiB | Median user ms/row vs paired A | Median wall ms/row vs paired A |
|---|---:|---:|---:|---:|---:|
| A | 34.74 | 29.44 | 49,952 | — | — |
| Wide | 246.17 | 232.18 | 255,368 | 3.248 vs 1.952 | 3.253 vs 1.962 |
| Compact | 70.84 | 64.18 | 85,244 | 2.932 vs 2.150 | 2.936 vs 2.158 |
| Simplified | 121.73 | 108.03 | 135,088 | 3.366 vs 2.252 | 3.372 vs 2.255 |

The machine was busy. The initial 662-second A run is excluded from speed comparisons. Each model alternated with A in five consecutive A/model pairs on the same fixed 5,000-row sample, one process at a time. User CPU comes from GNU time and includes startup. Wall time comes from the harness. [Individual timings and load averages](timing.json) include model load, per-process memory and one-, five- and fifteen-minute system load. The first two CPU gaps exceeded the respective within-model ranges. For Simplified the 1.114 ms median gap was smaller than A's 1.728 ms range and its own 1.886 ms range. **No speed difference was demonstrated for Simplified.** The same caution applies to its wall time. Results concern this host and this decoder only. Neither line was built with an experimental model.
