"""Run from a private work directory. Keep all text outside the repository."""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-06-sentence"))
import run as original

ROOT = Path.cwd()
DATA = ROOT / "run"
BASE = ROOT / "official"
PREFIX = ROOT / "prefix"
CACHE = {"pinyin.txt": "0ac6f927a61797d5f3a8f6afeffdd6eb68bb4a40a306850d998ce7302cbb06f6",
         "gold.tsv": "8753fb1079b042ed8e63000eee6e09319892db9ffed6e3a7f756be930b9e4292"}


def verify():
    pins = json.loads((PREFIX / "toolchain.json").read_text())
    for key, value in original.TOOLCHAIN_PINS.items():
        if pins[key] != value:
            raise ValueError(key)
    original.verify(PREFIX / "bin/libime_pinyindict", pins["pinyindict_sha256"])
    for name, digest in original.SYSTEM_HASHES.items():
        original.verify(BASE / name, digest)
    for name, digest in CACHE.items():
        original.verify(DATA / name, digest)


def size(path):
    compressor = zlib.compressobj(6, wbits=-15)
    with path.open("rb") as stream:
        compressed = sum(len(compressor.compress(b)) for b in iter(
            lambda: stream.read(1024 * 1024), b""))
    return {"bytes": path.stat().st_size, "deflate_bytes": compressed + len(compressor.flush()),
            "sha256": original.sha256(path)}


def model(name):
    return BASE / "zh_CN.lm" if name == "A" else ROOT / (name + ".lm")


def decode(name, label):
    output = DATA / (label + ".txt")
    stats = output.with_suffix(".stats")
    cmd = [DATA / "build/sentence_bench", model(name), BASE / "sc.dict", DATA / "pinyin.txt"]
    with output.open("xb") as out, stats.open("xb") as err:
        subprocess.run(cmd, stdout=out, stderr=err, check=True)


def compare(labels):
    checkout = original.benchmark_checkout(ROOT, DATA)
    original.import_benchmark(checkout)
    from rime_schema_compare import benchmark_common as bench
    from rime_schema_compare.metrics import sentence_exact_match

    norm = bench.init_eval_synonyms(checkout / original.BENCHMARK, None)[0].normalize
    gold = [line.rstrip("\n").split("\t") for line in (DATA / "gold.tsv").open()]
    outputs = {}
    report = {"runs": {}, "pairwise": {}}
    for label in labels:
        path = DATA / (label + ".txt")
        lines = path.read_text().splitlines()
        run = json.loads(path.with_suffix(".stats").read_text().splitlines()[-1])
        if len(lines) != run["rows"] or len(lines) != len(gold) + len(original.EXAMPLES):
            raise ValueError(label)
        run["decode_ms_per_row"] = 1000 * run["decode_s"] / len(lines)
        run["prediction_sha256"] = original.sha256(path)
        run["example_hits"] = [sentence_exact_match(norm(pred), norm(ref))
                               for pred, (_, ref) in zip(lines[len(gold):], original.EXAMPLES, strict=True)]
        report["runs"][label] = run
        outputs[label] = lines[:len(gold)]
    per = {Path(n).stem: bench.init_stats(labels) for n in original.CORPORA}
    hits = {label: [] for label in labels}
    for i, (file, _, ref) in enumerate(gold):
        for label in labels:
            pred = outputs[label][i]
            ok = bool(pred.strip())
            hit = ok and sentence_exact_match(norm(pred), norm(ref))
            hits[label].append(hit)
            st = per[file][label]
            st["sentences_total"] += 1
            st["decode_failed"] += not ok
            st["exact_matches"] += hit
            bench.accumulate_char_metrics(st, ref, pred, ok, norm)
    summary = {key: bench.finalize_summary(value, labels) for key, value in per.items()}
    summary["total"] = bench.aggregate_summaries(summary, labels)
    fields = ("sentence_total", "exact_matches", "decode_failed", "sentence_accuracy",
              "character_accuracy", "character_accuracy_mean_of_sentences")
    for key, rows in summary.items():
        for label, row in rows.items():
            rows[label] = {k: row[k] for k in fields}
            if not row["sentence_total"]:
                rows[label]["sentence_accuracy"] = None
    report["accuracy"] = summary
    for left, right in itertools.combinations(labels, 2):
        counts = {key: dict(changed=0, corrected=0, lost=0) for key in summary}
        for i, (file, _, _) in enumerate(gold):
            if outputs[left][i] == outputs[right][i]:
                continue
            for key in (file, "total"):
                c = counts[key]
                c["changed"] += 1
                c["corrected"] += hits[right][i] and not hits[left][i]
                c["lost"] += hits[left][i] and not hits[right][i]
        for c in counts.values():
            c["net"] = c["corrected"] - c["lost"]
        report["pairwise"][left + "-" + right] = counts
    return report


if __name__ == "__main__":
    if ROOT.is_relative_to(HERE.parents[1]):
        sys.exit("Use a work directory outside the repository")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["decode", "compare", "sizes"])
    parser.add_argument("labels", nargs="+")
    args = parser.parse_args()
    verify()
    if args.action == "decode":
        decode(*args.labels)
    elif args.action == "sizes":
        print(json.dumps({n: size(model(n)) for n in args.labels}, indent=2))
    else:
        print(json.dumps(compare(args.labels), indent=2))
