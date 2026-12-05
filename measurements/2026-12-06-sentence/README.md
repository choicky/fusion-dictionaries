# Whole-sentence Pinyin measurement

This measures the pinned LibIME decoder on the Wanxiang whole-sentence benchmark.
Configuration A uses the system `sc.dict` and `zh_CN.lm` with empty user history.
Configuration B adds the enabled `rime-wanxiang.dict` from
[`dictionary-v2.0.0`](https://github.com/choicky/fusion-dictionaries/releases/tag/dictionary-v2.0.0).
The A baseline reflects the [cross-line catalog policy](https://github.com/choicky/fusion-controller/blob/d6c3a93819e550b6ea5418e84c7cdba8b1d443ca/docs/dictionary-manager-plan.md#catalog-install-policy)
that new catalog installs start disabled.

## Replay

Use the existing Linux dictionary toolchain and Python standard library. From the
repository root, choose a task directory outside the checkout and build the pin:

```sh
task_root=$(mktemp -d)
tools/dict-builder/build-libime.sh --source-root "$task_root" --prefix "$task_root/libime-prefix"
python3 -I -B measurements/2026-12-06-sentence/run.py \
  --work-root "$task_root" --libime-prefix "$task_root/libime-prefix"
```

The runner downloads and verifies the benchmark checkout and release assets,
then uses a fresh run directory for the CMake build, cache and results.
It streams each corpus line through the pinned Wanxiang preprocessing helpers,
generates pinyin once, and stores input and gold on disk. The two configurations
run sequentially, one decoder process per configuration. Each reads the same
cache, clears the context before each row, feeds the complete input in one
call, and takes the first ranked candidate that covers the whole input. A
rejected or partially accepted input, or the absence of a full candidate,
produces an empty result and counts as a decode failure. The six short
example inputs run in the same processes and stay out of the corpus scores.
The decoder uses LibIME's constructor defaults and never learns from selections.
[Pinned LibIME context](https://github.com/fcitx/libime/blob/171edcf137001e8eb8274f53ec010058cda70b09/src/libime/pinyin/pinyincontext.cpp#L687-L739)
· [Pinned decoder defaults](https://github.com/fcitx/libime/blob/171edcf137001e8eb8274f53ec010058cda70b09/src/libime/pinyin/pinyinime.cpp#L46-L59).

`summary.json` records the two scores, cache and prediction hashes, example outputs,
20 failure cases and Linux per-process peak RSS and wall time for pinyin conversion,
A and B. Decoder wall time includes asset load. The preparation worker exits before
either decoder starts. Failure examples are drawn from seeded reservoirs for four
groups: both fail with the same output, both fail with different outputs, A alone
fails, and B alone fails. The selection shows different types of failures without
weighting them by their frequency. Corpus and predictions stay in the scratch root.

## Asset provenance

The [controller pin set](https://github.com/choicky/fusion-controller/blob/d6c3a93819e550b6ea5418e84c7cdba8b1d443ca/docs/ROADMAP.md#shared-engine-pin-set)
identifies LibIME `171edcf137001e8eb8274f53ec010058cda70b09`. The existing
builder verifies its Fcitx and KenLM inputs as well. The harness extracts and
verifies the two binaries from the published Android
[`v0.1.3-fusion.17` APK](https://github.com/choicky/fcitx5-android/releases/tag/v0.1.3-fusion.17)
under `assets/usr/share/libime/`. Android builds the pinned
[LibIME submodule](https://github.com/choicky/fcitx5-android/tree/475ab88e4bf645132eb77ad2b806801dc45a6368/lib/libime/src/main/cpp)
and [includes its installed assets](https://github.com/choicky/fcitx5-android/blob/475ab88e4bf645132eb77ad2b806801dc45a6368/app/build.gradle.kts#L87-L98).
Rebuilding from the verified archives with the pinned tools produced byte-identical
files to the APK. Windows 0.2.0 uses the same archive hashes and tool commands, and
stages both outputs as required payloads. Windows provenance was checked against
its release source recipe. [LibIME data targets](https://github.com/fcitx/libime/blob/171edcf137001e8eb8274f53ec010058cda70b09/data/CMakeLists.txt#L1-L50)
· [Windows asset generation](https://github.com/choicky/fusion-windows/blob/446c62d386e72c968f8ff565f49d8d59665508c5/tools/fcitx/build-native.ps1#L200-L213)
· [Windows package staging](https://github.com/choicky/fusion-windows/blob/446c62d386e72c968f8ff565f49d8d59665508c5/tools/package/build-package.ps1#L120-L127).

| Input | SHA-256 |
| --- | --- |
| `lm_sc.arpa-20260629.tar.zst` | `06808333b9173e5374cf2cb5afc12d08f5625bf9abb536489cac376fc05f2e7f` |
| `dict-20260907.tar.zst` | `fb75a179065e690dfc4559ce1807cbaf4fbe4f0111a5005615be9f435e6b9d76` |
| `zh_CN.lm` | `3588b3942c8fd62e1a6bd3bae8c7cadc0faf928c175b245224ed475862218387` |
| `sc.dict` | `38b9ca9a350b68fb3c4dd1028ccb9a4f4fb9a14d01a6a71839aa074bdd34ef10` |
| `dictionary-v2.0.0/rime-wanxiang.dict` | `492a452604f1d63ec1edf5682846291db72f3caadc3b6cc8e51af52fab3772da` |

## Benchmark inputs and scoring

The corpus and benchmark tool come from
[`amzxyz/rime-wanxiang-data@a97dfc3efb34466db92fc86f02d6498a6bfc241c`](https://github.com/amzxyz/rime-wanxiang-data/tree/a97dfc3efb34466db92fc86f02d6498a6bfc241c).
The reference entry point is
[`tools/benchmark/rime-schema-compare/scripts/benchmark_sentences.py`](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/tools/benchmark/rime-schema-compare/scripts/benchmark_sentences.py),
SHA-256 `76c55f5d1a62bee7fb35f8b91fe24a30d345f6e1d14a287efe8961ad5a914c98`.
The runner checks the file set and SHA-256 of each corpus and imported helper,
using the pins in [`run.py`](run.py). All nine inputs are in the upstream
[`data/corpus` directory](https://github.com/amzxyz/rime-wanxiang-data/tree/a97dfc3efb34466db92fc86f02d6498a6bfc241c/tools/benchmark/rime-schema-compare/data/corpus).
Corpus attribution is to the Wanxiang Data maintainers and upstream sources.
CC BY 4.0 applies within the [licence scope](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/LICENSE-SCOPE.md).
See the [licence text](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/LICENSE),
the [root notice](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/NOTICE.md),
and the [benchmark notice](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/tools/benchmark/rime-schema-compare/NOTICE)
for third-party terms, including MIT for the vendored pypinyin.

The upstream input builder uses `lazy_pinyin(hanzi, style=Style.NORMAL, errors="ignore")`
and joins the result as lowercase continuous pinyin. This run imports the owner-approved,
vendored `pypinyin` 0.53.0 from the pinned checkout's root `pypinyin/` directory,
without installing a package. [Pinned input builder](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/tools/benchmark/rime-schema-compare/src/rime_schema_compare/text_pipeline.py#L156-L170).

The upstream exact-match test is `pred.strip() == gold.strip()`, applied after
the default synonym normalization of both strings. Its summary defines
“sentence = exact/total; character = 1 − (edits/gold_len) (micro, Levenshtein).”
The harness also uses the upstream mean of per-sentence character accuracies.
Character accuracies are clamped to 0–100%, and a decode failure incurs the
normalized gold length in edits. The shipped rule defaults canonicalize
其它→其他, 他/她/它→他 and 的/地/得→的. No custom synonym configuration is present at the pin.
[Exact-match function](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/tools/benchmark/rime-schema-compare/src/rime_schema_compare/metrics.py#L24-L25)
· [Scoring and aggregation](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/tools/benchmark/rime-schema-compare/scripts/benchmark_sentences.py#L148-L215).

This is a measurement of LibIME's top full sentence. Product candidate ordering
also applies addon rules such as mixed-input placement, and deployed profiles may
have learning, user dictionaries or different options. Pypinyin's reading errors
on polyphonic characters affect the inputs in this measurement the same way they
affect the Wanxiang figures. The Wanxiang README reports Rime exact match of
62.34% without and 76.86% with its octagram model in its own environment.
Those are published reference figures. This harness regenerates the inputs
from the pinned corpus and vendored pypinyin rather than from an original Rime
run export, and runs LibIME only.
[Published Rime figures](https://github.com/amzxyz/rime-wanxiang-data/blob/a97dfc3efb34466db92fc86f02d6498a6bfc241c/README.md#L88-L96).

<details>
<summary>Vendored pypinyin file SHA-256 manifest</summary>

The run emits these paths and digests as `pypinyin.SHA256SUMS`. The sorted
78-file manifest has SHA-256
`148dba76ac4c40721a8a279a04f93b63ffb332edd1674ab60f61f7e420408d1f`.

```text
4d6c22cde385e5c873b8896e7a0f7dbdc509e498a4173cd0630cc5ed33ddcd11  pypinyin/__init__.py
06a56de3de53f7a4072bc91476d7a51bb104365caae1088166e12ef52660e22f  pypinyin/__init__.pyi
1c0708354996d4606d94c6e2073986d22ac803518b888fc76ddf2d4c4337b402  pypinyin/__main__.py
4339bfcc5b805f0714bb40c0a6c63ca1b1ae637e841fb3889b2ed19ddff482a2  pypinyin/__pyinstaller/__init__.py
a33a6d28782c0f082725acb0ff07ab99f1457b7f9bc196e69789bee54bf48ed0  pypinyin/__pyinstaller/__init__.pyi
94717e478968c3eafd153851004874f6eea056d9428f5b248b4a15c91d68712b  pypinyin/__pyinstaller/hook-pypinyin.py
a3365385089e50f7fc2116fbd9151e0414eead666be50f5364d44602f50daa06  pypinyin/compat.py
902c4e0d8db56cc0a556cdb54d7156c4171f5ec63dc5b2a8052c7a6e9b7abb9c  pypinyin/compat.pyi
f0038f98f5a677b87d65da3be24314eb8c100d3af68e610c43579da9a713f965  pypinyin/constants.py
e2b602d15e92dede7deab59c02665ed41077113a4ffd105f052a8038e989e668  pypinyin/constants.pyi
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  pypinyin/contrib/__init__.py
e0ffda1e6b5421ce4056d6c420122b88234a2c5e0263b4da5af469f9b8aecb23  pypinyin/contrib/_tone_rule.py
87811c1174522d1bf55f4bc07dc772c7c648cdf0e1cecb9b1f2da5e8bdb73f99  pypinyin/contrib/_tone_rule.pyi
38ab4c8035a145daf306cd440661f7d06c9c4e7da4e7b8ff1159540342085da2  pypinyin/contrib/mmseg.py
950bd91176567aad3744c006ebf85e8b7bd77432944944feaccc4ee5ea77c801  pypinyin/contrib/mmseg.pyi
1244b5e3b9c06588429c543e0589934a69ec15b42aec6b67f6edbb33d6c3f411  pypinyin/contrib/neutral_tone.py
c6ba84075db7e4e1c265a5ca575aaeda41f434ca75d26fec05d8418eae077aa4  pypinyin/contrib/neutral_tone.pyi
3688a246d8698c3953c97778cbeaefea66399c7850a06003a96594c95e91ccec  pypinyin/contrib/tone_convert.py
d1571a418396476cb26fff8a8f69711abf63b5233ddfce392c2fbcf3aec031e4  pypinyin/contrib/tone_convert.pyi
33bd5350484ff00b9c3f4e6d73942b53de8e99ab307ab9ebe678e839d6c717c2  pypinyin/contrib/tone_sandhi.py
d2f5295c8d56cfe6abc0974f9f102fc307205ef41024e2859eb483dc7413f66a  pypinyin/contrib/tone_sandhi.pyi
db18fe994d67f19ccb2a627aa53adcf8d36881a4a777e2b561a199157009f083  pypinyin/contrib/uv.py
e93e29c1806572f54d5c9bef1b95c4e96ebded24e4e5b828449f1ba80a43424b  pypinyin/contrib/uv.pyi
ca3f0bbb1ab736ba0a3aa49d4d21353aa3ee2149ccb1fe7403249c0c40d13576  pypinyin/converter.py
40cd983513a797b2d06b4b1f605e6d9e2498f86f2aacda2b78feef26c45988a6  pypinyin/converter.pyi
ef344bb21aa1526154812923931c8c068ff262fcc832372ff72c16e439bcceb4  pypinyin/core.py
1bcef54c36ff2f4ffaf8dbc336769d7e5e7bcd8a6c4e1a3120e396f33a7e5e38  pypinyin/core.pyi
4072121012dabf2d35442d8ee4e75044624545aedb6e4adc4bada592b97f1b9a  pypinyin/phonetic_symbol.py
a9a31a1c97d3da011415c98eb3f1b3d52056731f63ddd6d1f9f6373d6054428f  pypinyin/phonetic_symbol.pyi
a915ac0434e1eba5cb776103e5a67bdf13295145723dd37b02c4a088980bc292  pypinyin/phrases_dict.json
3f6f39bbca68d8d1676ea463cd4620b934b03160cc5042fb9d9007b8f3a80b9e  pypinyin/phrases_dict.py
9a9e68169fb350ccc1a616df9a943e8a70e565daf07b1e813ffc66dbcd865f10  pypinyin/phrases_dict.pyi
61586e7b20199bd6c044ec28807f31ea0d12d02eba8e0608dc50589ac540ff53  pypinyin/pinyin_dict.json
245c1f70509432b289cde1f938157cd5ff1372d1d083b577d5fab72b4dfcda08  pypinyin/pinyin_dict.py
905ab44cb10c290b940314fd53a64bdfa55a74ca5a2746d36c8b071423ec4d84  pypinyin/pinyin_dict.pyi
35d06fbea3175287a89a3bb4a6679b0fd0eb84ac10cf8640d9099fb3dbf02624  pypinyin/polyphonic_phrases.json
c63c860627295c79b2b2df1813e675e04263fe3593f0fe8fc3f599b90e4d8d81  pypinyin/polyphonic_phrases.py
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  pypinyin/py.typed
9c1e65c34300391daf7f9d67d62b6b8b5cfc92fcd53baf8f3c0806268e1f4452  pypinyin/runner.py
7a8102359fe134a9a855b431002b081581dafbd18601e83c2324aee35429ba31  pypinyin/runner.pyi
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  pypinyin/seg/__init__.py
b7adab93e66a533416926181f3258845ae2681739ed6b026beef95b586284822  pypinyin/seg/mmseg.py
6b6af04aa88699a2b7d51b4dd802fef9e4ba0023c505e8886138cfaf5f8070a6  pypinyin/seg/mmseg.pyi
875419d7ca6d8654cd185a3ef6ade1723ed667be3d98c30776fbed5789acedca  pypinyin/seg/simpleseg.py
b010392b5091587199697e4c7aecabf1f0555886b0d31e1e0aa154251048a1e2  pypinyin/seg/simpleseg.pyi
ab115f304d0c54a086fa4dc42460cec6c9dbe1ae2ec81f6db2fd15988f424213  pypinyin/standard.py
2cf2e8b9c4e3c631be8a93a21e5bfc7f2331fc088bba5e5fe3eca5e919e58a97  pypinyin/standard.pyi
8e6a303cf81e58edcbbde0a0cc7cc9290f61aac914d4cc441879322cacb3cf43  pypinyin/style/__init__.py
b330d646e91a2529341477d08835fcf0296cb118012065d2a3fea127e58bdde3  pypinyin/style/__init__.pyi
0e925a829e8884f61ea06a5d53c9a12984ed84ecb2a12d26fccb749eb11b9d03  pypinyin/style/_constants.py
9472e930e49f7f11d99332a1cd1c7868560873637e780ce0ba2fc2c98199ec54  pypinyin/style/_constants.pyi
c31261e3ab6ed74159ef5b9edaae8d5493b51b83671b79287710b4a217000c88  pypinyin/style/_tone_convert.py
9fcdd8fa11bfc8d89f45126af4c1b256292fa47a34bef72434d0faa0c88caccb  pypinyin/style/_tone_convert.pyi
41ee1148cfbbc76c7de057e33f4856c13f1be3e651c98c3099b2e782f59f7faa  pypinyin/style/_tone_rule.py
87811c1174522d1bf55f4bc07dc772c7c648cdf0e1cecb9b1f2da5e8bdb73f99  pypinyin/style/_tone_rule.pyi
581c7dc5dd4cadaf9dba136a1c29f1310fd1396df13a6aed89039370bf177600  pypinyin/style/_utils.py
31a403bfdfce468468f69f91e4de864c056f60cf41cdd61c3125ccddc38871f5  pypinyin/style/_utils.pyi
92f96377cacf8a2d8503803eedeee7ef3db4fe73817998434fd53a1bdb97bcaa  pypinyin/style/bopomofo.py
4c1db946064dbeb449b1762ce474ac857c4665bd0506a80ee7621cb67356d8b4  pypinyin/style/bopomofo.pyi
fcb979838e6ce99bbcadb3dc7a5d1a5a55ddb39419efe6c8a3668f79d8ca495b  pypinyin/style/cyrillic.py
274a62c6ccf516987ece866ecef63dffef21df001a29561402a653bb29eea873  pypinyin/style/cyrillic.pyi
b7823d46e6a00eb9c361c84f8d92ac405b32b60a63caa03ea00551f10da29679  pypinyin/style/finals.py
4c9bc2f394c1ead14c1e2258c24284be646e729bdc47238b9843886813c476cf  pypinyin/style/finals.pyi
37db64b421c0953c9768bdc1deefa5d9908301a83cb7081eef0372c7c831a27f  pypinyin/style/gwoyeu.py
8458b786b538abb43b7940322b8cef0eb2ea3f85e2e9086272f0ab0f988a0099  pypinyin/style/gwoyeu.pyi
cdecc3cd259af6407151b232c9e4c6317fc3902e1d457c365d1e036ec6adc2b9  pypinyin/style/initials.py
cb651ddce746db9310d459995e3d48436f1d6a7118168e5ba290adbe8649ea4c  pypinyin/style/initials.pyi
f413219c53e07c37b6da816b36a24c0a2ac811045571a110fd3e2d43bea1114f  pypinyin/style/others.py
6d859c922defbfc2d818e6958ea38390dff4b37a7fee42312681226dfa9c7ac2  pypinyin/style/others.pyi
ef352422c8497465ff7c84c1099f444c7aeada7178def00e3191819f4c13a154  pypinyin/style/tone.py
f2bd7d5bce89bb754bd26a2937f257acacb017596f087e48a091ef9757a2a6ef  pypinyin/style/tone.pyi
a033cd299e39d94b0bb794261257837a4253488c56d291bc70f3f8db382bc182  pypinyin/style/wadegiles.py
1fd9462ac7d34e2a310f3552a2fa86f2a5f4260c6c6d631a3c624f12eab9f7e6  pypinyin/style/wadegiles.pyi
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  pypinyin/tools/__init__.py
18379b99c67a62f39b79342aa44e1d6330efe89706b237007d1e525f4821d330  pypinyin/tools/toneconvert.py
c388473a0d9f3b9e1d76c2f52ac355f99d459f10d213edcb886f9205f7531535  pypinyin/tools/toneconvert.pyi
b40f891f2c0a24194b55dac75c324181facfd241771255e401c4e4dc12a676f5  pypinyin/utils.py
9bfc99a2375aaaf810c8632efec3152974b15e4781559b8fffc768d0c6d93b14  pypinyin/utils.pyi
```
</details>
