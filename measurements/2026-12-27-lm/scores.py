"""Recover scores of differing outputs by replay. Print only row IDs and scores."""
import json
import subprocess

from measure import BASE, DATA, PREFIX, ROOT, original, verify


def main():
    verify()
    folder = ROOT / "score-probe"
    folder.mkdir(exist_ok=True)
    source = (original.HERE / "sentence_bench.cpp").read_text()
    marker = "const auto result = top->toString();"
    if source.count(marker) != 1:
        raise ValueError("decoder changed")
    probe = r"""
    for (const auto &candidate : candidates) {
        if (!candidate.sentence().empty() && candidate.sentence().back()->to()->index() == pinyin.size())
            std::cerr << rows << "\t" << std::hexfloat << candidate.score() << "\t" << candidate.toString() << "\n";
    }
    """
    (folder / "sentence_bench.cpp").write_text(source.replace(marker, probe + marker))
    (folder / "CMakeLists.txt").write_bytes((original.HERE / "CMakeLists.txt").read_bytes())
    build = folder / "build"
    subprocess.run(["cmake", "-S", folder, "-B", build, "-DCMAKE_BUILD_TYPE=Release",
                    f"-DCMAKE_PREFIX_PATH={PREFIX};{PREFIX / 'fcitx5'}"], check=True)
    subprocess.run(["cmake", "--build", build], check=True)
    pairs = []
    with (DATA / "A.txt").open() as a, (DATA / "A2.txt").open() as b, (DATA / "pinyin.txt").open() as keys:
        for i, (x, y, key) in enumerate(zip(a, b, keys), 1):
            if x != y:
                pairs.append((i, x.strip(), y.strip(), key))
            if len(pairs) == 30:
                break
    sample = folder / "sample.txt"
    sample.write_text("".join(row[-1] for row in pairs))
    scores = {}
    for _ in range(50):
        run = subprocess.run([build / "sentence_bench", BASE / "zh_CN.lm", BASE / "sc.dict", sample],
                             check=True, capture_output=True, text=True)
        for line in run.stderr.splitlines():
            if line.count("\t") == 2:
                row, score, text = line.split("\t")
                scores.setdefault((int(row), text), set()).add(float.fromhex(score))
    results = []
    for i, (row, x, y, _) in enumerate(pairs, 1):
        results.append(dict(row=row, A=sorted(scores.get((i, x), [])),
                            A2=sorted(scores.get((i, y), []))))
    (ROOT / "scores.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
