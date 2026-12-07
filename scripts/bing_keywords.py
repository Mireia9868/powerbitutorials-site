#!/usr/bin/env python3
"""
Bing Webmaster Tools — 自动拉取关键词 + 生成选题队列。

数据源：Bing Webmaster API GetQueryStats（REST JSON，返回按周的查询级展示/点击/排名）
认证：API Key（BWT → Settings → API Access → Generate API Key）
用法：
    BING_WEBMASTER_API_KEY=<key> python scripts/bing_keywords.py --refresh
    BING_WEBMASTER_API_KEY=<key> python scripts/bing_keywords.py --report    # 只输出报告不改文件
环境变量：
    BING_WEBMASTER_API_KEY  必需（或把 key 文本放进仓库根目录 bing-webmaster-api-key.txt，已被 gitignore）
    BING_SITE_URL           默认 https://powerbitutorials.com/

输出：
    scripts/bing-topic-queue.json（追加新选题，去重）
    docs/bing-keyword-snapshot-YYYYMMDD.md（本次关键词快照）
"""
import os, sys, json, re, datetime, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_FILE = os.path.join(ROOT, "bing-webmaster-api-key.txt")
API_KEY = os.environ.get("BING_WEBMASTER_API_KEY", "").strip()
if not API_KEY and os.path.exists(KEY_FILE):
    API_KEY = open(KEY_FILE, encoding="utf-8").read().strip()
SITE_URL = os.environ.get("BING_SITE_URL", "https://powerbitutorials.com/")
QUEUE = os.path.join(ROOT, "scripts", "bing-topic-queue.json")
CONTENT = os.path.join(ROOT, "src", "content", "tutorials")
BASE = "https://ssl.bing.com/webmaster/api.svc/json/GetQueryStats"


def fetch():
    if not API_KEY:
        sys.exit("[缺少凭据] 设置 BING_WEBMASTER_API_KEY 环境变量，"
                 "或把 key 放进仓库根目录 bing-webmaster-api-key.txt。"
                 "获取路径：Bing Webmaster Tools → Settings → API Access → Generate API Key。")
    params = urllib.parse.urlencode({"siteUrl": SITE_URL, "apikey": API_KEY})
    req = urllib.request.Request(f"{BASE}?{params}", headers={"User-Agent": "pbt-content-bot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8")
    except Exception as e:
        sys.exit(f"[API 请求失败] {e}")
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        sys.exit(f"[响应非 JSON] {body[:300]}")
    if "d" not in data:
        sys.exit(f"[响应异常] 无 'd' 字段：{str(data)[:300]}")
    return data["d"]


def parse_msdate(raw):
    m = re.search(r"/Date\((\d+)", str(raw))
    if m:
        return datetime.datetime.fromtimestamp(int(m.group(1)) / 1000).date()
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", str(raw))
    return datetime.date(*map(int, m.groups())) if m else None


def aggregate(rows, weeks=4):
    """按 query 聚合最近 N 周；API 字段是 ×10 的定点数。"""
    cutoff = datetime.date.today() - datetime.timedelta(weeks=weeks)
    agg = {}
    for r in rows:
        d = parse_msdate(r.get("Date"))
        if not d or d < cutoff:
            continue
        q = (r.get("Query") or "").strip().lower()
        if not q:
            continue
        a = agg.setdefault(q, {"imp": 0, "clk": 0, "pos_sum": 0.0, "n": 0})
        a["imp"] += int(r.get("Impressions") or 0)
        a["clk"] += int(r.get("Clicks") or 0)
        # REST GetQueryStats 返回真实排名值（旧 SOAP 文档里的 ×10 定点数已不适用）。
        # 用 -1 表示无排名，跳过。
        pos = float(r.get("AvgImpressionPosition") or 0)
        if pos > 0:
            a["pos_sum"] += pos
            a["n"] += 1
    out = []
    for q, a in agg.items():
        out.append({
            "keyword": q,
            "impressions": a["imp"],
            "clicks": a["clk"],
            "ctr": a["clk"] / a["imp"] if a["imp"] else 0,
            "position": a["pos_sum"] / a["n"] if a["n"] else 0,
        })
    out.sort(key=lambda x: -x["impressions"])
    return out


def existing_posts():
    posts = []
    import glob
    for f in glob.glob(os.path.join(CONTENT, "*.md")):
        slug = os.path.basename(f)[:-3]
        if slug.startswith("de-"):
            continue
        txt = open(f, encoding="utf-8").read()
        fm = txt.split("---", 2)[1] if txt.startswith("---") else ""
        t = re.search(r'^title:\s*"?(.*?)"?$', fm, re.M)
        posts.append((slug, (t.group(1) if t else "").lower()))
    return posts


def covered(kw, posts):
    stop = {"power", "bi", "in", "the", "a", "of", "to", "for", "and", "with",
            "how", "what", "is", "vs", "best", "way", "ways"}
    toks = [w for w in re.findall(r"[a-z]+", kw) if w not in stop and len(w) > 2]
    if not toks:
        return True
    best = 0
    for slug, title in posts:
        hit = sum(1 for w in toks if w in title or w in slug.replace("-", " "))
        best = max(best, hit / len(toks))
    return best >= 0.66


def slugify(kw):
    s = re.sub(r"[^a-z0-9\s-]", "", kw.lower())
    s = re.sub(r"\s+", "-", s.strip())
    return s[:60].strip("-")


def load_queue():
    if os.path.exists(QUEUE):
        return json.load(open(QUEUE, encoding="utf-8"))
    return []


def main():
    report_only = "--report" in sys.argv
    raw = fetch()
    agg = aggregate(raw)
    posts = existing_posts()
    queue = load_queue()
    taken = {p[0] for p in posts} | {item["slug"] for item in queue}

    # 选题机会分两类：
    # 1) GAP：有排名但站内无对应页 → 新建专页
    # 2) 高展示低点击：即使有相关文章，也值得做意图更精准的专页/深度变体
    #    （dax studio 这类词 CTR 0.15%，说明现有页没接住搜索意图）
    gaps = [x for x in agg if x["impressions"] >= 20 and 2 <= x["position"] <= 10
            and not covered(x["keyword"], posts)]
    low_ctr = [x for x in agg if x["impressions"] >= 25 and x["position"] <= 10
               and x["ctr"] < 0.02 and x not in gaps]

    today = datetime.date.today().isoformat()
    snap = [f"# Bing 关键词快照 · {today}", "",
            f"API：GetQueryStats（最近 4 周）｜站点：{SITE_URL}｜原始行数：{len(raw)}", "",
            f"聚合关键词数：{len(agg)}｜GAP 词：{len(gaps)}｜高展示低点击：{len(low_ctr)}", "",
            "## TOP 20 展示", "", "| 关键词 | 展示 | 点击 | CTR | 排名 |", "|---|---:|---:|---:|---:|"]
    for x in agg[:20]:
        snap.append(f"| {x['keyword'][:50]} | {x['impressions']} | {x['clicks']} | "
                    f"{x['ctr']:.2%} | {x['position']:.1f} |")
    snap += ["", "## GAP 词（有排名无专页）", ""]
    for x in gaps[:15]:
        snap.append(f"- {x['keyword']} — 展示 {x['impressions']}，排名 {x['position']:.1f}")
    snap += ["", "## 高展示低点击（改写现有页或做长尾变体）", ""]
    for x in low_ctr[:15]:
        snap.append(f"- {x['keyword']} — 展示 {x['impressions']}，CTR {x['ctr']:.2%}，排名 {x['position']:.1f}")

    snap_path = os.path.join(ROOT, "docs", f"bing-keyword-snapshot-{datetime.date.today():%Y%m%d}.md")
    if not report_only:
        open(snap_path, "w", encoding="utf-8").write("\n".join(snap) + "\n")
        print(f"[✓] 快照写入 {snap_path}")
    else:
        print("\n".join(snap[:30]))

    added = 0
    if not report_only:
        for x in (gaps + low_ctr):
            if added >= 8:
                break
            slug = slugify(x["keyword"])
            if not slug or slug in taken:
                continue
            taken.add(slug)
            queue.append({
                "slug": slug,
                "title": x["keyword"].capitalize()[:60],
                "category": "dax",
                "difficulty": "Intermediate",
                "tags": ["bing-keyword", "auto"],
                "signal": f"Bing API {today} · {x['keyword']} · imp={x['impressions']} · pos={x['position']:.1f}",
                "research": {
                    "date": today, "source": "Bing Webmaster API GetQueryStats",
                    "keyword": x["keyword"], "impressions": x["impressions"],
                    "clicks": x["clicks"], "position": round(x["position"], 1),
                    "verdict": "go",
                    "angle": "GAP 词：新建专页" if x in gaps
                             else f"高展示低点击：现有页 CTR {x['ctr']:.2%}，需做意图更精准的专页或深度变体",
                    # 防止自动化在已有相似文章时写出重复内容
                    "differentiation": "if a similar article exists, use a distinct angle; do not duplicate",
                },
            })
            added += 1
        json.dump(queue, open(QUEUE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"[✓] 队列新增 {added} 条（共 {len(queue)} 条）→ {QUEUE}")


if __name__ == "__main__":
    main()
