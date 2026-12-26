"""Build private training inputs only after verifying the experiment gate."""
import collections
import json
from pathlib import Path
import re
import shutil
import subprocess

from measure import BASE, DATA, HERE, PREFIX, ROOT, original, verify

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+")


def fetch():
    manifest = json.loads((HERE / "sources.json").read_text())
    for path, digest in manifest["files"].items():
        local = ROOT / Path(path).name
        original.download(manifest["source"] + path, local, digest)
        yield local


def exclusions():
    checkout = original.benchmark_checkout(ROOT, DATA)
    original.import_benchmark(checkout)
    from rime_schema_compare import benchmark_common as bench
    from rime_schema_compare.text_pipeline import split_sentences

    norm = bench.init_eval_synonyms(checkout / original.BENCHMARK, None)[0].normalize
    # Index complete normalized benchmark segments by five-character prefix.
    # Each emitted line contains at least five Han characters.
    index = collections.defaultdict(set)
    for file, _ in bench.default_corpus_files(checkout / original.BENCHMARK):
        with file.open() as source:
            for line in source:
                for segment in split_sentences(line):
                    key = norm("".join(HAN.findall(segment)))
                    if len(key) >= 5:
                        index[key[:5]].add(key)
    with (DATA / "gold.tsv").open() as labels:
        for row in labels:
            key = norm(row.split("\t")[-1])
            if len(key) < 5:
                raise ValueError("short benchmark row")
            index[key[:5]].add(key)
    for _, phrase in original.EXAMPLES:
        key = norm(phrase)
        index[key[:5]].add(key)

    def overlaps(line):
        line = norm(line)
        for start in range(len(line) - 4):
            candidates = index.get(line[start:start + 5])
            if candidates and any(line.startswith(key, start) for key in candidates):
                return True
        return False
    return overlaps


def vocabulary():
    dump = subprocess.check_output([PREFIX / "bin/libime_pinyindict", "-d",
                                    BASE / "sc.dict", "-"], text=True)
    words = {row.split()[0] for row in dump.splitlines()}
    words = {w for w in words if HAN.fullmatch(w)}
    lengths = collections.defaultdict(set)
    for w in words:
        lengths[w[0]].add(len(w))
    return words, {c: sorted(s, reverse=True) for c, s in lengths.items()}


def segment(line, words, lengths):
    """Longest dictionary match. Unknown characters break, never join, contexts."""
    start = 0
    result = []
    while start < len(line):
        for length in lengths.get(line[start], ()):
            end = start + length
            if end <= len(line) and line[start:end] in words:
                result.append(line[start:end])
                start = end
                break
        else:
            if result:
                yield result
            result = []
            start += 1
    if result:
        yield result


def main():
    import duckdb

    verify()
    if shutil.disk_usage(ROOT).free < 80_000_000_000:
        raise RuntimeError("insufficient headroom")
    files = list(fetch())
    overlaps = exclusions()
    words, lengths = vocabulary()
    db = duckdb.connect(config={"threads": 1, "memory_limit": "1GB"})
    stats = {}
    with (ROOT / "train.txt").open("x") as out:
        for file in files:
            counts = collections.Counter()
            cursor = db.execute("SELECT text FROM read_parquet(?)", [str(file)])
            while batch := cursor.fetchmany(256):
                for (text,) in batch:
                    counts["articles"] += 1
                    for line in HAN.findall(text):
                        if len(line) < 5:
                            continue
                        counts["spans"] += 1
                        if overlaps(line):
                            counts["excluded_spans"] += 1
                            counts["excluded_chars"] += len(line)
                            continue
                        for tokens in segment(line, words, lengths):
                            if sum(map(len, tokens)) >= 5:
                                out.write(" ".join(tokens) + "\n")
                                counts["rows"] += 1
                                counts["tokens"] += len(tokens)
            stats[file.name] = dict(counts)
            print(file.name, dict(counts), flush=True)
    if sum(s["articles"] for s in stats.values()) != 1_384_748:
        raise ValueError("unexpected article count")
    stats["vocabulary"] = len(words)
    stats["sha256"] = original.sha256(ROOT / "train.txt")
    (ROOT / "training.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    main()
