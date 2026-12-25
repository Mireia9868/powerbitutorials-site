# Adjustment log

按日期记录每次站点调整、涉及文件与验证结果。用于跟进改动和回溯归因。
与 `docs/experiment-log.md` 分工：本文件记录「改了什么文件」，实验日志记录「改动对 GA4 归因的影响」。

格式：`日期 · 范围 · 文件 · 改动 · 验证`

---

## 2026-12-03 · Bing CTR 优化批次 1

背景：Bing 关键词报告（12/02 导出）显示 1,703 词 / 16,429 展示 / 819 点击 / CTR 4.99%；
15 个前 10 名但 CTR<1% 的词合计 7,777 展示仅 23 点击。`dax studio` 单词 3,205 展示（占全站 19.5%）CTR 0.16%。
本批次处理元数据与 sitemap 层面的 CTR 障碍，不改视觉结构。

### 决策记录：11-23 SEO 实验提前结束

用户于 2026-12-03 决定提前结束 11-23 的 Bing SEO 实验（原定 12-07 回收），
按 12/02 关键词快照做当前判定，并对实验组页面继续调整。
判定依据与结论见 `docs/experiment-log.md`。

### 改动明细

| 文件 | 改动 | 依据 |
|---|---|---|
| `src/pages/sitemap.xml.js` | 新增 `/templates/analysis-patterns/` 到静态页列表 | 同批上线的 dashboard-pack 已进 sitemap，analysis-patterns 遗漏，线上 sitemap 出现 0 次 |
| `src/pages/pricing.astro` | description 182 → 145 字符 | Bing SEO 摘要 + `npm run check:seo` 报 description 越界 |
| `src/pages/templates/dashboard-pack.astro` | description 172 → 157 字符 | 同上 |
| `src/pages/templates/index.astro` | description 171 → 144 字符 | 同上 |
| `src/pages/tools/conditional-format-generator.astro` | description 194 → 155 字符 | 同上 |
| `src/pages/tools/dax-functions.astro` | description 174 → 156 字符 | 同上 |
| `src/pages/tools/embed.astro` | description 164 → 153 字符 | 同上 |
| `src/content/tutorials/dax-studio-getting-started.md` | title 改为 "What Is DAX Studio? Free Download and Power BI Connection"（57 字符）；description 改为直接回答「是什么/免费/下载」（154 字符）；首段前 100 词重写为回答型；TODO 截图注释改为 TRACKED 待办标记 | 该词 3,205 展示 / 5 点击 / 排名 7.8；原标题面向进阶意图，与泛词搜索意图错配 |
| `src/content/tutorials/dax-basics.md` | title 改为 "DAX in Power BI: What It Is and 5 Formulas to Start"（51）；description 改为问答型（158） | 4 个高展示词（dax in power bi 749 / dax power bi 619 / what is dax 566 / power bi dax 541）合计 2,475 展示均指向此页 |
| `src/content/tutorials/power-bi-row-level-security.md` | title 改为 "Row Level Security in Power BI: Setup and RLS Rules"（51）；description 改为问答型（157） | `row level security power bi` 488 展示 / 1 点击 / CTR 0.20% |

### 未改动（有意为之）

组 A 其余 10 个词对应的页面（`convert-power-query-to-power-bi`、`what-is-power-bi`、
`conditional-formatting-power-bi`、`power-bi-service-vs-desktop`、`sumx-vs-sum-iterators`、
`dax-switch-function`、`data-modeling-star-schema` 等）标题已与对应关键词对齐，
且 11-23 批次刚调整过，本轮不动以避免重复扰动。下轮看 CTR 数据再决定。

### 验证

- `npm run check:seo`：PASS（title ≤60，description 120–160，无重复 H1）
- `npm run build`：118 页构建成功
- 构建产物 `dist/sitemap.xml`：`analysis-patterns` 出现 1 次，URL 正确

### 待跟进

- [ ] dax studio 连接对话框截图（正文目前只有文字描述，标记 TRACKED）
- [ ] 部署后 7 天回收 Bing 关键词报告，对比本批 10 个词的 CTR（目标 ≥2%）
- [ ] 跑 `scripts/indexnow.py` 推送本次改动的页面，加速 Bing 重新抓取

---

## 2026-12-03 · GA4 数据回收（待凭据）

回收脚本已就绪：`scripts/recover_experiments.py`（新建，尚未提交前批次）。
依赖已装入隔离环境 `~/.workbuddy/binaries/python/envs/default`（google-analytics-data + google-auth，验证 OK）。

回收内容：
1. A/C 视觉实验分组指标（customUser:design_variant × sessions/users/engagementRate/keyEvents）
2. 转化链路真相（checkout_click vs purchase vs form_submit 用户数与事件数）
3. 11-23 SEO 批次窗口渠道构成（sessionDefaultChannelGroup）
4. 组 A 5 个目标页面在 SEO 窗口的浏览/用户/参与率

**阻塞**：本地无服务账号 JSON、无 gcloud、市场无 GA4 connector、Downloads 无 GA4 导出。
用户已选择提供 GA4 服务账号 JSON。凭据就位后运行：

    GA4_SA_JSON=<路径> GA4_PROPERTY=548614588 \
      ~/.workbuddy/binaries/python/envs/default/bin/python scripts/recover_experiments.py

输出：`docs/experiment-recovery-YYYYMMDD.md`

---

## 2026-12-03 · 增量任务：教程页 → 模板转化路径

背景：GA4 回收确认 `purchase` 为 0，用户按收款记录确认窗口内真实零成交——
不是 webhook 配置问题。真实断点：教程页到产品页之间缺少直达购买入口。

### 改动明细

| 文件 | 改动 | 依据 |
|---|---|---|
| `src/pages/tutorials/[slug].astro` | 新增按文章主题匹配的付费包 CTA：时间智能（9 篇）、财务（5 篇）、仪表板（12 篇），共 30 篇教程页拿到直达 Gumroad 链接；CTA 带 `buy-btn` + `data-pack` 保留 GA4 `checkout_click` 归因 | 原 CTA 只指向 `/templates/` 聚合页且文案写 `$39 finance pack`（实际已 $19）；教程页零购买链接 |
| 同上 | 通用兜底 CTA 价格更新为 $9 / $19 / $19 | 价格过时 |
| `docs/experiment-recovery-20261203.md` | 修正 purchase 结论：真实零成交，非配置问题；移除 webhook 环境变量 P0 待办 | 用户确认收款记录 |

### 主题映射

- **时间智能包（$9）**：date-table、dax-time-intelligence、time-intelligence、rolling-averages、
  sameperiodlastyear、previousmonth-vs-dateadd、calculation-groups、incremental-refresh、
  dax-basics、dax-switch-function、calculate-function
- **财务包（$19）**：finance-dashboard、measure-vs-calculated-column、calculate-function、
  filter-context、conflicting-metrics
- **仪表板包（$19）**：drill-through、dashboard-design、sales-dashboard、tooltips、bookmarks、
  matrix-visual、kpi-conditional-formatting、conditional-formatting 系列

### 验证

- `npm run check:seo`：PASS
- `npm run build`：118 页成功
- 构建产物：30 篇教程页含 `mireia36.gumroad.com` 直达链接；`dax-basics` CTA 为
  "Skip the date table setup" + `class="pack-cta-btn buy-btn" data-pack="dax-basics"`
- IndexNow：推送 5 条关键 URL（analysis-patterns、templates、dax-studio、dax-basics、RLS），HTTP 200

### 待跟进

- [ ] 部署后按周看 GA4 `checkout_click` 是否从 1 用户上升；目标 ≥10
- [ ] 若 checkout_click 上升但 purchase 仍为 0，再回头查 webhook（此时才有数据支撑）
- [ ] 12-10 回收 Bing 关键词报告验证 12-03 标题改动 CTR

---

## 2026-12-07 · 推送积压提交 + CTA 映射收紧

### 部署

推送 3 个积压提交到 origin/main（`8356704..55b1496`）：
- `9c76b77` SEO CTR 修复 + 调整日志
- `116ee85` GA4 回收脚本与结论
- `55b1496` 教程页主题 CTA 初版

推送前实测线上仍是旧版（dax-basics 显示 "$39/See the packs"、sitemap 无 analysis-patterns）；
推送后触发 Cloudflare Pages 自动部署。

### CTA 映射收紧（本次新增）

初版 30 篇中有牵强匹配，按「读者读完最可能需要哪个包里的东西」重做：

| 调整 | 文章 | 理由 |
|---|---|---|
| 移除 | `dax-switch-function`、`power-bi-incremental-refresh` | SWITCH 不专属时间智能；增量刷新与日期表脚本弱相关 → 走通用兜底 |
| 去重 | `calculate-function` 原同时在 time/finance 两个集合（只有 time 生效） | 保留 time（CALCULATE 是时间智能前置） |
| 新增 time | `power-bi-mom-yoy-dax-template`、`role-playing-dimensions`、`dax-basics` | 直接对应包里的 YTD/YoY 与 fiscal-year date table |
| 新增 finance | `data-modeling-star-schema`、`snowflake-schema-power-bi`、`power-bi-percentage-of-total`、`sumx-vs-sum-iterators` | 财务包核心就是 star schema + 46 measures |
| 新增 dashboard | `field-parameters`、`slicers-best-practices`、`visual-types-guide`、`copy-conditional-formatting`、`conditional-formatting-based-on-measure` | 仪表板包是 10 个成品页 + 字段映射 |

最终：34 篇英文教程页有主题 CTA（时间智能 11 / 财务 8 / 仪表板 15）；弱相关页走通用兜底 CTA。

### 验证

- `npm run check:seo`：PASS
- `npm run build`：118 页
- 逐篇核对构建产物：34 篇映射正确；dax-switch / incremental-refresh 直达链接数为 0（正确走兜底）

---

## 2026-12-07 · 建立 Bing 关键词驱动的每周发布自动化

### 配置

- 新 automation：`PowerBI Tutorials — Bing关键词每周3篇（周二至周四 09:00）`
- rrule：`FREQ=WEEKLY;BYDAY=TU,WE,TH;BYHOUR=9;BYMINUTE=0`
- 首次运行：2026-12-08 09:00（本机 +8），每周二/三/四各 1 篇 = 3 篇/周
- 旧 automation（`每3天2篇`，validUntil 9/30 已过期）已 PAUSED，避免冲突

### 选题来源

- 新建 `scripts/bing-topic-queue.json`：12 个选题，来自 Bing Webmaster 关键词报告 12/02
- 筛选口径：GAP 词（站内有展示排名 2-10 但无专页）+ 高展示低 CTR 词的深度变体
- 每条含 research.source / keyword / impressions / position，可追溯
- 队列耗尽时：自动从 Downloads 最新 KeywordReport CSV 按同口径补 4 条；无新报告则停止并记日志，不硬凑

### 发布流程（自动化内）

1. 取队列第一个未发布 slug → WebSearch 核实技术现状 → 写 2000-2400 词英文教程
2. `npm run check:seo` + `npm run build` 全通过才提交
3. git push origin main（SSH remote）→ 等 120s → curl 验证 HTTP 200
4. `scripts/indexnow.py --url` 推送 Bing → adjustment-log 记一行

### 验证

- 队列 12 条，够 4 周（每周 3 篇）
- nextRunAt 时间戳换算 = 2026-12-08 09:00 本机时间，正确

---

## 2026-12-09 · 补发 12/08 自动化未完成的文章

背景：12/08 09:00 自动化触发，Bing API 拉取成功（代理问题 agent 自行修复，新增 8 条选题，队列 20→28），
但写作阶段被系统取消（`499 Request cancelled`，运行约 12 分钟后中断），无文章产出。

补发内容：
| 文件 | 内容 |
|---|---|
| `src/content/tutorials/power-bi-drill-through-to-another-page.md` | 2364 词，对应 Bing GAP 词 `power bi drill through to another page`（展示 168、排名 2.0） |
| `scripts/bing-topic-queue.json` | 移除已发布条目，队列 28→27 |

差异化处理：现有 `power-bi-drill-through` 是单报表 setup 指南；本篇专攻跨报表钻取
（workspace 边界、权限、app 受众、back 导航、worked example），不重复。

验证：check:seo PASS；build 119 页成功。

---

## 2026-12-09 · 写作迁至 GitHub Actions

背景：本机 automation 在 12/08 写作阶段被系统取消（499 Request cancelled），
改为云端 GitHub Actions 承载，避免本机任务超时/中断。

### 改动

| 文件 | 改动 |
|---|---|
| `scripts/generate_article.py` | 队列源改为 `bing-topic-queue.json`（可用 TOPIC_QUEUE 覆盖）；每批 1 篇（MAX_PER_DAY）；把 Bing 关键词、展示量、排名、差异化角度注入生成 prompt，要求首两句回答搜索意图 |
| `.github/workflows/publish.yml` | 启用 cron `0 1 * * 2,3,4`（= 北京 09:00 周二/三/四）；加 Bing API 拉词步骤（失败不阻断）；generate 传 TOPIC_QUEUE/MAX_PER_DAY；加 npm ci + check:seo + build 全验证；提交时纳入队列与快照 |

### 待用户操作

在 GitHub 仓库 Settings → Secrets and variables → Actions 添加 Secret：
`BING_WEBMASTER_API_KEY` = Bing Webmaster API Key（与本地 bing-webmaster-api-key.txt 同值）。

本机 automation `automation-1796657169549` 已 PAUSED，避免双写。

### 验证

- Python py_compile OK
- workflow YAML 解析 OK，cron = 0 1 * * 2,3,4，步骤链完整

---

## 2026-12-25 · 接入 Adsterra Popunder（限频保护体验）

核查：站内此前从未接入 Adsterra（线上/源码/git 历史均 0 次）；仅 AdSense 且广告位全空，广告收入为 0。
用户提供的代码中，Popunder 与 Social Bar 共用 bauval 段，按用户选择「只上 Popunder，加频率限制」。

### 改动明细

| 文件 | 改动 |
|---|---|
| `src/consts.ts` | 新增 `ADSTERRA_POPUNDER_URL`（abscloud 段）；bauval 段/Social Bar 不启用 |
| `src/layouts/BaseLayout.astro` | 限频注入：同意 cookie（`cookie-consent-v1`）+ 停留≥10s + `sessionStorage` 每会话 1 次 + `navigator.webdriver` 排除爬虫；`data-cfasync=false` + async |
| `src/pages/privacy.astro` | 新增 Adsterra 披露段与第三方服务列表 |
| `src/pages/terms.astro` | 广告披露补 Adsterra |

### 依据

GA4 11/27–12/24：跳出率 60.1%、每会话 1.02 页、70% 用户滚动、平均时长 491s。
Popunder eCPM 最高最快到 ~$10/月，但最伤体验，故加三重限频把打扰压到最低。
背景调研见工作区 `powerbi-adsterra-placement-strategy.html`。

### 验证

- `npm run check:seo`：PASS
- `npm run build`：126 页
- 产物确认：abscloud URL + DELAY_MS=10000 + pbt-popunder-shown 已注入；bauval 出现 0 次
- 隐私/条款页均含 Adsterra 披露

### 待跟进

- [ ] 上线后用真实浏览器验证脚本加载（curl 带 Referer 返回 403 是 Adsterra 域名校验，命令行无法模拟）
- [ ] Adsterra 后台确认 abscloud 这个 key 已绑定 powerbitutorials.com 且状态 active
- [ ] 14 天后回收 GA4 跳出率/参与率 + Adsterra 收入，对比基线（60.1% / 39.9%）
