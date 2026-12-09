---
title: "DAX Query Basics in Power BI: EVALUATE, SUMMARIZE and WHERE"
description: "A DAX query in Power BI is a statement that starts with `EVALUATE` and returns a table, and `EVALUATE` is the only statement that can begin a query"
pubDate: 2026-12-09
category: dax
tags: ["dax", "bing-keyword"]
difficulty: Intermediate
author: Mireia
featured: false
draft: false
---

A DAX query in Power BI is a statement that starts with `EVALUATE` and returns a table, and `EVALUATE` is the only statement that can begin a query in DAX Studio or the DAX query view. You write `EVALUATE <table expression>` to inspect model data directly, then narrow the result with `SUMMARIZE` and filter it with `WHERE` (or `FILTER`) to answer a specific question without building a visual.

This article covers the syntax you need before you open DAX Studio: how `EVALUATE` resolves a table, how `SUMMARIZE` groups columns and adds aggregates, how `WHERE` differs from `FILTER`, and the mistakes that produce errors on the first run.

## The shape of a DAX query

Every DAX query returns a single table. The grammar is short:

- A query must contain exactly one `EVALUATE` statement that specifies the result table.
- Optional `ORDER BY`, `START AT`, and `DEFINE` clauses wrap around it.
- The table expression inside `EVALUATE` is any valid DAX table expression: a table name, `SUMMARIZE`, `FILTER`, `CALCULATETABLE`, `TOPN`, `DISTINCT`, and so on.

The simplest valid query is a bare table reference:

```dax
EVALUATE
Sales
```

That returns every row of the `Sales` table with every column. It is useful for a sanity check but rarely for analysis, because there is no aggregation and no column selection. The moment you want summary rows, you reach for `SUMMARIZE`.

## SUMMARIZE: group by columns, then extend

`SUMMARIZE` builds a table of distinct combinations of the grouping columns you list. The signature is:

```dax
SUMMARIZE(<table>, <groupBy_columnName>[, <groupBy_columnName>]...[, <name>, <expression>]...)
```

Grouping columns can come from the base table or from tables on the "one" side of a relationship when the first argument is a base table. The name/expression pairs at the end add computed columns evaluated in the row context of each group.

```dax
EVALUATE
SUMMARIZE(
    Sales,
    'Product'[Category],
    'Product'[Subcategory],
    "Total Sales", SUM(Sales[SalesAmount]),
    "Order Count", COUNTROWS(Sales)
)
```

Each row of the output is one distinct Category/Subcategory pair, with the sum of `SalesAmount` and a row count for that pair. Two details matter here:

1. The aggregate expressions are evaluated in the context of each group, so `SUM(Sales[SalesAmount])` automatically restricts to rows matching that group. This is **not** the same as a measure evaluated with `CALCULATE`, and it ignores filter context from the report.
2. Referencing a measure as an extension column (for example `"Total", [Total Sales]`) works, but the measure is evaluated with the filter context in effect for the group when `SUMMARIZE` iterates. Wrap the whole query in `CALCULATETABLE` if you need to fix context.

Microsoft's reference documents this extended-column behavior on the [`SUMMARIZE` page](https://learn.microsoft.com/en-us/dax/summarize-function-dax). The related function `SUMMARIZECOLUMNS` is usually a better choice for query-level aggregations because it handles filter context and auto-exists more predictably, and it is what Power BI itself generates when it queries the model.

## WHERE vs FILTER

Here is the part that trips people up. `WHERE` is not a DAX function in the data model; it is a query clause that only exists inside an `EVALUATE` statement. You write:

```dax
EVALUATE
SUMMARIZE(
    Sales,
    'Product'[Category],
    "Total Sales", SUM(Sales[SalesAmount])
)
WHERE 'Product'[Category] IN { "Bikes", "Clothing" }
```

The `WHERE` clause filters the *result table* of `EVALUATE`. It supports a limited set of operators: comparison operators, `IN`, `NOT`, and boolean combinations with `&&` and `||`. It does **not** support arbitrary DAX expressions, measure references, or `CALCULATE`. That is the key distinction: `WHERE` filters rows after `EVALUATE` produces them; `FILTER` is a function that receives a table and a predicate and returns a filtered table, and it can use any DAX that evaluates to TRUE/FALSE.

```dax
EVALUATE
FILTER(
    SUMMARIZE(
        Sales,
        'Product'[Category],
        "Total Sales", SUM(Sales[SalesAmount])
    ),
    [Total Sales] > 100000
)
```

Because `FILTER` is a real function, it can reference the extension column `[Total Sales]` you just defined. `WHERE` cannot; it only sees columns on the output table, and extension columns from `SUMMARIZE` are technically visible to it, but not measure references or complex predicates. When in doubt, prefer `FILTER` for complex logic and reserve `WHERE` for simple column-value tests on the output.

## Ordering and DEFINE

`ORDER BY` sorts the final result and differs from SQL in two ways: you sort by column name or by the position of a column expression, and you can suppress ties:

```dax
EVALUATE
SUMMARIZE(
    Sales,
    'Product'[Category],
    "Total Sales", SUM(Sales[SalesAmount])
)
ORDER BY [Total Sales] DESC
```

The `DEFINE` clause lets you declare measures and variables that only live for the duration of the query. This is how you test a measure before committing it to the model:

```dax
DEFINE
    MEASURE Sales[Sales YoY %] =
        VAR CurrentSales = SUM(Sales[SalesAmount])
        VAR PriorSales =
            CALCULATE(
                SUM(Sales[SalesAmount]),
                SAMEPERIODLASTYEAR('Date'[Date])
            )
        RETURN DIVIDE(CurrentSales - PriorSales, PriorSales)

EVALUATE
SUMMARIZE(
    'Date',
    'Date'[Year],
    "YoY %", [Sales YoY %]
)
```

`DEFINE MEASURE` and `DEFINE VAR` are evaluated inside the query's filter context, so `[Sales YoY %]` behaves exactly as it would in a report when iterated over each year.

## A worked query and common errors

The following query pulls category-level sales for the last two years, filters to categories above a threshold, and sorts descending. Run it in DAX Studio against the model you have open:

```dax
DEFINE
    VAR MinThreshold = 50000

EVALUATE
FILTER(
    SUMMARIZECOLUMNS(
        'Product'[Category],
        'Date'[Year],
        FILTER(ALL('Date'[Year]), 'Date'[Year] >= YEAR(TODAY()) - 1),
        "Total Sales", SUM(Sales[SalesAmount])
    ),
    [Total Sales] > MinThreshold
)
ORDER BY [Total Sales] DESC
```

Common errors you will meet:

| Error | Cause | Fix |
|---|---|---|
| "The syntax for 'WHERE' is incorrect" | `WHERE` used without an `EVALUATE` prefix or outside a query | `WHERE` only appears as a top-level query clause |
| "Cannot find table" | Using a column name without the table prefix | Use `'Table'[Column]` |
| "The name 'X' is not a valid table" | Referencing a table that is not in the model | Confirm with the model pane; calculated tables are visible |
| "Query contains no DEFINE" | `DEFINE` used with no statement | Every `DEFINE` block must end with an `EVALUATE` |
| Column not found by name when used in `FILTER` | Extension column scoped to its `SUMMARIZE` | Move `FILTER` outside or rename via `SELECTCOLUMNS` |

A useful habit is to test a measure with `DEFINE MEASURE` first, confirm the output row by row, then migrate the same textual expression into the model. It avoids the model refresh cycle and the measure editor round trip.

To go further, `SUMMARIZECOLUMNS` combined with `CALCULATETABLE` mirrors what the Power BI engine sends, and studying those queries in a performance trace is the best way to understand filter-context behaviour in production. The [DAX Studio getting-started guide](/tutorials/dax-studio-getting-started/) shows how to open a trace against your own model.

## FAQ

### Q: Does `WHERE` still work in Power BI Desktop's DAX query view?

Yes. The DAX query view introduced in Power BI Desktop accepts `EVALUATE`, `DEFINE`, `ORDER BY`, and `WHERE` using the same grammar as DAX Studio. The underlying engine is the same, so any query that runs in one runs in the other. The editor surface is different; the syntax rules are identical, and `WHERE` remains a query-level clause, not a function you can nest.

### Q: Why do I get "Cannot find table" when the table exists?

The most common cause is a missing quotation mark around a table name that contains a space or special character. Table names in DAX must be wrapped in single quotes when they are not simple identifiers, and column names in brackets. `Sales [Sales Amount]` with a space between table and column is invalid; write `Sales[Sales Amount]`. A second cause is referencing a table that only exists in a different model file.

### Q: Is SUMMARIZE still recommended, or should I use SUMMARIZECOLUMNS?

For ad-hoc queries against a semantic model, `SUMMARIZECOLUMNS` is the modern function and matches what the engine sends. `SUMMARIZE` is still valid and appears inside many measures, but for new query work, and especially when adding a filter with `FILTER`, prefer `SUMMARIZECOLUMNS`. Microsoft's documentation notes `SUMMARIZE` can produce unexpected results when extension expressions depend on relationships, so test carefully.

### Q: How do I filter by a measure without wrapping in FILTER?

You cannot filter by a measure with `WHERE`, because measures are not columns on the result table. You have to wrap the table expression in `FILTER` and reference the measure by its bracket name, and the measure's own filter context applies per row. If the measure returns BLANK for a row, `FILTER` drops it silently, which can hide rows you expected — add an `ISBLANK` check or `COALESCE` if that matters.

## Related Reading

- [DAX Studio Getting Started](/tutorials/dax-studio-getting-started/)
- [DAX Basics](/tutorials/dax-basics/)
- [The CALCULATE Function](/tutorials/calculate-function/)
- [Filter Context and Row Context Explained](/tutorials/filter-context-row-context-explained/)
- [DAX Variables Guide](/tutorials/dax-variables-guide/)
- [Measure vs Calculated Column](/tutorials/measure-vs-calculated-column/)
- [DAX Optimization Techniques](/tutorials/dax-optimization-techniques/)
- [DAX Troubleshooting Guide](/tutorials/dax-troubleshooting-guide/)
