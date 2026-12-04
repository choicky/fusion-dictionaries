# Fusion Dictionaries (`choicky/fusion-dictionaries`)

Shared Pinyin dictionary data product, reproducible LibIME/Librime build
tooling, release index schema (`fcitx5-moqi-dictionary-index-v3`), and
multi-dictionary measurement harnesses for Fusion.

## Consumers and governance

Both Fusion product lines consume releases from this repository and track the
active dictionary release through the **Shared engine pin set** table in
[`choicky/fusion-controller`](https://github.com/choicky/fusion-controller)
(`docs/ROADMAP.md`):

- **Android line:** [`choicky/fcitx5-android`](https://github.com/choicky/fcitx5-android)
- **Windows line:** [`choicky/fusion-windows`](https://github.com/choicky/fusion-windows)

Changes in this repository follow the engineering boundary rules in
`choicky/fusion-controller/AGENTS.md` (「修改边界」). Third-party licence and
permission records remain in `choicky/fusion-controller/docs/THIRD_PARTY_LICENSES.md`,
and the M1/M2 measurement report (including the user recommendation wording)
lives in `choicky/fusion-controller/docs/dictionary-v1.2.0-measurement.md`.

> **Transitional `dictionary-v1.1.1` release:** The owner's currently installed
> Android `v0.1.3-fusion.16` build downloads `dictionary-v1.1.1` from
> `https://github.com/choicky/fcitx5-fusion/releases/download/dictionary-v1.1.1/...`,
> which GitHub redirects to `choicky/fusion-controller`. `dictionary-v1.1.1` is
> kept in `choicky/fusion-controller` until an Android release that downloads
> from `choicky/fusion-dictionaries` is published and installed by the owner
> (see `choicky/fusion-controller/docs/ROADMAP.md`). Earlier `dictionary-v1.0.0`
> and `dictionary-v1.1.0` releases have been removed. Releases from
> `dictionary-v1.2.0` onward live in `choicky/fusion-dictionaries`.

## Repository layout

- [`tools/dict-builder/`](tools/dict-builder/README.md) — deterministic
  converter (`convert.py`), pinned toolchain builders (`build-libime.sh`,
  `build-librime.sh`), reproducible release builder (`build.py`), pinned
  manifest (`manifest.json`), unit tests (`test_converter.py`), LibIME runtime
  regression test (`libime-regression/`), and pinned licence snapshots
  (`licenses/`).
- [`tools/dict-builder/INDEX_SCHEMA.md`](tools/dict-builder/INDEX_SCHEMA.md) —
  normative specification of `fcitx5-moqi-dictionary-index-v3`. `index.json` is
  authoritative for artifact verification; `SHA256SUMS` is derived from it for
  manual command-line checking only.
- [`.github/workflows/build-dictionaries.yml`](.github/workflows/build-dictionaries.yml) —
  CI validation (builds pinned Fcitx5/LibIME and Librime, builds all
  dictionaries twice from fixed inputs and compares every output byte-for-byte,
  runs unit tests, runtime regression CTest, and checksum verification) and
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
