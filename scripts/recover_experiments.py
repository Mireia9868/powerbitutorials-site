#!/usr/bin/env python3
"""
回收 GA4 实验数据 —— 按 docs/experiment-log.md 的口径。

用法（服务账号 JSON 放到仓库根目录后）：
    python scripts/recover_experiments.py

环境变量（可选）：
    GA4_SA_JSON   服务账号 JSON 路径（默认仓库根目录 gsc-ga4-service-account.json）
    GA4_PROPERTY  GA4 属性 ID（默认从 ga4-property-id.txt 读取，或 548614588）

输出：
    docs/experiment-recovery-YYYYMMDD.md
"""
import os, datetime, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
TODAY = datetime.date.today()

SA = Path(os.environ.get("GA4_SA_JSON", ROOT / "gsc-ga4-service-account.json"))
PID_FILE = ROOT / "ga4-property-id.txt"
PID = os.environ.get("GA4_PROPERTY") or (PID_FILE.read_text().strip() if PID_FILE.exists() else "548614588")

EXP_START = "2026-10-23"
EXP_END = (TODAY - datetime.timedelta(days=1)).isoformat()
SEO_START, SEO_END = "2026-11-23", "2026-12-02"
PAGES = ["/tutorials/dax-studio-getting-started/", "/tutorials/dax-basics/",
         "/tutorials/power-bi-row-level-security/", "/tutorials/power-bi-drill-through/",
         "/tutorials/dax-switch-function/"]


def client():
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    if not SA.exists():
        sys.exit(f"[缺少凭据] {SA} 不存在。请放置服务账号 JSON 或设置 GA4_SA_JSON。")
    return BetaAnalyticsDataClient.from_service_account_json(str(SA))


def query(c, start, end, dims, mets, dim_filter=None):
    from google.analytics.data_v1beta import RunReportRequest, DateRange, Dimension, Metric
    kwargs = dict(
        property=f"properties/{PID}",
        date_ranges=[DateRange(start_date=start, end_date=end)],
        dimensions=[Dimension(name=d) for d in dims],
        metrics=[Metric(name=m) for m in mets],
    )
    if dim_filter:
        kwargs["dimension_filter"] = dim_filter
    r = c.run_report(RunReportRequest(**kwargs))
    rows = [[v.value for v in row.dimension_values] + [v.value for v in row.metric_values]
            for row in r.rows]
    return rows


def in_list(field, values):
    from google.analytics.data_v1beta.types import Filter, FilterExpression
    return FilterExpression(filter=Filter(
        field_name=field, in_list_filter=Filter.InListFilter(values=values)))


def main():
    c = client()
    L = [f"# GA4 实验数据回收 · {TODAY.isoformat()}", "",
         f"属性：`{PID}` ｜ 窗口：{EXP_START} → {EXP_END} ｜ 口径：GA4 Data API", ""]

    # 1. A/C 实验：自定义维度未注册，只能回收事件层
    L += ["## 1. A/C 视觉实验（site_design_ac_202610）", ""]
    try:
        meta = c.get_metadata(name=f"properties/{PID}/metadata")
        custom = [d.api_name for d in meta.dimensions
                  if d.api_name.startswith("customUser:") or d.api_name.startswith("customEvent:")]
        if custom:
            L.append(f"已注册的自定义维度：{', '.join(custom)}")
            rows = query(c, EXP_START, EXP_END, [custom[0]],
                         ["sessions", "totalUsers", "engagementRate", "screenPageViews", "keyEvents"])
            L += ["", "| 变体 | 会话 | 用户 | 参与率 | 浏览 | 关键事件 |",
                  "|---|---:|---:|---:|---:|---:|"]
            for r in rows:
                er = f"{float(r[3])*100:.1f}%" if r[3] else "-"
                L.append(f"| {r[0] or '(not set)'} | {r[1]} | {r[2]} | {er} | {r[4]} | {r[5]} |")
        else:
            L.append("> **无法按 A/C 变体分组**：GA4 属性未注册任何自定义维度。")
            L.append("> `design_variant` 通过 user property 发送，但 Data API 只能查已注册的自定义维度，")
            L.append("> 现在补注册只对**之后**的数据生效，历史 A/C 对比已不可回收。")
            L.append("")
            L.append("可回收的整体实验事件：")
            rows = query(c, EXP_START, EXP_END, ["eventName"], ["totalUsers", "eventCount"],
                         in_list("eventName", ["experiment_exposure", "design_tutorial_click",
                                               "design_category_click", "design_library_click", "design_search"]))
            L += ["", "| 事件 | 用户数 | 事件数 |", "|---|---:|---:|"]
            for r in rows:
                L.append(f"| {r[0]} | {r[1]} | {r[2]} |")
    except Exception as e:
        L.append(f"> 查询失败：{e}")
    L.append("")

    # 2. 全站实验窗口核心指标（按周）
    L += ["## 2. 实验窗口按周趋势", ""]
    try:
        from google.analytics.data_v1beta import RunReportRequest, DateRange, Dimension, Metric
        r = c.run_report(RunReportRequest(
            property=f"properties/{PID}",
            date_ranges=[DateRange(start_date=EXP_START, end_date=EXP_END)],
            dimensions=[Dimension(name="week")],
            metrics=[Metric(name="sessions"), Metric(name="totalUsers"),
                     Metric(name="engagementRate"), Metric(name="screenPageViews")]))
        L += ["| 周 | 会话 | 用户 | 参与率 | 浏览 |", "|---|---:|---:|---:|---:|"]
        for row in r.rows:
            er = f"{float(row.metric_values[2].value)*100:.1f}%"
            L.append(f"| {row.dimension_values[0].value} | {row.metric_values[0].value} | "
                     f"{row.metric_values[1].value} | {er} | {row.metric_values[3].value} |")
    except Exception as e:
        L.append(f"> 查询失败：{e}")
    L.append("")

    # 3. 转化链路
    L += ["## 3. 转化链路（实验窗口内）", ""]
    try:
        rows = query(c, EXP_START, EXP_END, ["eventName"], ["totalUsers", "eventCount"],
                     in_list("eventName", ["page_view", "user_engagement", "scroll_depth",
                                           "checkout_click", "purchase", "form_submit", "purchase_intent"]))
        L += ["| 事件 | 用户数 | 事件数 |", "|---|---:|---:|"]
        for r in rows:
            L.append(f"| {r[0]} | {r[1]} | {r[2]} |")
        names = {r[0] for r in rows}
        if "purchase" not in names:
            L.append("")
            L.append("> **purchase 事件为 0**：Gumroad webhook 的服务端回传没有抵达 GA4。")
            L.append("> 检查 Gumroad Settings → Advanced → Ping 是否指向 webhook URL，")
            L.append("> 以及 Cloudflare Workers `functions/api/gumroad-webhook.js` 的部署状态。")
    except Exception as e:
        L.append(f"> 查询失败：{e}")
    L.append("")

    # 4. 渠道构成
    L += ["## 4. 11-23 SEO 批次窗口渠道构成", ""]
    try:
        rows = query(c, SEO_START, SEO_END, ["sessionDefaultChannelGroup"], ["sessions", "engagementRate"])
        L += ["| 渠道 | 会话 | 参与率 |", "|---|---:|---:|"]
        for r in rows:
            er = f"{float(r[2])*100:.1f}%" if r[2] else "-"
            L.append(f"| {r[0]} | {r[1]} | {er} |")
    except Exception as e:
        L.append(f"> 查询失败：{e}")
    L.append("")

    # 5. 组 A 目标页（修正：传入过滤条件）
    L += ["## 5. 组 A 目标页面表现（SEO 批次窗口）", ""]
    try:
        rows = query(c, SEO_START, SEO_END, ["pagePath"],
                     ["screenPageViews", "totalUsers", "engagementRate"], in_list("pagePath", PAGES))
        L += ["| 页面 | 浏览 | 用户 | 参与率 |", "|---|---:|---:|---:|"]
        for r in rows:
            er = f"{float(r[3])*100:.1f}%" if r[3] else "-"
            L.append(f"| {r[0]} | {r[1]} | {r[2]} | {er} |")
    except Exception as e:
        L.append(f"> 查询失败：{e}")

    path = OUT / f"experiment-recovery-{TODAY.strftime('%Y%m%d')}.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"[完成] {path}")


if __name__ == "__main__":
    main()
