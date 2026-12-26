# Replay on Linux x86-64

Work in fresh private directories. Keep downloads, text, binaries, temporary files and local predictions outside Git. Allow 30 GB for working files plus the free-space reserve. These steps use the [December 6 harness](../2026-12-06-sentence) unchanged. Its release APK and benchmark pins, hashes and notices apply. Only system assets are extracted. There is no extra dictionary.

The tested environment was GCC 15.2.0-16ubuntu1, Python 3.14.4, Boost 1.90.0, zstd 1.5.7, CMake and Ninja. The two independent static Boost archives for the trainer came from the Ubuntu resolute amd64 packages below. Extract with dpkg-deb -x into the private deps folder if needed. Verify against the distribution manifest before use.

| Package | Version | SHA-256 |
|---|---|---|
| libboost-program-options1.90-dev | 1.90.0-6ubuntu1 | a0ab262d574ae0e23be9d9f638f91d2cd945216f1310175a6e1eaad13d2ce29b |
| libboost-thread1.90-dev | 1.90.0-6ubuntu1 | cd5b5c4b1668c867e2bc5a6f638ba4279d7409d2ff50bce536ea8fb718987044 |

Parquet reader only, DuckDB 1.4.3, MIT, [PyPI](https://pypi.org/project/duckdb/1.4.3/#files), cp314-cp314-manylinux_2_26_x86_64.manylinux_2_28_x86_64 wheel SHA-256 1b35491db98ccd11d151165497c084a9d29d3dc42fc80abea2715a6c861ca43d. Unpack that verified wheel in the private duck directory. No product dependency.

From the repository root with WORK set to a new, absolute scratch directory, use Bash. Retain the scratch checkout of the manifest-pinned KenLM sources for training. The local build script below differs only in retaining the sources, removing the redundant prefix cleanup for a fresh prefix and limiting the job count.

```bash
set -eu
: "${WORK:?choose fresh scratch root}"
M=$PWD/measurements/2026-12-27-lm
export HOME=$WORK/home TMPDIR=$WORK/tmp
export XDG_CONFIG_HOME=$HOME/config XDG_DATA_HOME=$HOME/data XDG_CACHE_HOME=$HOME/cache
export XDG_RUNTIME_DIR=$HOME/run
mkdir -pm700 "$XDG_RUNTIME_DIR" "$TMPDIR"
test ! -e "$WORK/prefix"
sed -e '/^trap /d' -e '/^rm -rf /d' -e 's/--parallel$/--parallel 6/' \
  tools/dict-builder/build-libime.sh >"$WORK/toolchain"
bash "$WORK/toolchain" --source-root "$WORK" --prefix "$WORK/prefix"
cd "$WORK"
export LD_LIBRARY_PATH=$WORK/prefix/lib:$WORK/prefix/fcitx5/lib
export PYTHONPATH=$WORK/duck
python3 -B "$M/prepare.py"
for label in A A2 A3; do python3 -B "$M/measure.py" decode A "$label"; done
# One diagnostic child only, never a system-wide change
setarch "$(uname -m)" -R run/build/sentence_bench official/zh_CN.lm official/sc.dict \
  run/pinyin.txt >run/A4.txt 2>run/A4.stats
python3 -B "$M/measure.py" compare A A2 A3 A4 >diagnosis.json
python3 -B "$M/scores.py"
```

Stop before training unless the reference is within 0.05 percentage points of 72.53% and the run variation has been documented. Verify that the sample in scores.json covers differing rows. A missing score means that surface did not recur among full candidates in those short replays.

```bash
KENLM=$(realpath moqi-pinned-libime.*/libime/src/libime/core/kenlm)
test "$(git -C "$KENLM" rev-parse HEAD)" = 4cb443e60b7bf2c0ddf3c745378f76cb59e254e5
cmake -G Ninja -S "$M" -B kenbuild -DCMAKE_BUILD_TYPE=Release \
  -DKENLM="$KENLM" -DBOOST=$WORK/deps/usr/lib/x86_64-linux-gnu
ninja -C kenbuild -j4
python3 -B "$M/corpus.py"
bash "$M/train.sh"
python3 -B "$M/measure.py" sizes A Wide Compact >sizes.json
for pass in '' 2; do
  for model in Wide Compact; do
    python3 -B "$M/measure.py" decode "$model" "$model$pass"
  done
done
python3 -B "$M/measure.py" compare A A2 A3 A4 Wide Wide2 Compact Compact2 >all.json
python3 -B "$M/timing.py" Wide Compact
```

Only publish aggregate results. The raw caches, sample and decoder files must stay local. Compare the per-shard totals and training digest with training.json. Counts and wall times may vary across runs. The earlier harness handles sentence splitting, pinyin generation and scoring for the test set. For training, [corpus.py](corpus.py) scans the [six pinned files](sources.json) in manifest order, one DuckDB thread, article text only. The trainer uses modified Kneser-Ney estimation following [Heafield et al. 2013](https://aclanthology.org/P13-2121/).

The third model tests a script-normalization hypothesis raised by the first two runs. Use the Ubuntu OpenCC 1.1.9+ds1-4build1 development files, library and data (Apache 2.0), validated by [opencc.sha256](opencc.sha256). This is an offline preprocessing tool. No product code loads it for the comparison.

```bash
bash "$M/third.sh"
for label in Simplified Simplified2; do
  python3 -B "$M/measure.py" decode Simplified "$label"
done
python3 -B "$M/measure.py" sizes A Wide Compact Simplified >sizes.json
python3 -B "$M/measure.py" compare A A2 A3 A4 Wide Wide2 Compact Compact2 Simplified Simplified2 >full.json
python3 -B "$M/timing.py" Simplified
```

For the diagnostic only, run the same simplify executable on run/Wide.txt. Count changed lines and normalized exact matches against run/gold.tsv using the original scorer, excluding the last six predictions. Do not use converted output for any primary metric. The first timing command writes timing-Wide-Compact.json and the second timing-Simplified.json. Concatenate their rows after verifying identical sample digests. [timing.json](timing.json) contains the combined observations.
