"""Filter converted training spans again before estimating a third model."""
from collections import Counter
import json
import sys

from corpus import HAN, exclusions, segment, vocabulary
from measure import ROOT, original, verify


def main():
    verify()
    raw = json.loads((ROOT / "training.json").read_text())
    expected = sum(s["rows"] for s in raw.values() if isinstance(s, dict))
    counts = Counter()
    overlaps = exclusions()
    words, lengths = vocabulary()
    path = ROOT / "simplified.txt"
    with path.open("x") as out:
        for row in sys.stdin:
            counts["lines"] += 1
            for line in HAN.findall(row):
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
    if counts["lines"] != expected:
        raise ValueError("incomplete conversion")
    report = dict(counts, sha256=original.sha256(path))
    (ROOT / "simplified.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
