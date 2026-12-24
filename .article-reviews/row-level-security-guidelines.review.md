# Review: row-level-security-guidelines

## 1. AI-isms

The draft is uncharacteristically clean for AI prose, but several patterns are present:

**Vague, thesis-statement opener**
- "Row-level security guidelines are the rules you set for yourself before writing a single DAX filter…" — "guidelines are the rules you set for yourself" is circular (guidelines = rules) and definitional mush. **Rewrite:** "Before you write the first DAX filter, decide these five things. They are what separates an RLS role that survives three reorgs from one that gets deleted and rebuilt every quarter."

**Mechanical paragraph scaffold / filler transitions**
- "The guidelines below are organized around four ideas: … and testing that is repeatable." — roadmap sentences that restate the headings. **Delete outright**; the H2s say this.
- "This depends on filter direction." and "Two consequences to plan for:" and "Two maintenance rules follow." — staccato announcement sentences. Fold the content into the sentence that follows: "The pattern only holds if relationships run single-direction from dimension to fact; see…" and "Keep the security table in the same model — never a separate report — and normalise case once in Power Query."
- "Treat the security layer like a public API. That means a short written contract:" — "That means" is a connective crutch. **Rewrite:** "Write a short contract for the security layer: which table each role filters, which identity column it uses…"
- "The rule: the number of roles should…" — colon-cadence used repeatedly (also "Two maintenance rules follow", "That means a short written contract", "Two consequences to plan for"). Vary or remove.

**Em-dash abuse (clearly over the human threshold)**
Six em-dashes in ~1,400 words, clustered where the writer is asserting a caveat:
- "structure bugs — duplicated role definitions…"
- "a dedicated security table — typically `SecurityUsers`…"
- "see no data, not all data — verify this explicitly…"
- "their UPN has no match … — test with 'View as role'…"
- "not the number of organizational units."
**Fix:** replace with commas, parentheses, or a new sentence. e.g. "Most RLS incidents are structure bugs: duplicated role definitions, filters sprinkled across a dozen tables…" (also fixes the semicolon+em-dash pile-up in that sentence, which is grammatically a fragment on both sides).

**Title-case / boilerplate tell**
- "Related Reading" with title-cased link labels duplicates the in-body links (bidirectional-filtering-guide, star-schema, filter-context-row-context-explained all already linked above). Redundant AI-style footer. **Cut to 3 genuinely new links** (DAX Variables, CALCULATE, DAX Troubleshooting) or remove the section.

**Hedged intensifiers**
- "the fastest route to…", "the fastest way to convince a reviewer…", "nearly impossible to debug", "almost always a `CALCULATE`…", "the most common audit finding." Each is an unsupported superlative; either supply the anecdote or soften ("a common failure", "difficult to debug").

**Slang filler / idiom**
- "the instance someone edits one copy" — "the moment someone edits one copy" is fine, but "the moment someone" appears twice (Guideline 1 and the "new fact table" hypothetical). Vary.
- "tricks in the role expression" — fine, but "tricks" next to "just in case" in the same list reads as listicle filler. Consider: "**`ISFILTERED` / `HASONEFILTER` in role expressions.** Their result depends on query shape…"

**Definitional repetition**
- FAQ Q1 answer restates Guideline 1 nearly verbatim — the FAQ is padding. Either sharpen the FAQ answers into edge cases not covered above (see §3) or drop the FAQ entirely and let the H2s carry it.

---

## 2. Topic fit

**Long-tail rankability: moderate-good.** "Power BI RLS guidelines", "row level security best practices power bi", "power bi rls maintainable roles" are real, low-to-mid competition long-tails, and the article targets the *operations* intent (maintenance, governance) rather than the saturated how-to intent ("what is RLS in Power BI"). That's the right avoidance play. The `difficulty: Advanced` tag and the anti-pattern section match that intent.

**Serving the "1k real organic UV/day" goal: weak-to-fair as written.**
- No high-volume head term is captured (natural: "Power BI RLS", "Row-Level Security in Power BI"). The current title ranks for almost nothing on its own and depends entirely on being the best answer to a low-volume operational query.
- `tags: ["row", "bing-keyword"]` is a dead placeholder — "bing-keyword" is not a tag, it's a leftover from the template. `"row"` is not a keyword either. **Fix: `tags: ["rls", "row-level-security", "data-modeling"]`.**
- The article is one of three sibling pages on the same entity (bidirectional, filter-context, and this), but there is **no link out to a "Row-Level Security in Power BI tutorial"** — no such tutorial slug exists in the real list. This article is therefore operating without a pillar, and no page links *in* to it from the real internal set provided. That directly costs organic discovery. **Either add a canonical RLS tutorial slug and link this article from it, or treat this page as the pillar and expand head-term coverage.**

**Better angle if UV is the priority:** split or re-scope — keep this as the "guidelines" page, but add a short "RLS in Power BI: the 5-minute build" section near the top with the minimal Role → Table filter → View as role steps, so the page can rank for the head term while the guidelines carry the long-tail. That single addition is the highest-leverage change for the organic goal.

---

## 3. Errors

**Frontmatter**
- `tags: ["row", "bing-keyword"]` — placeholder; "bing-keyword" is a broken generated tag. See §2.
- `description` truncated mid-sentence. (Truncated in the review payload — a real bug if it exists in the file.)
- `pubDate: 2026-12-24` is in the **future**. Confirm this is intentional (scheduled) and not a typo for 2025.
- `author: Mireia` — no author identity/slug; if the site uses author objects this will break or render "undefined". `featured: false` and `draft: false` are fine.
- No `canonical` / `pillar` / `related` fields — check the schema; if the site supports `relatedSlugs`, the manual "Related Reading" block should live there instead of in body markdown.

**Technical errors**
- **`USERPRINCIPALNAME()` vs `USERNAME()` sentence is wrong for Power BI Report Server.** It says "In a Power BI Report Server deployment or for on-premises Analysis Services, you use `USERNAME()`". Correct: `USERPRINCIPALNAME()` is supported in Power BI Report Server (2020+) with integrated auth, and `USERNAME()` is the fallback for **Analysis Services / SSRS / on-prem AS and some unauthenticated/direct query scenarios**. Rewrite: "`USERPRINCIPALNAME()` is the default for the Service and Fabric, and works on recent Power BI Report Server builds; use `USERNAME()` on Analysis Services and other on-prem scenarios where it isn't supported. Normalise the domain prefix in Power Query."
- **Rule 5 checklist item 3 is factually overstated** in the RLS context: "an empty `IN` list must filter to blank, not be ignored." In a *table filter* an empty `IN` list returns **no rows** (correct), but the phrasing confuses *table filter* semantics with *measure/filter-context* semantics, where an empty `VALUES()` in `CALCULATE` is treated differently across query shapes. Rewrite to be specific: "A user with no mapping row receives no rows from the secured dimension, and therefore no facts. Verify this explicitly — a missing mapping is not a 'see everything' default."
- **Guideline 3 says "related many-to-many in both directions where needed"** — that conflicts with Guideline 1's insistence on single-direction propagation and with the article's own RLS-with-bidirectional warning. It needs a one-line reason: a bridge requires bidirectional cross-filter between `SecurityUsers → BridgeRegion → DimRegion`, and this is the narrow, sanctioned exception because the bridge is the security boundary. As written a reviewer will read "where needed" as licence to enable bidirectional filtering broadly.
- **`LOOKUPVALUE` in a role filter** (Guideline 2, first sentence) is the least performant option and contradicts Guideline 3's own "don't call per-query functions inside the role predicate" advice. Drop `LOOKUPVALUE` from the mention; the `IN CALCULATETABLE ( VALUES(...) )` pattern is the right one and is the one shown in the code.
- **Guideline 2 DAX block is fine but missing the `--` nuance**: `CALCULATETABLE ( VALUES ( SecurityUsers[Region] ), … )` inside a role filter is standard, but if `SecurityUsers[Region]` can be blank/unknown it will let blank members through. Add a `, NOT ISBLANK ( SecurityUsers[Region] )` or `REMOVEFILTERS` note.
- **Guideline 4 measure claim is imprecise**: "Measures respect role filters automatically because role filters are applied as filter context." Correct in substance, but the more precise and defensible phrasing is that RLS is applied as a **table filter on the model**, so measures evaluated over the secured table inherit it unless `CALCULATE`/`ALL`/`REMOVEFILTERS` strips it. Rewrite to that.
- **FAQ: "What is the correct setup for DirectQuery models?"** — the answer is misleading. RLS in DirectQuery is evaluated in the source query *in most cases*, but composite models / dual storage and some aggregations change where it runs, and a Power Query computed column on the secured table breaks source-side evaluation. Add: "It is not evaluated on a Power Query-computed column at the source; keep the secured column native." (Currently only implied by "less efficient shape".)
- **Power Query example**: `Excel.Workbook(..., null, true)` is fine, but `Table.TransformColumns` returns a `type text`-coerced column *and* the subsequent `Table.TransformColumnTypes(Clean, {{"UserUPN", type text}, …})` coerces the same columns again — redundant. Drop the second step.
- **SQLBI link** `https://www.sqlbi.com/articles/row-level-security-in-power-bi/` — verify this URL; it is a frequent AI-inserted citation. Confirm it resolves before publish rather than trusting it.
- **Microsoft docs link** `.../service-admin-rls` — verify current path (Microsoft has moved these under `/power-bi/enterprise/`). `.../dax/calculate-function-dax` is a valid doc path but check the trailing segment (`calculate-function-dax` is correct).

**Internal links — all verified against the provided slug list**
Linked in body: `/tutorials/bidirectional-filtering-guide/` ✓, `/tutorials/filter-context-row-context-explained/` ✓, `/tutorials/directquery-vs-import-mode/` ✓. Related Reading: `/tutorials/bidirectional-filtering-guide/` ✓, `/tutorials/data-modeling-star-schema/` ✓, `/tutorials/filter-context-row-context-explained/` ✓, `/tutorials/calculate-function/` ✓, `/tutorials/dax-variables-guide/` ✓, `/tutorials/directquery-vs-import-mode/` ✓, `/tutorials/dax-troubleshooting-guide/` ✓. **No broken or imaginary slugs.** However, 3 of the 7 Related Reading links duplicate body links — cut those as noted in §1.

**FAQ / format**
- FAQ questions Q1 and Q2 are redundant with Guideline 1 and Guideline 2. Replace with questions the body does *not* answer, e.g. "Does RLS break with Power BI incremental refresh?", "Can RLS filter a measure value rather than a row?" (no — and why), "Do I need RLS on calculated tables?"
- All five FAQ answers are plain paragraphs; no `### Q:`/`A:` inconsistency, but there is no FAQ JSON-LD frontmatter field (if the site emits schema from frontmatter, this is a missed rich-result surface). Check the schema.
- Table has no caption/heading beyond "Two consequences to plan for:" — add a proper `### Consequences and mitigations` H3 so it isn't orphaned.
- Code blocks have no inline language marker on the Power Query block (` ```powerquery ` should be supported — confirm the remark plugin, otherwise ` ```powerquery ` renders raw).
- The DAX block's `--` comment line uses an em-dash-free ASCII comment, good; but the comment `-- Role: RegionUsers, filter on DimRegion` is followed by an unescaped `--` in the second comment? No, fine. Check the `--` inside prose is not rendered as a code token across the page (there's one in "`--` comments" — none present).

---

VERDICT: PUBLISH-AFTER-FIX