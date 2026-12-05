#!/usr/bin/env python3
"""Verify byte-for-byte payload preservation for the first v4 release."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from build import download, sha256


BASELINE_TAG = "dictionary-v1.2.0"
ASSET_URL = f"https://github.com/choicky/fusion-dictionaries/releases/download/{BASELINE_TAG}"
BASELINE_SUMS_SHA256 = "1d459653e95d6cbb7d666bcab15f470ba7c7da7693bbf51b046095555c0b6f65"
ASSET_LINE = re.compile(r"([0-9a-f]{64})  ([a-z0-9]+(?:-[a-z0-9]+)*\.(?:dict|LICENSE|NOTICE))")
PAYLOAD_SUFFIXES = {".dict", ".LICENSE", ".NOTICE"}


def read_baseline(directory: Path) -> dict[str, str]:
    sums = directory / "SHA256SUMS"
    if sha256(sums) != BASELINE_SUMS_SHA256:
        raise ValueError(f"{BASELINE_TAG} SHA256SUMS does not match the pinned release")
    assets = {}
    for line in sums.read_text(encoding="ascii").splitlines():
        match = ASSET_LINE.fullmatch(line)
        if match is None:
            raise ValueError(f"invalid baseline asset line: {line!r}")
        digest, name = match.groups()
        if name in assets:
            raise ValueError(f"duplicate baseline asset: {name}")
        assets[name] = digest
    return assets


def fetch_baseline(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    download(f"{ASSET_URL}/SHA256SUMS", directory / "SHA256SUMS")
    for name, digest in read_baseline(directory).items():
        path = directory / name
        download(f"{ASSET_URL}/{name}", path)
        if sha256(path) != digest:
            raise ValueError(f"{BASELINE_TAG} asset hash mismatch: {name}")


def verify_replay(reference: Path, first: Path, second: Path) -> bool:
    expected = read_baseline(reference)
    builds = (first, second)
    matched = True
    for directory in (reference, *builds):
        names = {path.name for path in directory.iterdir() if path.suffix in PAYLOAD_SUFFIXES}
        if names != expected.keys():
            print(f"{directory}: unexpected {sorted(names - expected.keys())}, "
                  f"missing {sorted(expected.keys() - names)}")
            matched = False
    print(f"| Asset | {BASELINE_TAG} SHA-256 | Build 1 | Build 2 |")
    print("|---|---|---|---|")
    for name, digest in expected.items():
        baseline = reference / name
        if not baseline.is_file() or sha256(baseline) != digest:
            raise ValueError(f"{BASELINE_TAG} asset missing or corrupt: {name}")
        actual = [sha256(directory / name) if (directory / name).is_file() else "missing" for directory in builds]
        results = ["match" if value == digest else value for value in actual]
        print(f"| `{name}` | `{digest}` | {results[0]} | {results[1]} |")
        matched = matched and actual == [digest, digest]
    return matched


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("fetch", help="Download and verify the pinned baseline")
    fetch.add_argument("reference", type=Path)
    verify = commands.add_parser("verify", help="Compare both builds with the baseline")
    verify.add_argument("reference", type=Path)
    verify.add_argument("first", type=Path)
    verify.add_argument("second", type=Path)
    args = parser.parse_args()
    if args.command == "fetch":
        fetch_baseline(args.reference)
        return 0
    return 0 if verify_replay(args.reference, args.first, args.second) else 1


if __name__ == "__main__":
    raise SystemExit(main())
