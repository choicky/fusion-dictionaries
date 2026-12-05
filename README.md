# Fusion Dictionaries (`choicky/fusion-dictionaries`)

Shared Pinyin dictionary data product, reproducible LibIME/Librime build
tooling, release index schema (`fcitx5-moqi-dictionary-index-v4`), and
multi-dictionary measurement harnesses for Fusion.

## Consumers and governance

Both Fusion product lines consume releases from this repository and track the
active dictionary release through the **Shared engine pin set** table in
[`choicky/fusion-controller`](https://github.com/choicky/fusion-controller)
(`docs/ROADMAP.md`):

- **Android line:** [`choicky/fcitx5-android`](https://github.com/choicky/fcitx5-android)
- **Windows line:** [`choicky/fusion-windows`](https://github.com/choicky/fusion-windows)

Changes follow the [controller's engineering boundaries](https://github.com/choicky/fusion-controller/blob/main/AGENTS.md#修改边界).
The [controller's approved catalog design](https://github.com/choicky/fusion-controller/blob/main/docs/dictionary-manager-plan.md#catalog-index-next-design)
governs the v4 fields, approved copy and adoption sequence. The controller also
keeps the third-party licence and permission records in
`docs/THIRD_PARTY_LICENSES.md` and the v1.2.0 measurement and recommendation record in
`docs/dictionary-v1.2.0-measurement.md`.

The `dictionary-v1.0.0`, `dictionary-v1.1.0`, and `dictionary-v1.1.1` releases
were deleted from `choicky/fusion-controller` on 2026-12-05. Releases from
`dictionary-v1.2.0` onward live here. Both released product lines continue to
use v1.2.0 and follow the next shared catalog independently after publication
and registration. See the [controller release record](https://github.com/choicky/fusion-controller/blob/main/docs/ROADMAP.md#shared-engine-pin-set).

## Repository layout

- [`tools/dict-builder/`](tools/dict-builder/README.md) — deterministic
  converter (`convert.py`), pinned toolchain builders (`build-libime.sh`,
  `build-librime.sh`), reproducible release builder (`build.py`), pinned
  manifest (`manifest.json`), unit tests (`test_converter.py`), LibIME runtime
  regression test (`libime-regression/`), and pinned licence snapshots
  (`licenses/`).
- [`tools/dict-builder/INDEX_SCHEMA.md`](tools/dict-builder/INDEX_SCHEMA.md) —
  specification of `fcitx5-moqi-dictionary-index-v4`. `index.json` is
  authoritative for artifact verification; `SHA256SUMS` is derived from it for
  manual command-line checking only.
- [`.github/workflows/build-dictionaries.yml`](.github/workflows/build-dictionaries.yml) —
  CI validation (builds the pinned toolchains and dictionaries twice, compares
  release outputs, checks the v1.2.0 payload hashes, and runs conformance, unit,
  and LibIME regression checks) and
  tag-driven release publishing (`dictionary-v*`). **Release provenance:**
  published release artifacts are produced only by this repository's CI on the
  pinned `ubuntu-24.04` runner image; outer zstd compression bytes may differ
  when compiled on other hosts (different `libzstd` versions), while the
  uncompressed LibIME DATrie payloads are byte-identical.
- `measurements/2026-12-05/` — fixed 380-input full-pinyin corpus, C++/Python
  measurement harnesses (`m1_bench.cpp`, `measure_overlap.py`, `run_m1bc.py`),
  and raw JSON outputs supporting `choicky/fusion-controller/docs/dictionary-v1.2.0-measurement.md`.
- [`docs/phase5b-dictionary-build.md`](docs/phase5b-dictionary-build.md) —
  historical Phase 5B build evidence preserved from the initial two-dictionary
  pipeline.
