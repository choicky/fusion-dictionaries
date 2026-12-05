#!/usr/bin/env python3
"""Run the published conformance cases and optionally check built indexes."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from index_contract import (
    CatalogError,
    client_compatible,
    validate_index,
    validate_semantics,
    validate_structure,
    verify_index_hash,
)


FIXTURES = Path(__file__).resolve().parent / "schema" / "conformance-fixtures.json"


def catalog_outcome(index) -> dict:
    try:
        validate_structure(index)
    except CatalogError:
        return {"structure": False, "semantics": None, "visible_ids": None}
    try:
        visible = validate_semantics(index)
    except CatalogError:
        return {"structure": True, "semantics": False, "visible_ids": None}
    return {"structure": True, "semantics": True, "visible_ids": visible}


def catalog_group(index, expected: dict) -> str:
    if not expected["structure"]:
        return "catalog structure rejected"
    if not expected["semantics"]:
        return "catalog semantics rejected"
    if len(expected["visible_ids"]) < len(index["dictionaries"]):
        return "catalog accepted with filtered entries"
    return "catalog accepted"


def run_fixtures() -> bool:
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    totals: Counter[str] = Counter()
    passed: Counter[str] = Counter()
    ids: set[str] = set()

    def compare(case: dict, group: str, actual, expected) -> None:
        case_id = case["id"]
        if case_id in ids:
            raise ValueError(f"duplicate conformance case ID: {case_id}")
        ids.add(case_id)
        totals[group] += 1
        if actual == expected:
            passed[group] += 1
        else:
            print(f"{case_id}: expected {expected!r}, got {actual!r}")

    for case in fixtures["catalog_cases"]:
        index, expected = case["index"], case["expect"]
        compare(case, catalog_group(index, expected), catalog_outcome(index), expected)
    for case in fixtures["client_version_cases"]:
        expected = case["accept"]
        actual = client_compatible(case["platform"], case["client_version"], case["minimum"])
        compare(case, "client version accepted" if expected else "client version rejected", actual, expected)
    hash_input = fixtures["index_hash"]["index_json"].encode("utf-8")
    validate_index(json.loads(hash_input))
    for case in fixtures["index_hash"]["cases"]:
        expected = case["accept"]
        compare(case, "index hash matched" if expected else "index hash rejected",
                verify_index_hash(hash_input, case["sha256"]), expected)

    for group, count in totals.items():
        print(f"{group}: {passed[group]}/{count} passed")
    print(f"total conformance: {sum(passed.values())}/{sum(totals.values())} passed")
    return passed == totals


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, action="append", default=[], help="Built index to validate")
    args = parser.parse_args()
    if not run_fixtures():
        return 1
    for path in args.index:
        visible = validate_index(json.loads(path.read_bytes()))
        print(f"{path}: valid v4 index, {len(visible)} visible entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
