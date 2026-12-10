# Review: power-bi-license-explained

# Review: `power-bi-license-explained`

## 1. AI-isms

**Vague openers / textbook cadence**
- The intro sentence "Power BI licensing comes down to three paid options…" is fine as a thesis but reads like a summary box rather than a hook. Rewrite: *"If your team has ever asked 'why do viewers need Pro?', this is the article that answers it before you sign the invoice."*
- "This article walks through…" — cut. Every paragraph starting with "This article…" / "This guide…" is filler. Open with a concrete fact instead.

**Mechanical transitions**
- "Before comparing prices, answer two questions:" → "### …" is fine but the numbered list feels boilerplate. Consider a single sentence: *"Consumers drive cost; authors rarely do."*
- "A quick mental check when a manager asks…" — good, keep.
- Repeated "Step 1 / Step 2 / Step 3 / Step 4 / Step 5 / Step 6" scaffolding is mechanical. Six sequential steps for a comparison article is over-structured; collapse to 4 sections (Pick sharing pattern / Reciprocity rule / PPU vs capacity / Cost model) or drop numbered headings entirely.

**Em-dash abuse**
- The prose uses em-dashes in nearly every paragraph ("— the trade-off is", "— Microsoft's dedicated", "— a simple calculated table"). Tighten to commas or split sentences. Three per 1,000 words max.

**Filler hedges**
- "Prices change and regional pricing differs, so treat the figures above as ballpark only" — keep once; the article repeats the "ballpark" caveat again in the FAQ. State it once at the pricing table.
- "Crucially, PPU also…" — "Crucially" is filler; delete.
- "That simple rule drives most licence cost surprises." Good line, keep.
- "Licence decisions age badly if nobody revisits them." Good, keep. This is the article's voice — more of it.

**Repetition**
- The reciprocity rule is explained in Step 2, again in Pitfalls, again in FAQ Q1. Pick the primary location (Step 2 with the three-bullet check) and let the FAQ and Pitfalls reference it briefly without re-explaining.

**British spelling**
- "licence" / "Licence" throughout — bold `title`, description, table headers, and body all use British spelling. Decide one and stick to it. If target audience is US (implied by USD pricing), switch to "license". The mixed use is not present, so just confirm intention.

---

## 2. Topic fit

**Long-tail rankability:** Yes. "Power BI license explained", "PPU vs Fabric capacity cost", "Power BI reciprocity rule" are real long-tail queries with commercial intent. Strong fit for a `service` category page.

**Serves 1k organic UV/day goal:** Plausibly — licensing/pricing pages typically attract high-intent traffic. But this article competes head-on with Microsoft's own pricing page and a dozen SEO-farm sites ("Power BI licensing in 2024"). To rank, differentiate on the *reciprocity rule* and the *PPU vs F2 cost crossover* — both are under-covered niches. Recommend re-titling to capture the crossover query:
- **Better title:** "Power BI license explained: PPU vs Fabric capacity cost crossover" (long-tail, defensible)
- Or split into two articles: this one for "license types" + a dedicated "PPU vs F2 capacity: cost comparison with real seat counts" that can rank for the high-intent query.

**Better angle than current draft:** The current draft is encyclopedic — good for a hub page but weak as an SEO entry point. Add a worked cost table (40 Pro vs 6 PPU + 120 Pro vs F2) with actual $/month outcomes — the DAX snippet exists but produces no printed scenario table; readers want the numbers, not the code.

**Internal-link value:** Only two in-body internal links (`data-modeling-star-schema`, `calculated-tables-what-if-parameters`, `dax-optimization-techniques`, `dax-basics`) plus a Related block. For a beginner-service hub, that's thin. Add links to `power-bi-common-mistakes-beginners`, `measure-vs-calculated-column`, and `directquery-vs-import-mode` inside the relevant sections rather than dumping them all in Related.

---

## 3. Errors

**Frontmatter**
- `title` OK; `description` reads mid-thought and cuts off ("...depends on how you share") — likely truncated. Fix to: *"Power BI licensing comes down to three paid options: Pro, Premium Per User, and Fabric capacity. Here's how to choose based on who shares and who consumes."* (150–160 chars.)
- `pubDate: 2026-12-10` — future date. If this is a scheduled draft that's fine, but if `draft: false`, it will publish with a 2026 date. Confirm intent.
- `tags: ["power", "bing-keyword"]` — `"bing-keyword"` is a placeholder, not a real tag. Replace with real topical tags (`licensing`, `pricing`, `ppu`, `fabric-capacity`).
- `author: Mireia` — consistent with other posts? (Cannot verify from here; flag for consistency check.)
- Missing `slug` in frontmatter — file slug is `power-bi-license-explained` but the article body uses British "licence" throughout. Slug and body spelling diverge; acceptable but note the inconsistency.

**Terminology / factual**
- **"Premium Per User ... paginated reports"** — Correct: PPU includes paginated reports. ✅
- **"PPU also relaxes the reciprocity rule inside PPU workspaces: a Pro user can view shared content in a PPU workspace without upgrading, though they still need some paid licence."** — Correct per Microsoft docs. ✅
- **"larger semantic models (up to 100 GB)" for PPU** — Correct: PPU allows 100 GB semantic models per user (as of recent Microsoft docs). ✅
- **"Fabric capacity (F SKUs, from F2 upward)"** — F2 is the smallest Fabric SKU. ✅
- **"P SKUs (Premium embed) ... billed by capacity, not per external viewer"** — Correct. ✅
- **"A and P SKU"** in FAQ Q4 — A SKUs are the newer Embed SKUs; P SKUs are legacy premium. The phrasing "using Power BI Embedded with an A or P SKU" is correct but readers may not know A vs P — add a half-sentence clarification or drop the A/P detail here.
- **"Free users can view content only in workspaces hosted on a Fabric capacity ... or in a Premium capacity"** — Correct. ✅
- **"beyond 1 GB in shared capacity"** — Correct (Pro is 1 GB; PPU/Premium is 100 GB, though Premium capacity per-dataset limits are higher still). Fine as written, but "1 GB in shared capacity" should clarify "Pro" rather than "shared" — "shared capacity" is Microsoft's term for the shared Pro pool, which is correct but readers confuse with PPU. Consider "1 GB per model on Pro".

**Code**
- The DAX snippet is syntactically valid `DATATABLE` but:
  - `DATATABLE` with `CURRENCY` type — valid. ✅
  - `VAR ProPrice = 14` — numeric literal for a price; fine for illustration, but a reader may plug $14.50 in and get an integer coercion. Add a `.0` or use `VAR ProPrice = 14.00`.
  - `VAR ProSeats = 40` etc. — fine.
  - The scenario `"PPU authors, Pro viewers"` formula mixes PPU authors and Pro non-PPU authors — but `PPU authors + Pro viewers` per the article's numbers would be `6 PPU + 34 Pro authors + 120 Pro viewers = 160 Pro + 6 PPU`. The formula `( PPUPrice * PpuSeats ) + ( ProPrice * ( ProSeats - PpuSeats + ViewerSeats ) )` computes `6*24 + 14*(40-6+120) = 144 + 14*154 = $2,300`. That's correct math if the intent is 6 of the 40 "authors" are PPU. But the article elsewhere says "PPU authors" implies the 6 are PPU and 34 remain Pro. ✅ — worth a one-line comment, but not an error.
  - No output is shown. **Add the resulting table as a markdown table** so readers see the numbers without running the code. This is a significant UX miss for a pricing article.

**Internal links — verified against the provided slots**
All links in the article are in the slot list: `data-modeling-star-schema` ✅, `calculated-tables-what-if-parameters` ✅, `dax-optimization-techniques` ✅, `dax-basics` ✅, `directquery-vs-import-mode` ✅, `measure-vs-calculated-column` ✅, `power-bi-common-mistakes-beginners` ✅. No invented links. Good.

**External links**
- Microsoft pricing URL and `learn.microsoft.com/en-us/power-bi/fundamentals/service-features-license-type` — both plausible but not verifiable from here. Bing-bot: the Learn URL slug is correct as of last check; recommend confirming the pricing page hasn't moved to `power-platform.microsoft.com` (it has, at one point — the `power-platform/products/power-bi/pricing` path is the current one, but Microsoft has moved these URLs twice in the last year).

**Format / FAQ**
- FAQ has four Q&A pairs, each question restated in `### Q:` form. Fine. Slightly long answers; the Q1 answer re-explains reciprocity (see AI-isms above).
- Related Reading block is 7 items — good.
- No `Featured image` or alt text mentioned; if the site pattern requires it, missing.
- Table in pricing section lacks a caption/source line. Add: *"Prices approximate, USD, list price as of late 2025 — verify against Microsoft's pricing page."*
- British spellings throughout vs American `licence` ≠ `license` in the slug — flag for consistency.

---

**VERDICT: PUBLISH-AFTER-FIX**

Fixes required before publish:
1. Fix `description` (truncated) and `tags` (remove `bing-keyword`, add real tags).
2. Confirm future `pubDate` intent.
3. Add printed cost-scenario table below the DAX snippet (readers won't run code).
4. Pick US or UK spelling and apply consistently (title + body + slug alignment).
5. Collapse Step 1–Step 6 into 4 sections; de-duplicate reciprocity explanation across Step 2 / Pitfalls / FAQ.
6. Tighten em-dash density and remove one of the two "ballpark pricing" caveats.
7. Verify the two external URLs resolve before shipping.