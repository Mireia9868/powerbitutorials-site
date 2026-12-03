# Experiment log

记录会影响 GA4 归因的站点变更。**改版期间的任何视觉/结构变更都要追加一行**，
否则 A/C 对比会被污染。

## site_design_ac_202610 — 首页 + 全站视觉 A/C

| 日期 (Asia/Taipei) | 变更 | 影响 | 提交 |
|---|---|---|---|
| 2026-10-21 | 实验上线：50/50 随机分配 A（原版）/ C（实验视觉），localStorage 记忆，key `pbi-design-ac-202610-v2` | 开始分流 | `41eac71` |
| 2026-11-19 | 内嵌工具打开事件埋点 | 新增事件 | `ed8fed2` |
| 2026-11-22 | ① **根因修复**：`define:vars` 把 GA 初始化脚本包进函数作用域，`gtag` 从未挂到 `window`，所有 `typeof window.gtag === 'function'` 守卫静默失败 → 自定义事件 30 天 0 条；补 `window.gtag = gtag` 修复（提交 `ff205f4`）。② 变体改为写 GA4 user property `design_variant`（每个 hit 携带，含首个 page_view）；③ 自定义事件不再受 cookie 同意 gate（与 page_view 的采集口径对齐）；④ 新增 `purchase_intent` 转化事件（覆盖所有 Creem 购买按钮，`data-pack` 标注产品） | 实验从今天起才算真正开始 | `ff205f4` / `b914d91` |
| 2026-11-22 | www → 裸域 301（`functions/_middleware.js`） | 归因域名统一 | `d7b8129` |
| 2026-11-22 | `/templates/` 与 `/tools/` 页面级视觉改版（网格 hero、卡片网格、FAQ、final CTA），新增页面级样式 `src/styles/hub-design.css`；**仅这两个页面**，未改 BaseLayout / 全局 token / 全站实验脚本。A/C 两变体使用同一套结构，仅配色随 `data-design-variant` 变化；保留英文文案、Creem `buy-btn` + `data-pack`、GA4 埋点 | 两页视觉/结构变更，会进入参与率与 `purchase_intent` 统计；A/C 两组同步变化，不能把这两页的指标变化归因于变体差异 | `901a4bd` |
| 2026-11-23 | Bing SEO 批次：7 篇文章改标题 + 首段（`dax-basics`、`power-bi-row-level-security`、`dax-switch-function`、`calculate-function`、`power-query-parameters-dynamic-sources`、`tableau-vs-power-bi` 加结论表、`power-bi-drill-through`）+ `/tools/` meta description；新增文章 `convert-power-query-to-power-bi`。**对照组**（不动）：`power-bi-incremental-refresh`（549 展示 / 位 5.0–5.7）、`power-bi-performance-analyzer`（176 / 5.4–5.9）、`power-bi-dataflows`（157 / 4.3）。验证看 Bing 后台 12 个目标词的 position + CTR，14 天后回收；不看 GA（Bing 点击噪声大） | 标题/首段变更会影响这些页在 GA 的参与率；与 11-22 `/tools/` 视觉改版叠加，`/tools/` 一项无法拆分贡献。A/C 两组同变，不能归因于变体 | `67e0b51` |

### 2026-12-03 GA4 回收实证：A/C 实验从未产出可比数据

GA4 Data API metadata 确认属性 548614588 **未注册任何自定义维度**。`design_variant`
通过 user property 发送，但 Data API 只能查已注册维度，且注册只对之后生效，无法回溯。
因此 site_design_ac_202610 自 10-21 上线至今**没有产生过任何 A/C 可比数据**——
11-22 日志写的「实验从今天起才算真正开始」也不成立。

唯一可回收的是整体实验事件：`experiment_exposure` 894 用户 / 1,354 次，
`design_tutorial_click` 35 用户，以及按周全站参与率（W45 26.1% → W48 38.0% → W49 42.9%）。
期间叠加 11-22 埋点修复、11-23 SEO 批次、11-24 商业化改版，参与率变化不能归因于变体。

**建议**：关停 A/C 实验（冻结为单一变体）消除归因噪声；若要重建，先注册
`design_variant` 用户级 + 事件级自定义维度，确认数据进入后再重新分流。
详见 `docs/experiment-recovery-20261203.md`。

### 2026-12-03 实验提前结束（用户决定）

原定 12-07 回收，用户于 12-03 决定提前结束，按 Bing 12/02 关键词快照做当前判定。
判定口径：11-23 批次的目标词在 12/02 快照中的排名与 CTR。

| 目标词 | 12/02 展示 | CTR | 排名 | 判定 |
|---|---|---|---|---|
| row level security power bi | 488 | 0.20% | 5.0 | 排名进前 5，CTR 未改善 → 12-03 改标题/描述 |
| dax switch | 249 | 1.20% | 4.6 | 排名前 5，CTR 低 → 本轮未改（避免重复扰动） |
| power bi drill through to another page | 168 | 7.14% | 3.9 | 排名进前 4、CTR 健康 → 有效 |
| power bi incremental refresh（对照组） | 246 | 4.47% | 4.7 | 对照组 CTR 高于实验组多数词 → 标题改动未显示优势 |

**结论**：11-23 批次的标题改动使目标词普遍进入前 5，但 CTR 提升不明显；
对照组（未改标题）CTR 反而高于部分实验组。因此 12-03 批次继续做元数据优化，
并改用「标题前 40 字符含目标词 + 问答型描述」的写法，7 天后按同样口径复测。
详细改动见 `docs/adjustment-log.md`。

### 基线（2026-10-23 → 2026-11-22，GA4 属性 548614588）

| 指标 | 数值 |
|---|---|
| 会话 / 用户 | 3,346 / 2,631 |
| 参与会话率 | 27.3% |
| 页面浏览 | 3,723 |
| 关键事件 | 0（此前未配置） |

### 判定规则

- 主指标：**参与会话率（engagement rate）**；副指标：`purchase_intent` 每千次会话。
- 每组至少 1,250 会话（检测 +5pp）或 3,460 会话（检测 +3pp）。
- 按 111 会话/天、50/50 分流：+5pp 需约 23 天，+3pp 需约 62 天。
- 期间**冻结**其他视觉/结构改动。

## 2026-11-22 验证（GA4 realtime）

修复后实测通过：

```
page_view 6 · session_start 3 · experiment_exposure 2
first_visit 2 · outbound_click 1 · purchase_intent 1
```

即曝光事件与购买意图事件都已真实抵达 GA4。

## 待办

- [ ] GA4 后台注册自定义维度：`design_variant`（用户级 + 事件级各一个；注册只对之后的数据生效）
- [x] `purchase_intent` 已于 11-25 拆为 `checkout_click`（不标 key event，不带 value）
      + Gumroad webhook 服务端 `purchase` 事件（提交 `8356704`）。待验证：线上真实购买能否在 GA4 看到 purchase 及正确 value
- [ ] 评估 GA4 的 consent 架构：目前 page_view 与事件都无 gate，需决定是否切 Consent Mode v2
- [ ] 过滤 `(not set)` 落地页的可疑流量（爬虫）
