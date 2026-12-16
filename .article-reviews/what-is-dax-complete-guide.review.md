# Review: what-is-dax-complete-guide

# Editorial Review — `what-is-dax-complete-guide`

## 1. AI-isms

The prose is generally competent and low on filler, but there are several tells worth cutting.

| Location | Problem | Rewrite |
|---|---|---|
| Opening paragraph | "go beyond what the raw data already contains" — abstract, could be any BI language | "…create the calculations your raw tables don't contain." |
| "Three places DAX appears" | Table lists **four** rows — the sentence and the table contradict each other (see Errors) | Fix count, and lead with "DAX lives in four object types:" |
| "Those are business calculations, and they have to be defined somewhere. That somewhere is DAX." | Two-sentence dramatic beat, classic LLM rhythm | "Those are business calculations, and DAX is where you define them." |
| "This distinction is the single most common source of confusion for new DAX writers, and it is worth reading up on separately" | Unverifiable superlative + throat-clearing | "This distinction trips up most new DAX writers. See [measure vs calculated column](…)." |
| "The important consequence:" | Mechanical transition | Drop it; start the sentence with the consequence. |
| "a long-form explanation … that is worth reading once you have written a few measures" | Vague hedge | "SQLBI's [filter vs row context explainer](…) is the canonical deep dive." |
| "There is overlap — you can write a calculated column in DAX that strips a prefix, or in Power Query." | Em-dash aside, mid-sentence | "There is overlap: you can strip a prefix in either." |
| "If you are brand new, build these five objects in order and you will have exercised the language properly" | "properly" is filler; "exercised the language" is odd idiom | "New to DAX? Build these five objects in order — they cover the core patterns." |
| "You will hit a wall quickly" | Cliché but harmless; keep | — |
| "gives the user something true" | Slightly precious | "blank often reflects reality; forcing zero can misrepresent it." |
| `tags: ["what", "bing-keyword"]` | `bing-keyword` is an internal placeholder leaking into published frontmatter | Replace with real tags: `["dax", "power-bi", "beginner", "formula-language"]` |

No em-dash abuse beyond the one noted; no "In today's fast-paced world" openers; no "Let's dive in."

## 2. Topic fit

**Rankability — concern.** "what is dax" is *not* a long-tail query. It is a head term dominated by Microsoft Learn, SQLBI, and enterprise vendors. A new post with this title will not rank and will not accumulate organic UV. The `<title>` doubles down on the head term.

**Alignment with the "1k real organic UV/day" goal — weak.** Head-term "what is X" pages in a mature niche convert poorly and are effectively unrankable at domain level. This article is a good *internal hub* but a bad *acquisition page*.

**Better angle.** Keep the URL and the reference value, but re-target the title/H1/meta at the long tail this article actually serves:

- `What Is DAX in Power BI? Beginner's Guide to Measures, Columns & Filter Context` — still head-adjacent.
- Stronger: **"DAX for Beginners: When to Write a Measure vs a Calculated Column in Power BI"** — a real long-tail query with intent, and the article is already 70% that content.

The date table and "first four formulas" sections are the most rankable material here and are buried mid-page. Consider promoting "Your first five DAX formulas" into the H1/H2 hierarchy, or splitting the date-table recipe into its own post (see link gap below).

## 3. Errors

**Frontmatter**
- `description` is truncated mid-sentence: "…calculated tables that go". It ends at "go". Must be completed; also confirm length (currently ~150 chars, fine if finished).
- `tags` contains placeholder `"bing-keyword"`. Remove.
- `pubDate: 2026-12-16` is in the future relative to typical publish cadence — confirm intentional.

**Factual / structural**
- **Count mismatch:** "There are three places DAX appears in a Power BI Desktop file:" followed by a four-row table (What-if parameter is the fourth). Either say four and drop "What-if parameter" into prose (it is arguably a calculated table + measure pair, not a first-class object), or say "four."
- **"four formulas" heading vs six steps:** Section is titled "Your first four formulas, step by step" but contains Steps 1–6, of which four produce formulas and two produce objects. Retitle "Your first calculations, step by step" or renumber.
- "A column cannot aggregate the table it is being computed row by row from — the result would be circular or nonsensical." This is inaccurate as stated: a calculated column referencing columns of the *same table* is perfectly valid (row context); what's invalid is a column referencing a *measure* that aggregates the same table. Rewrite to state the actual rule — the FAQ answer to "circular dependency" in this same article states it correctly, so at minimum make the two consistent.
- DAX code blocks use `--` for comments. Valid in DAX, but most readers use `//`; not an error, no action needed.
- `'Date'` single-quote guidance: the stated reason ("a table name starts with or contains reserved-looking words") is loose — `Date` is quoted because it collides with the `DATE()` function. Tighten.
- `CALCULATE ( [Total Sales], 'Date'[Year] = 2024 )` — passing a bare Boolean as a filter argument is valid only as a table-filter shorthand and works, but readers copying it need the date table marked and related. You do say that later; consider a one-line forward reference.
- `SWITCH ( TRUE (), … )` note is correct. Good.
- `ADDCOLUMNS ( CALENDAR (…) , "Year", YEAR ( [Date] ) )` — correct.
- "DIVIDE protects against division by zero" — accurate (returns BLANK/alt result), fine.
- FAQ mentions `COALESCE` — available in Power BI since 2020, fine.

**Broken / phantom links**
All internal links in the body, FAQ, and Related Reading resolve against the supplied slug list:
`/tutorials/measure-vs-calculated-column/`, `/tutorials/calculate-function/`, `/tutorials/dax-variables-guide/`, `/tutorials/dax-switch-function/`, `/tutorials/dax-basics/`, `/tutorials/dax-time-intelligence-ytd-qtd-mtd/`, `/tutorials/dax-circular-dependency-fix/`, `/tutorials/filter-context-row-context-explained/`, `/tutorials/dax-rankx-function/`, `/tutorials/dax-troubleshooting-guide/`. **No broken links.**

**Link gaps (real slugs exist, article doesn't use them):**
- The date table section is the article's weakest link — and `/tutorials/data-modeling-star-schema/` exists. Add it.
- `/tutorials/dax-earlier-function/` and `/tutorials/dax-optimization-techniques/` are natural follow-ons from the variables/RETURN performance claim.
- `/tutorials/dax-troubleshooting-guide/` is in Related Reading but not linked from the circular-dependency FAQ answer inline — the FAQ links `dax-circular-dependency-fix/` correctly; fine as is.

**Related Reading list** has 10 items, heavily overlapping with inline links (dax-basics, measure-vs-calculated-column, calculate-function, variables, time intelligence, switch, rankx, circular dependency all appear twice). Trim to 4–5, and swap in the unused slugs above to reduce duplication and add topical breadth.

**FAQ** — six questions, good coverage. "Is DAX the same as Excel formulas?" and "Can I do DAX in Excel?" are near-duplicates; merge. No FAQ schema markers in the frontmatter — if the site emits FAQPage JSON-LD, confirm it is generated from this section.

**Minor**
- Table column "Stored in the model: Yes — definition only, no stored values" for measures — "Stored: Yes" then "no stored values" reads as a contradiction at a glance. Change to "Definition only."
- The "realistic starting checklist" is good but ends abruptly; one sentence on *why* the order matters would help.

---

**VERDICT: PUBLISH-AFTER-FIX** — kill the placeholder tag, finish the truncated description, resolve the three-count/four-row and "four formulas/six steps" mismatches, fix the calculated-column-cannot-aggregate claim, and retarget the title toward the long-tail "measure vs calculated column" angle; all links verified, content quality is otherwise solid.