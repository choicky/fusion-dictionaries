# Dictionary Release Index Schema (`fcitx5-moqi-dictionary-index-v4`)

This is the builder's current contract for `index.json`. The
[approved controller design](https://github.com/choicky/fusion-controller/blob/main/docs/dictionary-manager-plan.md#catalog-index-next-design)
governs the transition. The currently shipped consumers use the
[v3 contract at the `dictionary-v1.2.0` tag](https://github.com/choicky/fusion-dictionaries/blob/dictionary-v1.2.0/tools/dict-builder/INDEX_SCHEMA.md).

[`index.schema.json`](schema/index.schema.json) defines the v4 structure in
JSON Schema Draft 2020-12. [`conformance-fixtures.json`](schema/conformance-fixtures.json)
records expected structure, semantic, client version and hash results. Both
files ship alongside the index.

## Verification authority

`index.json` is the **authoritative manifest for artifact verification**. Every
shipped file for each dictionary entry has its SHA-256 hash recorded in
`index.json`:

- `<id>.dict` — verified by `sha256` and `size`
- `<id>.LICENSE` — verified by `license_sha256`
- `<id>.NOTICE` — verified by `notice_sha256`

`SHA256SUMS`, when published alongside a release, is derived directly from
`index.json` for manual command-line verification (`sha256sum -c SHA256SUMS`)
only. Clients verify downloaded files against the embedded or verified
`index.json` and do not need to fetch `SHA256SUMS`.

## Top-level object

| Field | Type | Required | Description |
|---|---|---:|---|
| `schema` | string | yes | Must be `"fcitx5-moqi-dictionary-index-v4"`. |
| `min_client_versions` | object | yes | Per-platform minimum compatible client versions (`"android"`, `"windows"`). |
| `categories` | object | yes | Contains approved recommendations for `general` and `proper_noun`. Both are required. |
| `build` | object | yes | Pinned build provenance: `converter`, `rule_version`, `fcitx5_commit`, `kenlm_commit`, `libime_commit`, `pinyindict_sha256`, `official` (URL, hashes, revision, normalization rule), and optional `librime_commit` / `rime_deployer_sha256` when any entry is materialized through Librime. |
| `dictionaries` | array | yes | Ordered list of dictionary entry objects. |

### `min_client_versions`

Use three dot-separated numeric components for Windows and three or four
for Android. Each component fits a non-negative signed 32-bit integer.
Android's fourth component is the fusion build number when needed. Each client
checks its own platform. Windows checks at load, Android at download.

### Category recommendations

Each category has required string fields `recommendation_zh`,
`recommendation_en`, and `short_recommendation_zh`. The builder emits the
approved wording from the manifest. Consumers display it as plain text.

## Dictionary entry object (`dictionaries[]`)

| Field | Type | Required | Description |
|---|---|---:|---|
| `id` | string | yes | Stable machine identifier (e.g. `rime-frost`, `rime-wanxiang`, `custom-pinyin`, `zhwiki`, `rime-ice`). Artifact filename is `<id>.dict`. |
| `display_name` | string | yes | Short English display name. |
| `canonical_name` | string | yes | Canonical upstream project/dictionary name. |
| `display_name_zh` | string | yes | Simplified Chinese display name shown in Chinese UI (`白霜`, `万象`, `自定义拼音词库`, `中文维基`, `雾凇`). |
| `category` | string | yes | Stable English classification key: `"general"` or `"proper_noun"`. Clients localize this key for display. |
| `artifact` | string | yes | Release asset filename (`<id>.dict`). |
| `version` | string | yes | Pinned source revision or release version identifier. |
| `source_repository` | string | yes | Canonical upstream repository URL (without `.git`). |
| `source_revision` | string | yes | Exact pinned upstream Git commit SHA. |
| `source_input_sha256` | string | yes | SHA-256 of the pinned input artifact or canonical consumed Rime source tree. |
| `sha256` | string | yes | Lowercase hex SHA-256 of `<id>.dict`. |
| `size` | integer | yes | Exact byte length of `<id>.dict`. |
| `entry_count` | integer | yes | Row count from pinned `libime_pinyindict -d` round-trip dump. |
| `license` | string | yes | Short licence expression / summary. |
| `license_url` | string | yes | Pinned upstream licence URL (or legal notice URL). |
| `license_file` | string | yes | Release asset filename (`<id>.LICENSE`). |
| `license_sha256` | string | yes | Lowercase hex SHA-256 of `<id>.LICENSE`. |
| `notice_file` | string | yes | Release asset filename (`<id>.NOTICE`). |
| `notice_sha256` | string | yes | Lowercase hex SHA-256 of `<id>.NOTICE`. |
| `limitations` | string | yes | Known scope, provenance, or format limitations for user disclosure. |
| `attribution` | string | yes | Required or customary upstream attribution text. |
| `modification_statement` | string | yes | Summary of conversion and official-base normalization performed. |
| `attribution_zh` | string | yes | Approved Chinese contributor and source attribution. |
| `modification_statement_zh` | string | yes | Approved Chinese conversion and modification summary, including the official-negative-value rule. |
| `limitations_zh` | string | yes | Approved Chinese scope or use limitations. |
| `technical_approved` | boolean | yes | Whether technical conversion and round-trip checks passed. |
| `distribution_approved` | boolean | yes | Whether the entry is approved for public catalog distribution. |
| `compatibility` | object | yes | `{ "format": "LibIME pinyindict", "official_dictionary": "dict-20260907", "converter_rule": "v1" }`. |

## Category semantics

- `"general"` — broad everyday Chinese vocabulary covering common words, phrases, and idioms. Enabling more than one `general` dictionary largely duplicates entries and increases load time and RSS; users normally enable at most one.
- `"proper_noun"` — specialized encyclopedic / proper-noun vocabulary (currently `zhwiki`) with low overlap against general dictionaries and high unique proper-noun coverage; intended as an optional companion to one `general` dictionary.

## Semantic checks and fixtures

- Reject duplicate dictionary IDs and file names that differ from the ID plus
  the relevant suffix. Require positive JSON integer tokens representable as
  signed 64-bit values for `size` and `entry_count`. HTTPS source and licence
  URLs must have a valid host and port. The two Librime provenance fields are
  supplied together when present.
- The schema excludes controls and line/paragraph separators from all six new
  copy fields. Its `x-trimmedLength` annotations specify the inclusive bounds
  after trimming Unicode `White_Space` from both ends and counting Unicode
  code points. The standard-library validator also rejects unpaired surrogates.
  Trimming affects validation only. The published strings remain verbatim.
- Extra keys are ignored throughout. A valid dictionary is visible only when
  both approval flags are true. A malformed entry fails validation even when
  approval flags would hide it.
- Every catalog fixture carries an `index` object and expected `structure`,
  `semantics`, and `visible_ids`. A null semantic outcome means structure
  failed first. Null visible IDs indicate rejection. Client version fixtures
  compare independently of catalog validation. Index pin fixtures hash the
  UTF-8 bytes of their shared `index_json` string without reserializing it.
