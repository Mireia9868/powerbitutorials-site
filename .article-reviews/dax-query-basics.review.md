# Review: dax-query-basics

# Review: `dax-query-basics`

## 1. AI-isms

**Vague opener.** The intro sentence "A DAX query in Power BI is a statement that starts with `EVALUATE`…" is fine as a definition, but the second half dumps three clauses into one sentence ("…and `EVALUATE` is the only statement that can begin a query in DAX Studio or the DAX query view"). Split: *"A DAX query is a statement that starts with `EVALUATE` and returns a table. In DAX Studio and the DAX query view it is also the only statement that can begin a query."*

**Mechanical transition.** "The shape of a DAX query" → "The simplest valid query is a bare table reference" is fine, but "The moment you want summary rows, you reach for `SUMMARIZE`" is filler-y ChatGPT cadence. Rewrite: *"For summary rows, use `SUMMARIZE`."*

**Filler aside.** "Here is the part that trips people up." — cut it. Lead with the fact: *"`WHERE` is not a DAX function. It is a query clause that only exists inside `EVALUATE`."*

**Hedgy/AI-tone phrasing** to tighten:
- "That is the key distinction" — redundant, delete.
- "When in doubt, prefer `FILTER` for complex logic and reserve `WHERE` for simple column-value tests" — keep but drop "When in doubt."
- "A useful habit is…" and "To go further…" — borderline filler openers; can lead directly with the imperative.

**Em-dash abuse.** One em-dash ("— add an `ISBLANK` check") in an FAQ answer is fine; there are no others, so this is not a major issue. But watch the "which can hide rows you expected — add an `ISBLANK` check" — restructure into two sentences for cleaner publication prose.

**Generic closing line.** "studying those queries in a performance trace is the best way to understand filter-context behaviour in production" reads like AI summary-speak. Rewrite to make a concrete claim or drop it.

**British/American spelling inconsistency.** "behaviour" appears once in body; check the site convention (title uses "Anglicised"?). Otherwise body is US-neutral — pick one.

## 2. Topic fit

**Long-tail rankability: medium-to-good, but the angle is misaligned.** The slug `dax-query-basics` and the title *"DAX Query Basics in Power BI: EVALUATE, SUMMARIZE and WHERE"* targets a legitimate long-tail (people searching "DAX EVALUATE" or "SUMMARIZE WHERE DAX"). However:

- **The `WHERE` angle is weak.** `WHERE` is genuinely rare in practice; most searchers land on `FILTER` or `CALCULATETABLE`. The article spends significant real estate defending `WHERE` and then finally says "prefer `FILTER`" — that contradiction dilutes the search intent. Consider reframing the title to *"DAX Queries in Power BI: EVALUATE, SUMMARIZECOLUMNS and DEFINE"* — `SUMMARIZECOLUMNS` is a much higher-volume search term and matches what Power BI actually generates.
- **Missing the highest-intent anchor: DAX Studio.** The DAX Studio link is buried at the end. Anyone searching this topic is probably doing so because they just installed DAX Studio. Pull that link into the intro and provide an actual "here's the first query to type" walkthrough.
- **Competition check.** This exact topic is covered well by SQLBI and Microsoft Learn. To rank organically at scale (~1k UV/day goal is aggressive), you need a narrower hook: e.g., "How to write a DAX query in Power BI's built-in DAX query view (not Studio)" — no dedicated canonical does that well.
- **Serve the goal?** Marginal. `dax-query-basics` is unlikely to be a top-of-funnel entry to 1k/day alone; it works as an internal-hub article *if* it links out to higher-traffic pieces (`dax-studio-getting-started`, `calculate-function`). It does that in "Related Reading," so keep it — but don't expect it to carry volume.

**Better angle:** lead with "first DAX query in Power BI Desktop's built-in DAX query view," use `DAX Studio` as the secondary path, and demote `WHERE` to a subsection under "Clauses." That is both more rankable and more useful.

## 3. Errors

**Frontmatter / format:**
- `pubDate: 2026-12-09` is in the future. If the pipeline enforces `pubDate <= today`, this will not publish. Verify intent.
- `tags: ["dax", "bing-keyword"]` — `bing-keyword` is clearly a placeholder/generator tag; strip before publish unless your taxonomy explicitly accepts it.
- `featured: false` and `draft: false` — fine.

**Description (frontmatter `description`):** it recycles the exact intro sentence word-for-word ("A DAX query in Power BI is a statement that starts with `EVALUATE`… only statement that can begin a query"). Duplicated meta descriptions hurt CTR on SERP. Rewrite to a distinct 140–160 char pitch, e.g. *"Write your first DAX query in Power BI: how EVALUATE returns a table, how SUMMARIZE groups and aggregates, and when to use FILTER instead of WHERE."*

**Technical accuracy — real problems:**

1. **"`SUMMARIZE`... `COUNTROWS(Sales)`" inside `SUMMARIZE`.** This is technically valid but `COUNTROWS(Sales)` inside a `SUMMARIZE` extension column counts *all* `Sales` rows, not the rows for the group. The "not the same as `CALCULATE`" caveat in point 1 partly rescues this, but it is misleading for a basics article and will confuse beginners who copy the query and get the same count in every row. Use `CALCULATE(COUNTROWS(Sales))` or `COUNTX(RELATEDTABLE(Sales), Sales[Quantity])` — or drop the aggregate and only show `SUM(Sales[SalesAmount])`.

2. **Missing critical caveat — no warning about `SUMMARIZE` vs `SUMMARIZECOLUMNS` filter-context bug.** The article says "wrap the whole query in `CALCULATETABLE` if you need to fix context" — this is not what SQLBI/Microsoft actually recommend; the recommendation is to *avoid* `SUMMARIZE` for aggregation and use `SUMMARIZECOLUMNS` or `ADDCOLUMNS(SUMMARIZE(...))`. The current guidance is arguably wrong.

3. **Table in "Common errors":** row *"'Query contains no DEFINE' | `DEFINE` used with no statement"* — this is not a real DAX error message. The real error for a misused `DEFINE` is a parser error like *"Query does not contain EVALUATE."* Fix the error text.

4. **Table row *"Column not found by name when used in FILTER"*** — this is not a real error string (DAX returns "The name 'X' wasn't found" or similar), and the description ("Move `FILTER` outside or rename via `SELECTCOLUMNS`") is not standard DAX vocabulary. Rewrite.

5. **`ORDER BY` section:** "you sort by column name or by the position of a column expression" — you cannot order by ordinal position the way SQL allows; you order by column name or expression. Delete "or by the position of a column expression."

6. **"you can suppress ties"** in the `ORDER BY` section — you cannot suppress ties in DAX `ORDER BY`; you *can* add `START AT` for `TOPN` paging. Wrong claim; either explain `START AT` correctly or delete the sentence.

7. **Worked query:** `FILTER(ALL('Date'[Year]), 'Date'[Year] >= YEAR(TODAY()) - 1)` inside `SUMMARIZECOLUMNS` — the filter-table argument expects a *grouping* filter over the grouping columns. This works syntactically for grouping on `'Date'[Year]`, but wrapping `ALL('Date'[Year])` inside `SUMMARIZECOLUMNS`'s filter slot without explicitly indicating it applies to the `'Date'[Year]` group is a common source of confusion. It's technically valid but the article doesn't explain it, and a beginner will mis-apply it. Either simplify (drop the date filter, use a simple year-in) or explain "filters on a grouping column go inside `SUMMARIZECOLUMNS`."

8. **`FILTER(...) > MinThreshold` inside `EVALUATE`:** `MinThreshold` is declared via `DEFINE VAR`. DAX `FILTER` predicates can use query-level `VAR` — yes this works — but the article never explains that `DEFINE VAR` values are usable in the predicate. A buyer will wonder. Add one clause.

9. **`[Total Sales] > MinThreshold` in `FILTER`** where `[Total Sales]` is a `SUMMARIZECOLUMNS` extension column — works, but again assumes reader knows extension columns from `SUMMARIZECOLUMNS` land in a different scope than `SUMMARIZE`. Add a sentence.

10. **`WHERE ... IN { "Bikes", "Clothing" }` — is `IN` supported in `WHERE`?** Yes, `IN` is supported in query-level `WHERE`. Good. But the article says `WHERE` "supports... `NOT`, and boolean combinations with `&&` and `||`" — `||` is not standard in `WHERE` in DAX; it is `UNION`/`INTERSECT`/`EXCEPT` or `OR`-joined predicates (in DAX query `WHERE`, `&&` and `||` do work but are historically less documented; verify against a live DAX Studio run before publishing — if you cannot confirm `||` in `WHERE`, remove the claim).

11. **"Is SUMMARIZE still recommended" FAQ:** "Microsoft's documentation notes `SUMMARIZE` can produce unexpected results when extension expressions depend on relationships" — this softens the truth. The real known issue is that `SUMMARIZE` extension columns are **not** subject to context transition the way users expect and were deprecated in favor of `ADDCOLUMNS` over `SUMMARIZE` (SQLBI's long-standing guidance). Either cite SQLBI properly or phrase as "documented limitations" without vague "can produce unexpected results."

**Links — all verified against the slug list:**
- `/tutorials/dax-studio-getting-started/` ✓
- `/tutorials/dax-basics/` ✓
- `/tutorials/calculate-function/` ✓
- `/tutorials/filter-context-row-context-explained/` ✓
- `/tutorials/dax-variables-guide/` ✓
- `/tutorials/measure-vs-calculated-column/` ✓
- `/tutorials/dax-optimization-techniques/` ✓
- `/tutorials/dax-troubleshooting-guide/` ✓

No broken internal links. Good internal linking coverage overall. Consider adding `/tutorials/dax-optimization-techniques/` inline near the "DEFINE MEASURE for testing" tip rather than only in Related Reading — it is the natural next step from that habit.

**FAQ format:** Q/A pairs are properly structured. Answers are too long (3–4 sentences each); trim to 2. The first FAQ duplicates content already in the "WHERE vs FILTER" section — either cut the duplication or make the FAQ answer link to that section.

**Slug naming:** `dax-query-basics` vs sibling slugs like `dax-basics` — potentially cannibalizing. Confirm `dax-basics` doesn't already cover `EVALUATE`/query basics; if it does, this article must differentiate hard (via "DAX query view walkthrough" per §2).

---

**VERDICT: PUBLISH-AFTER-FIX** — correct the factual errors in §3 items 1, 3–7, 10, 11; strip the `bing-keyword` tag; rewrite the duplicate meta description; and consider retitling to lead with `SUMMARIZECOLUMNS` / DAX query view for better long-tail fit.