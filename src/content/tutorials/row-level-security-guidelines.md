---
title: "Power BI RLS Guidelines: Rules That Keep Roles Maintainable"
description: "Row-level security guidelines are the rules you set for yourself before writing a single DAX filter: keep security logic in one place, put it in the"
pubDate: 2026-12-24
category: data-modeling
tags: ["row", "bing-keyword"]
difficulty: Advanced
author: Mireia
featured: false
draft: false
---

Row-level security guidelines are the rules you set for yourself before writing a single DAX filter: keep security logic in one place, put it in the model rather than in reports, and design the filter expressions so they stay readable after the tenth business unit is added. This article covers the conventions that make RLS roles survive handover, audits and schema changes.

## Why RLS maintenance fails

Row-level security is easy to demonstrate and hard to operate. A role that works for two regions becomes a liability when there are forty, when the region column is renamed, or when a new fact table is added and nobody remembers to secure it. Most RLS incidents are not filter-logic bugs; they are structure bugs — duplicated role definitions, filters sprinkled across a dozen tables, and a security table that nobody treats as part of the model contract.

The guidelines below are organized around four ideas: one source of truth for who sees what, filters that flow with the model's existing grain, explicit handling of the many-to-many cases, and testing that is repeatable.

## Guideline 1: Secure one table, not every table

Define the role filter on a single dimension table and let the model's relationships propagate it. If your star schema already directs dimension filters toward the facts, one RLS predicate on `DimRegion` restricts every fact table that relates to it. Repeating the predicate on `FactSales`, `FactBudget` and `FactForecast` triples the maintenance surface and creates drift the moment someone edits one copy.

This depends on filter direction. Single-direction relationships from dimension to fact are exactly what you want here; see the [bidirectional filtering guide](/tutorials/bidirectional-filtering-guide/) for the cases where enabling cross-filtering reverses the flow and breaks the assumption. If you must secure a fact table directly, document why in the role description.

Two consequences to plan for:

| Situation | Effect | Mitigation |
|---|---|---|
| New fact table added later | Unsecured automatically | Checklist step: confirm it relates to the secured dimension |
| Snowflaked dimension | Filter stops at the intermediate table unless direction allows | Flatten the snowflake or add a relationship with correct direction |
| Fact table with no region column | Cannot be filtered by propagation | Use a bridge table (Guideline 3) |

## Guideline 2: Drive membership from a mapping table, never from the role editor

Hard-coding user principal names inside a role's DAX is the fastest route to an unmaintainable model. Every new starter becomes a model edit, and every leaver becomes a security bug.

Use a dedicated security table — typically `SecurityUsers` with columns `UserUPN` and `Region` — and filter the dimension with `LOOKUPVALUE` or a relationship. The classic single-column pattern relies on `USERPRINCIPALNAME()`, which the [Microsoft documentation on RLS](https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-rls) recommends for cloud models, and returns the email address of the signed-in user.

```dax
-- Role: RegionUsers, filter on DimRegion
[Region] IN
CALCULATETABLE (
    VALUES ( SecurityUsers[Region] ),
    SecurityUsers[UserUPN] = USERPRINCIPALNAME ()
)
```

`USERPRINCIPALNAME()` works for Power BI Service and Fabric. In a Power BI Report Server deployment or for on-premises Analysis Services, you use `USERNAME()`, and if the identity is a Windows domain account you may need to strip the domain prefix before matching. Because of that, store the identity column already normalized rather than transforming it inside the role expression.

Two maintenance rules follow. First, keep the security table in the same model as the dimensions and never in a separate report. Second, do the case normalization once, in Power Query, because `USERPRINCIPALNAME()` returns a case-insensitive match on the UPN but downstream string comparisons are not always forgiving:

```powerquery
let
    Source = Excel.Workbook(File.Contents("C:\Security\SecurityUsers.xlsx"), null, true),
    Sheet = Source{[Item="Users",Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Clean = Table.TransformColumns(
        Promoted,
        {
            {"UserUPN", each Text.Lower(Text.Trim(_)), type text},
            {"Region",  each Text.Upper(Text.Trim(_)), type text}
        }
    ),
    Typed = Table.TransformColumnTypes(Clean, {{"UserUPN", type text}, {"Region", type text}})
in
    Typed
```

## Guideline 3: Handle many-to-many with a bridge, not with nested VALUES

When one user maps to several regions and a fact row can belong to several regions, a direct filter on the dimension over-filters or under-filters depending on relationship cardinality. The maintainable answer is a bridge table that sits between the security table and the dimension, related many-to-many in both directions where needed.

```dax
-- Role: MultiRegion, filter on the bridge table
BridgeRegion[Region] IN
CALCULATETABLE (
    VALUES ( SecurityUsers[Region] ),
    SecurityUsers[UserUPN] = USERPRINCIPALNAME ()
)
```

Keep the bridge table keyed on the same values as the dimension key (text codes are far easier to audit than surrogate integers). Do not attempt to encode the many-to-many logic inside the role predicate with `CONTAINS` or nested `FILTER ( ALL ( ... ) )` calls: the predicate runs per query, becomes unindexable, and is nearly impossible to debug. If you need a refresher on how filter context interacts with row context here, [filter context and row context explained](/tutorials/filter-context-row-context-explained/) covers the mechanics; the same reasoning underlies the pattern in SQLBI's treatment of [RLS with many-to-many relationships](https://www.sqlbi.com/articles/row-level-security-in-power-bi/).

## Guideline 4: Model dynamic roles, don't duplicate them

If a regional manager should see their region plus a comparison against the total, you do not need a separate role per region. Use one role with a dynamic `PATHCONTAINS` filter on an organization hierarchy, or a "manager" column in the security table that feeds the same predicate. The rule: the number of roles should reflect structural access types (employee, manager, admin), not the number of organizational units.

Similarly, `RLS` should never be combined with a `FILTER` on a measure used in a visual's total row. Measures respect role filters automatically because role filters are applied as filter context. If a measure ignores RLS, the cause is almost always a `CALCULATE` that removes the filter with `ALL` or `REMOVEFILTERS` on the secured column; the [CALCULATE reference](https://learn.microsoft.com/en-us/dax/calculate-function-dax) documents that behavior precisely and is the fastest way to convince a reviewer that the measure, not the role, is at fault.

## Guideline 5: Document and test the role contract

Treat the security layer like a public API. That means a short written contract: which table each role filters, which identity column it uses, what the expected behavior is for a user with no mapping, and who owns the security table. Add the following to your release checklist:

1. Every fact table is reachable from a secured dimension along single-direction relationships.
2. The security table has unique `UserUPN` values; duplicates silently broaden access.
3. Users with no mapping see no data, not all data — verify this explicitly, because an empty `IN` list must filter to blank, not be ignored.
4. Test as a real user via "View as role" in Power BI Desktop and again in the Service, since the Service applies `USERPRINCIPALNAME()` while Desktop may use a different identity.
5. Confirm no report-level visual uses a measure that calls `REMOVEFILTERS` on a secured column.

Store the security mapping in a source you control (SharePoint list, SQL table, or governed Excel file) rather than in a report-level table edited by hand. If the mapping arrives through a dataflow or another Power BI semantic model, call that dependency out in the contract so the refresh order is understood.

## Anti-patterns worth naming

- **One role per region.** Guarantees drift and a 40-role model nobody can review.
- **Securing every table "just in case".** Doubles the chance of a filter that contradicts another filter.
- **Testing only with an admin account.** Admins bypass RLS, so a broken role passes silently.
- **Using `ISFILTERED` or `HASONEFILTER` tricks in the role expression.** They depend on query shape and produce results that change with how a visual is built.
- **Leaving the security table in the report layer with a direct import and no refresh owner.** Stale security mappings are the most common audit finding.

## FAQ

### Q: Should I apply RLS on the fact table or the dimension table?

On the dimension table, and let the model's single-direction relationships carry the filter to the facts. That way a new fact table is secured the moment it is related to the same dimension, and you have one expression to maintain instead of one per table.

### Q: Does RLS work if the user's UPN differs from their Power BI sign-in?

`USERPRINCIPALNAME()` returns the identity used to authenticate to the Power BI Service, which is the UPN or email of that account. If your mapping table stores a different identifier, normalize both sides or switch the mapping to whatever value the service actually returns — test with "View as role" and with a real sign-in before shipping.

### Q: Why does a user see no data at all after I add them to a role?

Either their UPN has no match in the security table (trailing spaces, case differences, or a proxy address instead of the UPN), or the filter expression evaluates to an empty set. Confirm the match in a calculated table or a quick `CALCULATE` against `SecurityUsers` while impersonating the user.

### Q: Can I combine RLS with object-level security?

Yes. RLS restricts rows, object-level security restricts which columns and tables are visible. Keep them separate: OLS goes in the role definition on the model objects, RLS goes in the role's table filter. Do not try to simulate OLS with a filter expression.

### Q: What is the correct setup for DirectQuery models?

RLS is passed to the source as a filter on the generated query, so the same guidelines apply, with one addition: verify that the secured column is a native source column and not the result of a Power Query expression, since that can force the source query into a less efficient shape. Benchmarks in the [DirectQuery vs Import comparison](/tutorials/directquery-vs-import-mode/) are a useful starting point for measuring the cost.

## Related Reading

- [Bidirectional Filtering Guide](/tutorials/bidirectional-filtering-guide/)
- [Data Modeling: Star Schema](/tutorials/data-modeling-star-schema/)
- [Filter Context and Row Context Explained](/tutorials/filter-context-row-context-explained/)
- [CALCULATE Function](/tutorials/calculate-function/)
- [DAX Variables Guide](/tutorials/dax-variables-guide/)
- [DirectQuery vs Import Mode](/tutorials/directquery-vs-import-mode/)
- [DAX Troubleshooting Guide](/tutorials/dax-troubleshooting-guide/)
