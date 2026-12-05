#!/usr/bin/env python3
"""Measure the pinned LibIME decoder on Wanxiang's whole-sentence corpus."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen
import zipfile


HERE = Path(__file__).resolve().parent
WANXIANG_URL = "https://github.com/amzxyz/rime-wanxiang-data.git"
WANXIANG_COMMIT = "a97dfc3efb34466db92fc86f02d6498a6bfc241c"
BENCHMARK = Path("tools/benchmark/rime-schema-compare")
CORPORA = {
    "baidu_questions_answers_10M.txt": "a23f808fb790b183aec45c95a6a74c3d5f767ae45a626dcf4792c6b7ebe9dbad",
    "base.txt": "7d4789d40ee275cde0a31369290d23862252644901e3c6e9f5f82771150c441c",
    "model_evolution_data.txt": "04c3b793898257ef6fa6f5bfb989a3abc32b3f32e9400c1e26946d1501356a01",
    "news.txt": "b6661bcd8e875b1b38c3b2aaaa8b8f1f8ed915d013e7c273217942640a4474d1",
    "novel.txt": "689e9149da6dfde4f5f59459d1f5f4d7652303e279ff6edd89f0c034dba66633",
    "output_5M.txt": "9f53e5fd25e94b7a17513b4b4516dda20557e5ef2b7002010138d1f2d56ef412",
    "prose.txt": "c934b147098645a359f6a5942812c348979f57e77230f0d07e1d087ae8847909",
    "tech.txt": "063d68acef802eab8981871ab2ce59535d5c0704e9d490fb77fccf80f4fc13dd",
    "test.txt": "82fe472a6c1ed35428d3c50b90450e7e9a616bac9a53be8000efb51aa3a9925f",
}
BENCHMARK_HASHES = {
    "scripts/benchmark_sentences.py": "76c55f5d1a62bee7fb35f8b91fe24a30d345f6e1d14a287efe8961ad5a914c98",
    "src/rime_schema_compare/__init__.py": "afa6f66b0ed3a7dc18a395b66bc56cefa4263f84f5fd0b0e592eefd2ec6022c3",
    "src/rime_schema_compare/benchmark_common.py": "891e5de6eed63af67d195573f18fdfe07f67ef0254b2057879b1b784b0509a5a",
    "src/rime_schema_compare/eval_synonyms.py": "54488f39217a34742d65f26023123a38d1ea42ce6c9db0881283b9e428db8c83",
    "src/rime_schema_compare/metrics.py": "c2454aad4192e1cb8f4a67c86973bf0f7d787f550af7e857ae02aea696dd285d",
    "src/rime_schema_compare/text_pipeline.py": "365b5d2874c1aa9b167d36ee84ddbb6aed3ad3ecba109c3b02e556387263bedb",
}
PYPINYIN_MANIFEST_SHA = "148dba76ac4c40721a8a279a04f93b63ffb332edd1674ab60f61f7e420408d1f"
EXPECTED_ROWS = 223_535
TOOLCHAIN_PINS = {
    "libime_commit": "171edcf137001e8eb8274f53ec010058cda70b09",
    "fcitx5_commit": "a7f2528773ebfec98a20c49b6eea2333110b1c88",
    "kenlm_commit": "4cb443e60b7bf2c0ddf3c745378f76cb59e254e5",
}
APK_URL = (
    "https://github.com/choicky/fcitx5-android/releases/download/v0.1.3-fusion.17/"
    "org.fcitx.fcitx5.android-v0.1.3-fusion.17-0-g475ab88e-arm64-v8a-release.apk"
)
APK_SHA = "ce62d3acb7c56ec03e6f501d71da2ca1db9737c9ce17f63932d0315167774c41"
SYSTEM_HASHES = {
    "sc.dict": "38b9ca9a350b68fb3c4dd1028ccb9a4f4fb9a14d01a6a71839aa074bdd34ef10",
    "zh_CN.lm": "3588b3942c8fd62e1a6bd3bae8c7cadc0faf928c175b245224ed475862218387",
}
EXTRA_URL = "https://github.com/choicky/fusion-dictionaries/releases/download/dictionary-v2.0.0/rime-wanxiang.dict"
EXTRA_SHA = "492a452604f1d63ec1edf5682846291db72f3caadc3b6cc8e51af52fab3772da"
EXAMPLES = (
    ("cangmangdetianyashiwodeai", "苍茫的天涯是我的爱"),
    ("woxiangjintianqubeijing", "我想今天去北京"),
    ("mingtianxiawusandiankaishi", "明天下午三点开始"),
    ("changjiangdaqiaolianjieliangan", "长江大桥连接两岸"),
    ("chongqingshiqujintianxiayu", "重庆市区今天下雨"),
    ("qingbangwodingyizhanghuochepiao", "请帮我订一张火车票"),
)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(path, expected):
    actual = sha256(path)
    if actual != expected:
        raise ValueError(f"{path}: SHA-256 {actual}, expected {expected}")


def download(url, path, expected):
    if not path.exists():
        # Publish a cached download only after verifying all its bytes.
        with tempfile.TemporaryDirectory(dir=path.parent) as scratch:
            staging = Path(scratch, path.name)
            request = Request(url, headers={"User-Agent": "fusion-dictionaries-sentence-bench"})
            with urlopen(request, timeout=60) as response, staging.open("wb") as output:
                shutil.copyfileobj(response, output)
            verify(staging, expected)
            staging.replace(path)
    verify(path, expected)


def benchmark_checkout(work, run):
    checkout = work / "wanxiang"
    if not checkout.exists():
        with tempfile.TemporaryDirectory(dir=work) as scratch:
            staging = Path(scratch, "wanxiang")
            subprocess.run(["git", "init", "-q", staging], check=True)
            subprocess.run(["git", "-C", staging, "fetch", "--no-tags", "--depth=1",
                            WANXIANG_URL, WANXIANG_COMMIT], check=True)
            subprocess.run(["git", "-C", staging, "checkout", "-q", "--detach", "FETCH_HEAD"], check=True)
            staging.rename(checkout)
    revision = subprocess.check_output(["git", "-C", checkout, "rev-parse", "HEAD"], text=True).strip()
    if revision != WANXIANG_COMMIT:
        raise ValueError(f"{checkout}: expected benchmark commit {WANXIANG_COMMIT}, found {revision}")
    bench = checkout / BENCHMARK
    corpus = bench / "data/corpus"
    if {path.name for path in corpus.glob("*.txt")} != CORPORA.keys():
        raise ValueError("Benchmark corpus file set differs from the pin")
    if (bench / "data/eval_synonyms.json").exists():
        raise ValueError("The pinned benchmark uses built-in synonym defaults")
    for name, expected in CORPORA.items():
        verify(corpus / name, expected)
    for name, expected in BENCHMARK_HASHES.items():
        verify(bench / name, expected)
    files = sorted(path for path in (checkout / "pypinyin").rglob("*") if path.is_file())
    manifest = "".join(f"{sha256(path)}  {path.relative_to(checkout).as_posix()}\n" for path in files)
    if hashlib.sha256(manifest.encode("utf-8")).hexdigest() != PYPINYIN_MANIFEST_SHA:
        raise ValueError("Vendored pypinyin files differ from the pinned manifest")
    (run / "pypinyin.SHA256SUMS").write_text(manifest, encoding="utf-8")
    return checkout


def import_benchmark(checkout):
    # Import the upstream helpers from their verified checkout, without installing
    # or vendoring them here. Use the benchmark's default pypinyin dictionaries.
    sys.dont_write_bytecode = True
    os.environ.pop("PYPINYIN_NO_PHRASES", None)
    os.environ.pop("PYPINYIN_NO_DICT_COPY", None)
    sys.path[:0] = [str(checkout), str(checkout / BENCHMARK / "src")]


def prepare_inputs(checkout, run):
    start = time.perf_counter()
    import_benchmark(checkout)
    import pypinyin
    from rime_schema_compare.benchmark_common import default_corpus_files, prepare_corpus_segments
    from rime_schema_compare.text_pipeline import sentence_to_continuous_pinyin, split_sentences

    if pypinyin.__version__ != "0.53.0" or Path(pypinyin.__file__).parent != checkout / "pypinyin":
        raise ValueError("Unexpected pypinyin module")

    counts = {}
    with (run / "pinyin.txt").open("w", encoding="utf-8") as keys, \
         (run / "gold.tsv").open("w", encoding="utf-8") as labels:
        for corpus, label in default_corpus_files(checkout / BENCHMARK):
            segment_offset = 0
            counts[label] = 0
            with corpus.open(encoding="utf-8") as source:
                for line in source:
                    segments = split_sentences(line)
                    for entry in prepare_corpus_segments(segments, {}):
                        if entry is None:
                            continue
                        pinyin = sentence_to_continuous_pinyin(entry["text"])
                        if not pinyin:
                            continue  # The upstream benchmark skips missing input.
                        if "\n" in pinyin or "\r" in pinyin:
                            raise ValueError("Benchmark input does not fit the line cache")
                        index = segment_offset + entry["index"]
                        keys.write(f"{pinyin}\n")
                        labels.write(f"{label}\t{index}\t{entry['gold']}\n")
                        counts[label] += 1
                    segment_offset += len(segments)
        if sum(counts.values()) != EXPECTED_ROWS:
            raise ValueError(f"Unexpected corpus size after pinyin conversion: {counts}")
        for pinyin, _ in EXAMPLES:
            keys.write(f"{pinyin}\n")
    print(json.dumps({
        "corpus_rows": counts,
        "wall_s": time.perf_counter() - start,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }))


def prepare_assets(work):
    apk = work / "android-fusion17.apk"
    download(APK_URL, apk, APK_SHA)
    with zipfile.ZipFile(apk) as package:
        for name, expected in SYSTEM_HASHES.items():
            path = work / "official" / name
            if not path.exists():
                with tempfile.TemporaryDirectory(dir=path.parent) as scratch:
                    staged = Path(scratch, name)
                    with package.open(f"assets/usr/share/libime/{name}") as source, staged.open("wb") as output:
                        shutil.copyfileobj(source, output)
                    verify(staged, expected)
                    staged.replace(path)
            verify(path, expected)
    download(EXTRA_URL, work / "official/rime-wanxiang.dict", EXTRA_SHA)


def decode(work, run, prefix):
    toolchain = json.loads((prefix / "toolchain.json").read_text(encoding="utf-8"))
    if any(toolchain.get(key) != pin for key, pin in TOOLCHAIN_PINS.items()):
        raise ValueError("Build the pinned toolchain with tools/dict-builder/build-libime.sh first")
    verify(prefix / "bin/libime_pinyindict", toolchain["pinyindict_sha256"])
    build = run / "build"
    with (run / "build.log").open("w", encoding="utf-8") as log:
        prefix_path = f"{prefix};{prefix / 'fcitx5'}"
        subprocess.run(["cmake", "-S", HERE, "-B", build, "-DCMAKE_BUILD_TYPE=Release",
                        f"-DCMAKE_PREFIX_PATH={prefix_path}"], stdout=log, stderr=subprocess.STDOUT, check=True)
        subprocess.run(["cmake", "--build", build], stdout=log, stderr=subprocess.STDOUT, check=True)

    env = dict(os.environ, LD_LIBRARY_PATH=f"{prefix / 'lib'}:{prefix / 'fcitx5/lib'}")
    base = work / "official"
    command = [build / "sentence_bench", base / "zh_CN.lm", base / "sc.dict", run / "pinyin.txt"]
    measurements = {}
    for config, extra in (("A", []), ("B", [base / "rime-wanxiang.dict"])):
        log_path = run / f"{config}.stderr"
        with (run / f"{config}.txt").open("wb") as output, log_path.open("wb") as log:
            subprocess.run(command + extra, env=env, stdout=output, stderr=log, check=True)
        last = ""
        with log_path.open(encoding="utf-8") as log:
            for line in log:
                if line.strip():
                    last = line
        if not last:
            raise ValueError(f"{config}: decoder did not report its run statistics")
        measurements[config] = json.loads(last)
        if measurements[config]["rows"] != EXPECTED_ROWS + len(EXAMPLES):
            raise ValueError(f"{config}: decoder did not account for every input")
    return measurements


def score(checkout, run):
    import_benchmark(checkout)
    from rime_schema_compare import benchmark_common as bench
    from rime_schema_compare.metrics import sentence_exact_match

    synonyms, _ = bench.init_eval_synonyms(checkout / BENCHMARK, None)
    normalize = synonyms.normalize
    configs = ("A", "B")
    groups = ("both_same", "both_changed", "A_failed", "B_failed")
    samples = {group: [] for group in groups}
    totals = dict.fromkeys(groups, 0)
    randomizer = random.Random(20261206)
    per_corpus = {Path(name).stem: bench.init_stats(configs) for name in CORPORA}
    examples = []
    with (run / "gold.tsv").open(encoding="utf-8") as labels, \
         (run / "pinyin.txt").open(encoding="utf-8") as keys, \
         (run / "A.txt").open(encoding="utf-8") as a_out, \
         (run / "B.txt").open(encoding="utf-8") as b_out:
        for label, pinyin, a, b in zip(labels, keys, a_out, b_out):
            corpus, index, gold = label.rstrip("\n").split("\t")
            a, b, pinyin = a.rstrip("\n"), b.rstrip("\n"), pinyin.rstrip("\n")
            predictions = {"A": a, "B": b}
            hits = {}
            for config, prediction in predictions.items():
                stats = per_corpus[corpus][config]
                ok = bool(prediction.strip())
                stats["sentences_total"] += 1
                stats["decode_failed"] += not ok
                hits[config] = ok and sentence_exact_match(normalize(prediction), normalize(gold))
                stats["exact_matches"] += hits[config]
                bench.accumulate_char_metrics(stats, gold, prediction, ok, normalize)
            if all(hits.values()):
                continue
            if hits["A"] != hits["B"]:
                group = "B_failed" if hits["A"] else "A_failed"
            else:
                group = "both_same" if a == b else "both_changed"
            totals[group] += 1
            sample = {"corpus": corpus, "index": int(index), "pinyin": pinyin,
                      "gold": gold, "A": a, "B": b, "group": group}
            bucket = samples[group]
            if len(bucket) < 20:
                bucket.append(sample)
            elif (slot := randomizer.randrange(totals[group])) < 20:
                bucket[slot] = sample
        for expected_input, gold in EXAMPLES:
            pinyin, a, b = (stream.readline().rstrip("\n") for stream in (keys, a_out, b_out))
            if pinyin != expected_input:
                raise ValueError("Example input accounting differs")
            examples.append({"pinyin": pinyin, "gold": gold, "A": a, "B": b})
        if any(stream.readline() for stream in (keys, a_out, b_out)):
            raise ValueError("Unexpected rows after examples")

    summary = bench.aggregate_summaries(
        {name: bench.finalize_summary(stats, configs) for name, stats in per_corpus.items()},
        configs,
    )
    if any(stats["sentence_total"] != EXPECTED_ROWS for stats in summary.values()):
        raise ValueError("The decoder and corpus row counts differ")
    # The cache contains scored rows only. Inapplicable prefilter counters
    # from the upstream statistics template would be misleading zeros here.
    summary = {
        config: {key: value for key, value in stats.items() if not key.startswith("skipped_")}
        for config, stats in summary.items()
    }
    failures = [bucket[i] for i in range(20) for bucket in samples.values() if i < len(bucket)][:20]
    return {"summary": summary, "failure_groups": totals, "failures": failures, "examples": examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-root", required=True, type=Path, help="Scratch root outside the checkout")
    parser.add_argument("--libime-prefix", required=True, type=Path, help="Output of build-libime.sh")
    args = parser.parse_args()
    if sys.platform != "linux":
        parser.error("This harness uses Linux ru_maxrss units (KiB)")
    work = args.work_root.resolve()
    if work.is_relative_to(HERE.parents[1]):
        parser.error("--work-root must be outside the fusion-dictionaries checkout")
    (work / "official").mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="sentence-run-", dir=work))
    print(f"Run directory: {run}", flush=True)
    checkout = benchmark_checkout(work, run)
    prepare_assets(work)
    preparation = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-B", HERE / "run.py", "_prepare", checkout, run], text=True
    ))
    decoding = decode(work, run, args.libime_prefix.resolve())
    start = time.perf_counter()
    result = score(checkout, run)
    result.update({
        "wanxiang_commit": WANXIANG_COMMIT,
        "toolchain": TOOLCHAIN_PINS,
        "pinyin_sha256": sha256(run / "pinyin.txt"),
        "gold_sha256": sha256(run / "gold.tsv"),
        "prediction_sha256": {config: sha256(run / f"{config}.txt") for config in ("A", "B")},
        "preparation": preparation,
        "decoding": decoding,
        "scoring_wall_s": time.perf_counter() - start,
    })
    (run / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(run / "summary.json")


if __name__ == "__main__":
    if sys.argv[1:2] == ["_prepare"]:
        prepare_inputs(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        main()
