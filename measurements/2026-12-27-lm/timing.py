"""Alternating CPU/wall measurements using the same fixed 5,000 corpus rows."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys

from measure import BASE, DATA, ROOT, model, original, verify


def time_one(name, sample, number):
    usage = ROOT / "cpu.txt"
    stats = ROOT / "timing.stderr"
    command = ["/usr/bin/time", "-f", "%U", "-o", usage, DATA / "build/sentence_bench",
               model(name), BASE / "sc.dict", sample]
    before = os.getloadavg()
    with stats.open("wb") as err:
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=err, check=True,
                       env=dict(os.environ, LC_ALL="C"))
    after = os.getloadavg()
    row = json.loads(stats.read_text().splitlines()[-1])
    if row["rows"] != 5000:
        raise ValueError("short run")
    row.update(name=name, pair=number, user_ms=float(usage.read_text()) / 5,
               wall_ms=row["wall_s"] / 5, load_before=before, load_after=after)
    return row


def main():
    verify()
    keys = (DATA / "pinyin.txt").read_text().splitlines()
    indices = sorted(random.Random(20261227).sample(range(original.EXPECTED_ROWS), 5000))
    sample = ROOT / "timing.txt"
    sample.write_text("".join(keys[i] + "\n" for i in indices))
    report = {"sample_sha256": original.sha256(sample), "rows": []}
    del keys
    for name in sys.argv[1:]:
        for pair in range(1, 6):
            for label in ("A", name):
                row = time_one(label, sample, pair)
                row["comparison"] = name
                report["rows"].append(row)
                print(name, pair, label, row["user_ms"], row["wall_ms"], flush=True)
                Path("timing-" + "-".join(sys.argv[1:]) + ".json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
