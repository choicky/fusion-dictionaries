# Approved catalog copy

Verbatim §5 tables from [fusion-controller main at a25ee79e2069da5c898c3e3a896b2b50a97a535d](https://github.com/choicky/fusion-controller/blob/a25ee79e2069da5c898c3e3a896b2b50a97a535d/docs/dictionary-manager-plan.md#L130-L163).

| 分类与字段 | 已批准文案 | 公开依据 | 状态 |
|---|---|---|---|
| `general.recommendation_zh` | `通用词库（雾凇、白霜、万象、自定义拼音词库）建议只启用其中一个。同时启用多个通用词库会多占内存、拖慢加载，而候选几乎没有改善。` | `docs/dictionary-v1.2.0-measurement.md` M1(d) L176（通用词库部分） | owner 已确认（2026-12-06） |
| `general.recommendation_en` | `Enable only one general dictionary (Rime Ice, Rime Frost, Wanxiang or CustomPinyinDictionary). Enabling several general dictionaries adds memory use and load time while barely changing candidates.` | `docs/dictionary-v1.2.0-measurement.md` M1(d) L177（通用词库部分） | owner 已确认（2026-12-06） |
| `general.short_recommendation_zh` | `通用词库建议只启用一个。同时启用多个通用词库会多占内存、拖慢加载，候选几乎没有改善。` | `docs/dictionary-v1.2.0-measurement.md` M1(d) L176、L178 | owner 已确认（2026-12-06） |
| `proper_noun.recommendation_zh` | `专有名词词库（中文维基）收录人名、地名、作品名等专有名词，可与一个通用词库同时启用，作为补充。` | `docs/dictionary-v1.2.0-measurement.md` M1(d) L176（专有名词部分） | owner 已确认（2026-12-06） |
| `proper_noun.recommendation_en` | `zhwiki contains proper nouns such as people, places and works, and can be enabled alongside one general dictionary as a supplement.` | `docs/dictionary-v1.2.0-measurement.md` M1(d) L177（专有名词部分） | owner 已确认（2026-12-06） |
| `proper_noun.short_recommendation_zh` | `收录人名、地名、作品名等专有名词，可与一个通用词库同时启用作为补充。` | `docs/dictionary-v1.2.0-measurement.md` M1(d) L176 | owner 已确认（2026-12-06） |

#### 5.2 单条词库中文署名、改动说明与使用限制（`dictionaries[]`）

| 词库 `id` | 字段 | 已批准文案 | 公开依据 | 状态 |
|---|---|---|---|---|
| `rime-frost`（白霜） | `attribution_zh` | `Rime-Frost（白霜拼音）贡献者（gaboolic/rime-frost）；来源版本见声明全文（NOTICE）。` | `manifest.json` L40、`build.py` L99–L104、`THIRD_PARTY_LICENSES.md` L21/L101 | owner 已确认（2026-12-06） |
| `rime-frost` | `modification_statement_zh` | `已从 Rime 词库格式转换为 Fcitx5/LibIME 格式并按官方基础词库归一化；词语和完整拼音均与官方词条一致且官方值为负时，保留该负值，其余词条权重置为 0。` | `manifest.json` L22/L41 | owner 已确认（2026-12-06） |
| `rime-frost` | `limitations_zh` | `由固定版本的 Rime 源词库转换为 LibIME pinyindict 格式，不保留原 Rime 词频权重。` | `manifest.json` L22、L39 | owner 已确认（2026-12-06） |
| `rime-wanxiang`（万象） | `attribution_zh` | `Rime-Wanxiang（万象拼音）贡献者（amzxyz/rime-wanxiang）；仅包含固定的 jichu 基础词表。` | `manifest.json` L60、`THIRD_PARTY_LICENSES.md` L22/L102 | owner 已确认（2026-12-06） |
| `rime-wanxiang` | `modification_statement_zh` | `已从 Rime 词库格式转换为 Fcitx5/LibIME 格式并按官方基础词库归一化；词语和完整拼音均与官方词条一致且官方值为负时，保留该负值，其余词条权重置为 0。` | `manifest.json` L22/L61 | owner 已确认（2026-12-06） |
| `rime-wanxiang` | `limitations_zh` | `仅收录固定提交中的 jichu 基础词表。` | `manifest.json` L59 | owner 已确认（2026-12-06） |
| `custom-pinyin`（自定义拼音词库） | `attribution_zh` | `wuhgit/CustomPinyinDictionary；其上游 README 列出的第三方数据来源（含 FREEMDICT、Administrative-divisions-of-China、wgii、customs.gov.cn、国家统计局等）各自权利与署名继续适用。` | `manifest.json` L84、`THIRD_PARTY_LICENSES.md` L23/L103 | owner 已确认（2026-12-06） |
| `custom-pinyin` | `modification_statement_zh` | `已为适配 Fcitx5/LibIME 转换并按官方基础词库归一化；词语和完整拼音均与官方词条一致且官方值为负时，保留该负值，其余词条权重置为 0。` | `manifest.json` L22、L85 | owner 已确认（2026-12-06） |
| `custom-pinyin` | `limitations_zh` | `收录内容以上游固定版本为准；上游 README 所列第三方词源的署名与条款继续适用。` | `manifest.json` L74–L84、`THIRD_PARTY_LICENSES.md` L23/L103 | owner 已确认（2026-12-06） |
| `zhwiki`（中文维基） | `attribution_zh` | `felixonmars/fcitx5-pinyin-zhwiki；词条数据派生自维基媒体（Wikimedia）转储，保留维基媒体署名、GFDL-1.3-or-later 与 CC-BY-SA-4.0 声明、适用使用条款及来源与修改说明。` | `manifest.json` L108、`THIRD_PARTY_LICENSES.md` L24/L89–L97/L104 | owner 已确认（2026-12-06） |
| `zhwiki` | `modification_statement_zh` | `基于 fcitx5-pinyin-zhwiki / 维基媒体数据转换并按官方基础词库归一化以适配 Fcitx5/LibIME；词语和完整拼音均与官方词条一致且官方值为负时，保留该负值，其余词条权重置为 0。` | `manifest.json` L22/L109 | owner 已确认（2026-12-06） |
| `zhwiki` | `limitations_zh` | `派生自维基媒体数据，受适用使用条款、例外规定、署名及相同方式共享（ShareAlike）与来源披露义务约束；主要用于人名、地名、作品名等专有名词补充。` | `manifest.json` L107、`dictionary-v1.2.0-measurement.md` M1(d) L159–L165 | owner 已确认（2026-12-06） |
| `rime-ice`（雾凇） | `attribution_zh` | `Rime-Ice（雾凇拼音）贡献者（iDvel/rime-ice）；包含 8105、base、ext、tencent、others 词表，所引上游来源含维基词典、北语字频表、华宇野风系统词库、THUOCL、indiejoseph Gist、腾讯词向量及 rime-essay-simp（简化字八股文）。请保留雾凇及各上游数据来源署名，详见声明全文（NOTICE）。` | `manifest.json` L133/L135–L144、`THIRD_PARTY_LICENSES.md` L25/L105–L112 | owner 已确认（2026-12-06） |
| `rime-ice` | `modification_statement_zh` | `通过固定版本 Librime（388911c5）从 Rime-Ice 固定提交（3aea6d36）物化词表后，转换为 Fcitx5/LibIME 格式并按官方基础词库归一化；词语和完整拼音均与官方词条一致且官方值为负时，保留该负值，其余词条权重置为 0。` | `manifest.json` L22/L134 | owner 已确认（2026-12-06） |
| `rime-ice` | `limitations_zh` | `由固定版本 Librime（388911c5）物化后转换为 LibIME pinyindict 格式，不保留原 Rime 词频权重。所含词表及其来源见随发布提供的 NOTICE。` | `manifest.json` L22、L132–L144 | owner 已确认（2026-12-06） |
