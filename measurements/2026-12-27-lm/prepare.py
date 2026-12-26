"""Prepare the original harness, configuration A only. Run outside the checkout."""
import subprocess
import sys
import zipfile

from measure import BASE, DATA, HERE, PREFIX, ROOT, original, verify


def main():
    if ROOT.is_relative_to(HERE.parents[1]):
        sys.exit("Choose a work directory outside this repository")
    BASE.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    apk = ROOT / "android-fusion17.apk"
    original.download(original.APK_URL, apk, original.APK_SHA)
    with zipfile.ZipFile(apk) as package:
        for name, digest in original.SYSTEM_HASHES.items():
            path = BASE / name
            path.write_bytes(package.read("assets/usr/share/libime/" + name))
            original.verify(path, digest)
    checkout = original.benchmark_checkout(ROOT, DATA)
    subprocess.run([sys.executable, "-I", "-B", original.HERE / "run.py",
                    "_prepare", checkout, DATA], check=True)
    verify()
    build = DATA / "build"
    subprocess.run(["cmake", "-S", original.HERE, "-B", build, "-DCMAKE_BUILD_TYPE=Release",
                    f"-DCMAKE_PREFIX_PATH={PREFIX};{PREFIX / 'fcitx5'}"], check=True)
    subprocess.run(["cmake", "--build", build], check=True)


if __name__ == "__main__":
    main()
