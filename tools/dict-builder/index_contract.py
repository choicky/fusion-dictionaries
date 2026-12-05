"""Dependency-free validation of the published dictionary index contract."""
from __future__ import annotations

import hashlib
import json
import re
from functools import cache
from pathlib import Path
from urllib.parse import urlsplit


SCHEMA_PATH = Path(__file__).resolve().parent / "schema" / "index.schema.json"
# Unicode White_Space. Control characters and line/paragraph separators are
# already rejected by the schema before this set is used for trimming.
_WHITE_SPACE = "\t\n\v\f\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
_TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
_KEYWORDS = {
    "$schema", "$defs", "$ref", "$comment", "title", "type", "const", "enum",
    "pattern", "minimum", "maximum", "properties", "required", "items",
    "dependentRequired", "x-trimmedLength",
}
_ARTIFACT_SUFFIXES = {"artifact": ".dict", "license_file": ".LICENSE", "notice_file": ".NOTICE"}
_INT32_MAX = 2147483647


class CatalogError(ValueError):
    """The index failed validation."""


@cache
def _schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def categories() -> tuple[str, ...]:
    return tuple(_schema()["$defs"]["category"]["enum"])


def _definition(rule: dict) -> dict:
    if "$ref" not in rule:
        return rule
    prefix = "#/$defs/"
    reference = rule["$ref"]
    if not reference.startswith(prefix) or len(rule) != 1:
        raise RuntimeError(f"unsupported catalog schema reference: {rule}")
    return _schema()["$defs"][reference.removeprefix(prefix)]


def _validate_structure(value, rule: dict, path: str) -> None:
    """Check the fixed subset of JSON Schema keywords used by this catalog."""
    rule = _definition(rule)
    unsupported = rule.keys() - _KEYWORDS
    if unsupported:
        raise RuntimeError(f"unsupported catalog schema keywords: {sorted(unsupported)}")
    kind = rule.get("type")
    if kind:
        is_integer_number = kind == "integer" and type(value) is float and value.is_integer()
        if type(value) is not _TYPES[kind] and not is_integer_number:
            raise CatalogError(f"{path}: expected {kind}")
    if "const" in rule and value != rule["const"]:
        raise CatalogError(f"{path}: expected {rule['const']!r}")
    if "enum" in rule and value not in rule["enum"]:
        raise CatalogError(f"{path}: expected one of {rule['enum']}")
    if "pattern" in rule and not re.search(rule["pattern"], value):
        raise CatalogError(f"{path}: invalid string format")
    if "minimum" in rule and value < rule["minimum"]:
        raise CatalogError(f"{path}: below minimum {rule['minimum']}")
    if "maximum" in rule and value > rule["maximum"]:
        raise CatalogError(f"{path}: above maximum {rule['maximum']}")
    if kind == "object":
        required = set(rule.get("required", ()))
        for key, dependencies in rule.get("dependentRequired", {}).items():
            if key in value:
                required.update(dependencies)
        missing = required - value.keys()
        if missing:
            raise CatalogError(f"{path}: missing {', '.join(sorted(missing))}")
        for key, child in rule.get("properties", {}).items():
            if key in value:
                _validate_structure(value[key], child, f"{path}.{key}")
    if kind == "array":
        for number, item in enumerate(value):
            _validate_structure(item, rule["items"], f"{path}[{number}]")


def validate_structure(index) -> None:
    """Check v4 field types, required members and formats."""
    _validate_structure(index, _schema(), "$")


def _validate_copy(values: dict, definition: str, path: str) -> None:
    for key, rule in _schema()["$defs"][definition]["properties"].items():
        bounds = _definition(rule).get("x-trimmedLength")
        if bounds is None:
            continue
        text = values[key]
        if re.search(r"[\ud800-\udfff]", text):
            raise CatalogError(f"{path}.{key}: unpaired surrogate")
        length = len(text.strip(_WHITE_SPACE))
        if not bounds["minimum"] <= length <= bounds["maximum"]:
            raise CatalogError(f"{path}.{key}: invalid length after trimming ({length} code points)")


def _validate_https(url: str, path: str) -> None:
    try:
        parts = urlsplit(url)
        parts.port  # urlsplit checks the port when it is read.
        host = parts.hostname
    except ValueError as exc:
        raise CatalogError(f"{path}: invalid HTTPS URL") from exc
    if not host or "\\" in parts.netloc:
        raise CatalogError(f"{path}: invalid HTTPS host")


def _version_numbers(platform: str, version: str, *, client: bool = False) -> tuple[int, ...]:
    value = version.replace("-fusion.", ".") if client and platform == "android" else version
    rule = _schema()["properties"]["min_client_versions"]["properties"][platform]
    _validate_structure(value, rule, f"{platform} version")
    parts = tuple(piece.lstrip("0") or "0" for piece in value.split("."))
    if any(len(piece) > 10 or int(piece) > _INT32_MAX for piece in parts):
        raise CatalogError(f"{platform} version component out of range")
    return tuple(int(piece) for piece in parts) + (0,) * (4 - len(parts))


def client_compatible(platform: str, version: str, minimum: str) -> bool:
    """Compare a platform's version against the v4 minimum."""
    return _version_numbers(platform, version, client=True) >= _version_numbers(platform, minimum)


def verify_index_hash(data: bytes, expected: str) -> bool:
    """Compare the pin against the original bytes, before parsing."""
    return hashlib.sha256(data).hexdigest() == expected


def validate_semantics(index: dict) -> list[str]:
    """Check a structurally valid index and return the visible IDs in order."""
    for platform in ("windows", "android"):
        _version_numbers(platform, index["min_client_versions"][platform])
    _validate_https(index["build"]["official"]["url"], "$.build.official.url")
    for category in categories():
        _validate_copy(index["categories"][category], "categoryCopy", f"$.categories.{category}")

    seen: set[str] = set()
    visible: list[str] = []
    for item in index["dictionaries"]:
        key = item["id"]
        if key in seen:
            raise CatalogError(f"duplicate dictionary ID: {key}")
        seen.add(key)
        for field, suffix in _ARTIFACT_SUFFIXES.items():
            if item[field] != key + suffix:
                raise CatalogError(f"{key}.{field}: expected {key + suffix}")
        for field in ("size", "entry_count"):
            if type(item[field]) is not int:
                raise CatalogError(f"{key}.{field}: expected a JSON integer token")
        for field in ("source_repository", "license_url"):
            _validate_https(item[field], f"{key}.{field}")
        _validate_copy(item, "dictionary", key)
        if item["technical_approved"] and item["distribution_approved"]:
            visible.append(key)
    return visible


def validate_index(index) -> list[str]:
    """Validate the catalog contract and compute the user-visible entries."""
    validate_structure(index)
    return validate_semantics(index)
