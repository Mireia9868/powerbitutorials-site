# GA4 实验数据回收 · 2026-12-03

属性：`548614588` ｜ 窗口：2026-10-23 → 2026-12-02 ｜ 口径：GA4 Data API

## 1. A/C 视觉实验（site_design_ac_202610）

> **无法按 A/C 变体分组**：GA4 属性未注册任何自定义维度。
> `design_variant` 通过 user property 发送，但 Data API 只能查已注册的自定义维度，
> 现在补注册只对**之后**的数据生效，历史 A/C 对比已不可回收。

可回收的整体实验事件：

| 事件 | 用户数 | 事件数 |
|---|---:|---:|
| experiment_exposure | 894 | 1354 |
| design_tutorial_click | 35 | 84 |
| design_category_click | 13 | 33 |
| design_library_click | 12 | 29 |
| design_search | 1 | 1 |

## 2. 实验窗口按周趋势

| 周 | 会话 | 用户 | 参与率 | 浏览 |
|---|---:|---:|---:|---:|
| 46 | 842 | 681 | 25.8% | 951 |
| 45 | 839 | 703 | 26.1% | 873 |
| 48 | 802 | 628 | 38.0% | 977 |
| 47 | 791 | 618 | 30.1% | 950 |
| 44 | 750 | 605 | 26.5% | 790 |
| 49 | 459 | 348 | 42.9% | 482 |
| 43 | 160 | 139 | 25.6% | 175 |

## 3. 转化链路（实验窗口内）

| 事件 | 用户数 | 事件数 |
|---|---:|---:|
| page_view | 3515 | 5198 |
| user_engagement | 1608 | 2471 |
| scroll_depth | 579 | 2209 |
| form_submit | 4 | 4 |
| purchase_intent | 3 | 8 |
| checkout_click | 1 | 2 |

> **purchase 事件为 0**：Gumroad webhook 的服务端回传没有抵达 GA4。
> 检查 Gumroad Settings → Advanced → Ping 是否指向 webhook URL，
> 以及 Cloudflare Workers `functions/api/gumroad-webhook.js` 的部署状态。

## 4. 11-23 SEO 批次窗口渠道构成

| 渠道 | 会话 | 参与率 |
|---|---:|---:|
| Organic Search | 752 | 58.6% |
| Direct | 355 | 6.8% |
| Referral | 10 | 30.0% |
| Unassigned | 9 | 0.0% |
| AI Assistant | 2 | 100.0% |

## 5. 组 A 目标页面表现（SEO 批次窗口）

| 页面 | 浏览 | 用户 | 参与率 |
|---|---:|---:|---:|
| /tutorials/power-bi-drill-through/ | 44 | 37 | 29.1% |
| /tutorials/power-bi-row-level-security/ | 33 | 26 | 40.0% |
| /tutorials/dax-basics/ | 22 | 10 | 64.0% |
| /tutorials/dax-studio-getting-started/ | 16 | 15 | 50.0% |
| /tutorials/dax-switch-function/ | 7 | 7 | 60.0% |

---

## 回收结论（2026-12-03）

### 1. A/C 实验：历史数据不可回收，且实验设计有结构性缺口

`design_variant` 通过 user property 发送，但 GA4 属性里**没有注册任何自定义维度**（Data API metadata 确认）。
GA4 的规则是：自定义维度注册后只对之后的数据生效，无法回溯。因此 10-23 至今的 A/C 对比**无法回收**。

可回收的只有实验事件总量：`experiment_exposure` 894 用户 / 1,354 次，`design_tutorial_click` 35 用户等。
按周趋势显示参与率从 W45 的 26.1% 升到 W48 的 38.0%、W49 的 42.9%——但 W49 只有 459 会话（不完整周，
数据到 12-02），且**期间叠加了 11-22 的 GA 埋点修复、11-23 SEO 批次、11-24 商业化改版**，
不能把参与率上升归因于任一单项。

**结论**：A/C 实验实际上从未产出过可比数据。继续跑没有意义，建议关停或重建：
- 若要重建：先在 GA4 注册 `design_variant` 自定义维度（用户级 + 事件级），确认数据开始进入后再重新分流；
- 若关停：把全站 A/C 脚本冻结为单一变体，消除后续归因噪声。

### 2. purchase 事件为 0 —— 商业化数据链路断了

线上 `checkout_click` 1 用户 / 2 次，`purchase_intent`（旧事件）3 用户 / 8 次，**`purchase` 完全为 0**。
webhook 端点 `https://powerbitutorials.com/api/gumroad-webhook` 返回 200（存在），
但服务端事件没到 GA4。可能原因（按概率排序）：
1. Cloudflare Pages 环境变量 `GA4_API_SECRET` / `GA4_MEASUREMENT_ID` 未配置或配错；
2. Gumroad Settings → Advanced → Ping URL 没填，或 token 不匹配；
3. 实验窗口内本来就没有真实成交（$9/$19 新商品 11-23 才上线）。

建议：确认前两项配置后，用 Gumroad 的 "Send test ping" 验证（代码里已支持，test ping 不会记收入）。

### 3. Direct 渠道参与率异常低（6.8%），Organic 58.6%

11-23~12-02 窗口：Organic Search 752 会话 / 58.6% 参与率，Direct 355 会话 / 6.8%。
Direct 参与率只有自然搜索的 1/8，且 355 会话里大部分来自 11-25~12-01 的下跌期。
这与前一轮「流量下降诊断」里「感兴趣会话只跌 4.7%、参与率反而上升」并不矛盾：
**Organic 流量质量稳定，掉的是 Direct 的低质量会话**（可能是爬虫、直接访问的机器人，
或 Gumroad/支付页回跳被记为 Direct）。建议下一步按 landing page + 事件数拆分 Direct，确认是否为噪声。

### 4. 组 A 目标页 GA4 数据与 Bing 展示严重不匹配

| 页面 | Bing 展示 | GA4 用户（11-23~12-02） | GA4 参与率 |
|---|---:|---:|---:|
| dax-studio-getting-started | 3,205 | 15 | 50.0% |
| dax-basics | 1,925（4 词合计） | 10 | 64.0% |
| row-level-security | 488 | 26 | 40.0% |
| power-bi-drill-through | 176 | 37 | 29.1% |
| dax-switch-function | 249 | 7 | 60.0% |

Bing 给了展示，但 GA4 会话没进来——与 CTR 0.16%~0.93% 的判断一致：
**问题在 SERP 点击环节，不在落地页**。12-03 的标题/描述改动方向正确，7 天后用 Bing 关键词报告复测 CTR 即可，
GA4 这两页的会话数会滞后反映。

### 待办
- [ ] GA4 注册 `design_variant` 自定义维度（用户级 + 事件级），或关停 A/C 实验
- [ ] 确认 Cloudflare Pages 三个环境变量：`GA4_MEASUREMENT_ID` / `GA4_API_SECRET` / `GUMROAD_WEBHOOK_TOKEN`
- [ ] Gumroad "Send test ping" 验证 webhook → GA4 purchase
- [ ] 拆分 Direct 渠道的 landing page，确认 6.8% 参与率是否机器人流量
- [ ] 12-10 回收 Bing 关键词报告，对比 12-03 批次 10 个词的 CTR
