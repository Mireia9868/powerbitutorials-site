# Review: dax-in-power-bi-vs-measures

# Editorial Review — `dax-in-power-bi-vs-measures`

## 1. AI-isms

**Vague openers / filler**

- *"the function that bends filter context and unlocks almost everything interesting."* — "unlocks almost everything interesting" is pure LLM enthusiasm. Rewrite: "`CALCULATE` is the only function that modifies filter context, which is why most non-trivial measures go through it."
- *"Watching the values change is worth more than reading three more pages of definitions."* — Chatty aphorism. Rewrite: "Repeat this with `CALCULATE` wrapped around your measure and compare the two results side by side."
- *"is one of the fastest ways to build intuition about filter context."* — Soft, unfalsifiable. Rewrite: "is the quickest way to check whether a measure's filter context matches what you expect."
- *"Beginners usually start with aggregation functions and later discover that `CALCULATE`…"* — Narrated journey, no information. Cut or replace with a concrete statement.
- *"a short decision list"* — hedging label in the heading for what is just a decision list. Use "Choosing the container".

**Mechanical transitions / em-dash abuse**

- *"A fourth place — the DAX query window in DAX Studio or Power BI's query view — is for inspecting…"* — em-dash aside; convert to a sentence: "A fourth place, the DAX query window in DAX Studio or Power BI's query view, is for inspecting…" (or restructure entirely).
- *"do the heavy lifting in Power Query instead, where the transformation is compressed before it reaches the model."* — "heavy lifting" + factually muddled (Power Query transformations are compressed at model load, not "compressed before"). Rewrite: "perform the transformation in Power Query instead, so it is compressed on load rather than materialised as a calculated table."
- *"— both usually not what you want."* — clipped em-dash ending. Rewrite: "…either shows the first value or generates an implicit measure, and neither is usually what you want."
- *"The fix is a measure."* / *"They look similar in the formula bar but behave completely differently."* — punchy one-liners stacked back to back. Vary rhythm; merge or expand one of them.
- Two *"useful for"* clauses open consecutive paragraphs ("which makes them useful for row-level logic", "which makes columns useful for…"). Rewrite the second.

**Structural tells**

- Skeleton is entirely predictable: definition → table → three H3s → numbered list → "Where X fits" → "Practical next steps" → FAQ → Related Reading. Acceptable structure, but the FAQ answers repeat the body almost verbatim (Q2 and Q4 restate the column/measure section). Trim Q4 or make it specifically about the `SUM`-in-a-column failure.
- Tables and code blocks carry nearly all the value — good — but the prose around them is where the AI-isms cluster.

## 2. Topic fit

**Long-tail rankability: moderate.** "dax in power bi vs measures" is a confused slug — the H1 ("Where Measures, Columns and Queries Fit") targets a real query cluster ("measure vs calculated column" is saturating), but the body is a beginner orientation piece, not a comparison. There is no sharp head term ("DAX measures vs calculated columns vs calculated tables") and no differentiating angle.

**Goal (1k organic UV/day) — weak on its own.** This is a classic generic "what is DAX" article competing against Microsoft Docs, SQLBI, and dozens of listicles. It will not rank on the primary term. It can earn long-tail traffic only if it is pitched as a *decision guide* rather than a *definition guide*.

**Better angles (pick one and rework the intro/slug):**

1. **"Measure or Calculated Column? DAX Decision Guide with Examples"** — lead with the misdiagnosis (the "same value in every row" bug), put the decision list at the top, then the three containers. This connects to the FAQ and is what actually gets searched.
2. **"Why Your DAX Column Shows the Same Value in Every Row"** — a symptom-led article; very concrete, low competition, high intent, and it naturally flows into measure vs column vs table.
3. Keep the current title only if the article adds a genuinely comparative section (cost, storage, filter behaviour, refresh impact) that isn't in the current draft. Right now the "vs" in the slug is unmet.

Recommendation: angle 1 or 2. Current draft is a reusable base for either.

## 3. Errors

**Frontmatter**

- No issues blocking publish: `pubDate: 2026-12-22`, `draft: false`, category `dax`. Confirm the schedule is intentional (currently ~a year out relative to typical editing time).
- `tags: ["dax", "bing-keyword"]` — `bing-keyword` is not a real tag, it's a leftover placeholder. Remove or replace with a real tag (e.g., `measure-vs-column`).
- Note: `title` and slug diverge ("vs measures" vs "Where Measures, Columns and Queries Fit"). If the slug stays, tighten the H1 to match search intent (see Topic fit).

**Broken/imagined internal links**

All eight Related Reading slugs verified against the provided real-slug list:
- `/tutorials/dax-basics/` ✅
- `/tutorials/measure-vs-calculated-column/` ✅
- `/tutorials/calculate-function/` ✅
- `/tutorials/filter-context-row-context-explained/` ✅
- `/tutorials/dax-variables-guide/` ✅
- `/tutorials/dax-time-intelligence-ytd-qtd-mtd/` ✅
- `/tutorials/dax-query-basics/` ✅
- `/tutorials/dax-switch-function/` ✅

No imagined links. External links (learn.microsoft.com/dax/*, sqlbi.com/articles/row-context-and-filter-context-in-dax) resolve to real, canonical pages.

**DAX / terminology**

- `Date` calculated table example: `ADDCOLUMNS(CALENDAR(...), "Year", YEAR([Date]), …)` — inside `ADDCOLUMNS` the column reference is `[Date]`, which is correct against `CALENDAR`'s output column. ✅
- `FORMAT([Date], "Q")` — in DAX, `"Q"` is a literal string, not a quarter placeholder; the DAX example returns `"Q"` for every row. Real quarter format is `FORMAT([Date], "Q")` only works in .NET custom format *quoted* — this is a genuine bug. Correct: `"Quarter", FORMAT([Date], "Q")` will not produce Q1–Q4; use `"Quarter", "Q" & FORMAT([Date], "Q")` **does not work either**. Correct DAX: `"Quarter", "Q" & ROUNDUP(MONTH([Date])/3, 0)` or `FORMAT([Date], "Q")` won't work. Fix the row to `"Quarter", "Q" & FORMAT(ROUNDUP(MONTH([Date])/3, 0), "0")` or similar. **Must fix.**
- `Sales YoY %` measure uses `DATEADD('Date'[Date], -1, YEAR)` — correct, but the article never mentions the required contiguous, marked date table earlier. Add a one-line prerequisite.
- `TREATAS({"Bikes", "Accessories"}, 'Product'[Category])` — valid; note that `TREATAS` inside `SUMMARIZECOLUMNS` as a filter argument is acceptable for a demo, but readers will copy this and hit context issues. Consider a comment.
- "the only function that can change filter context" for `CALCULATE` — slightly strong; `CALCULATETABLE` also modifies filter context, and context transition is a distinct mechanism. Rewrite: "the main function for modifying filter context" or "the only function that applies filter modifiers to an existing filter context (context transition aside)".
- "`DIVIDE` returns blank instead of an error when the denominator is zero or blank" — correct, but worth noting DIVIDE returns BLANK, not zero, and there's a `DIVIDE(..., alternateResult)` overload; fine as-is, optionally add.
- "Columns do not aggregate. If you put a column in a card visual, Power BI either shows the first value or generates an implicit measure" — directionally correct but imprecise: a numeric column dropped into a card typically sums (implicit measure) unless configured otherwise; the "shows the first value" case usually arises with non-numeric or "don't summarize" set. Reword: "Power BI may sum it (implicit measure) or show an unaggregated value — neither is usually what you want."
- `SWITCH(TRUE(), ...)` described as "a compact way to write a cascading `IF`" — correct. Should mention that `SWITCH` here returns a text column (type inference on mixed string/number matters) — optional.
- "DAX function reference groups functions into categories: aggregation, filter, time intelligence, mathematical, text, relationship and so on" — Microsoft's categories use "Relationship functions" and "Information functions"; the list is fine but "aggregation" is technically "Aggregation functions" — small.
- "a fourth place — the DAX query window in DAX Studio or Power BI's query view" — accurate; note Power BI's query view is a DAX query *editor* against the model, but this is arguably a distinct DX surface. Acceptable.
- `format: Q` bug is the only hard error.

**FAQ/format**

- Q1 heading uses "Q: …", fine.
- Q2 answer recommends a calculated column for per-row margin "if you want to filter or slice by it" — this is defensible, but the stronger recommendation for the vast majority of cases is a measure; the current answer risks teaching the anti-pattern it just spent the article warning against. Soften: "Prefer a measure unless you genuinely need it as a row attribute, e.g., to use it as a slicer or axis."
- Q4 duplicates the "Practical next steps" / container decision list point — trim to avoid repetition.
- Q5 "A report uses visuals and measures. DAX queries are for external tools and performance work" — correct, but "Power BI's query view also uses them for inspection and debugging" is slightly contradictory with the "No" opener; clarify that query view *edits*/runs DAX queries against the model and is not what renders a report.
- No author bio / last-updated line — check site convention.
- Heading for Related Reading capitalised inconsistently with other H2s (all sentence case) — "Related Reading" ok if site convention is Title Case; verify.

**Fix list, ordered by severity:**

1. **Bug:** `FORMAT([Date], "Q")` does not produce quarter numbers — rewrite the calculated date-table example.
2. **Frontmatter:** remove/replace `bing-keyword` tag.
3. **Accuracy:** soften "the only function that can change filter context" (`CALCULATE`).
4. **Accuracy:** reword the "column in a card visual" sentence.
5. **FAQ:** trim Q4 duplication, soften Q2's calculated-column advice.
6. **Style:** strip the AI-isms listed in §1 (especially "unlocks almost everything interesting", "worth more than reading three more pages", "heavy lifting").
7. **Angle:** retitle/reslug toward a decision-guide long-tail; the "vs measures" slug currently promises a comparison the body doesn't deliver.

---

VERDICT: PUBLISH-AFTER-FIX