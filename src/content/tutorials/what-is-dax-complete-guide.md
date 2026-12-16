---
title: "What Is DAX in Power BI? Formula Language Explained"
description: "DAX (Data Analysis Expressions) is the formula language you use inside Power BI to create calculated columns, measures, and calculated tables that go"
pubDate: 2026-12-16
category: dax
tags: ["what", "bing-keyword"]
difficulty: Beginner
author: Mireia
featured: false
draft: false
---

DAX (Data Analysis Expressions) is the formula language you use inside Power BI to create calculated columns, measures, and calculated tables that go beyond what the raw data already contains. If you have written an Excel formula such as `=SUM(B2:B10)` or `=IF(C2>100,"High","Low")`, you already know most of the syntax rules DAX follows — the difference is that DAX reads a whole column or table at once, and it evaluates against filter context rather than a single cell.

This article explains what DAX is, where it lives in Power BI, how its evaluation model differs from Excel, and how to write your first useful formulas without falling into the usual beginner traps.

## Why Power BI needs its own language

Power BI Desktop connects to a data model: tables of columns, joined by relationships. That model stores raw values. It does not store "profit margin" or "year-to-date sales" or "rank of this product in its category" — those are business calculations, and they have to be defined somewhere.

That somewhere is DAX. The language was designed at Microsoft for tabular models (originally Power Pivot in Excel, then Analysis Services Tabular, then Power BI), and it works in all three. Its job is to let you define calculations over a relational model that respond dynamically to whatever the user has filtered or sliced.

There are three places DAX appears in a Power BI Desktop file:

| Object type | Created from | Stored in the model | Evaluates |
|---|---|---|---|
| Calculated column | Table tools > New column | Yes — materialised row by row | Row context at refresh time |
| Measure | Home > New measure | Yes — definition only, no stored values | Filter context, at query time |
| Calculated table | Home > New table | Yes — materialised | Model-level, at refresh time |
| What-if parameter | Modeling > New parameter | Generates a calculated table + measure | As above |

## The three object types, and which one you actually want

Beginners tend to reach for calculated columns because that is what Excel taught them. In Power BI, measures are usually the correct answer.

**A measure** has no storage cost and no row-by-row evaluation. It is a formula that is computed each time a visual requests a value, using whatever slices and page-level filters are active. If you want a "Total Sales" number that changes when you click a product category, that is a measure.

**A calculated column** is evaluated once, during refresh, for every row in the table. Its result is stored. This is the right tool when you need a column that can be placed on an axis, used in a slicer, or joined to another table — for example, extracting the year from an order date so you can group by it.

**A calculated table** produces a whole new table in the model. This is how date tables are often created, and how parameter tables are generated.

The practical rule: if you are writing an aggregation (`SUM`, `COUNT`, `AVERAGE`, `DISTINCTCOUNT`), it is a measure, not a column. A column cannot aggregate the table it is being computed row by row from — the result would be circular or nonsensical. This distinction is the single most common source of confusion for new DAX writers, and it is worth reading up on separately: [measure vs calculated column](/tutorials/measure-vs-calculated-column/).

## Filter context vs row context

DAX has two evaluation concepts that behave completely differently, and every "why is my number wrong" question traces back to one of them.

**Row context** exists when the engine is iterating a table row by row. Inside a calculated column, there is always an implicit row context: `[UnitPrice]` in column on the Sales table refers to the current row's value. Iterators like `SUMX` and `FILTER` also create row context for the rows they process.

**Filter context** exists when the engine is narrowing a table down before aggregating. A visual putting Product[Category] on the axis creates a filter on the Sales table, and every measure in that visual is evaluated with that filter applied. Slicers and page filters do the same thing.

The important consequence: a measure written as `SUM(Sales[Amount])` is evaluated *within* whatever filter context exists. It does not see row context unless you give it one. To combine the two — evaluating a measure inside a row-by-row iteration — you use [CALCULATE](/tutorials/calculate-function/), which can convert row context into filter context.

```dax
-- Measure that sums a per-row expression, not just a stored column
Total Extended Price =
SUMX (
    Sales,
    Sales[Quantity] * Sales[UnitPrice]
)
```

```dax
-- Measure that applies a filter, evaluated per product category
Sales % of All Products =
DIVIDE (
    [Total Sales],
    CALCULATE (
        [Total Sales],
        ALL ( Product[Category] )
    )
)
```

The second example is the classic "percentage of total" pattern: `ALL` removes the Category filter, `CALCULATE` re-evaluates `[Total Sales]` under that modified filter context, and `DIVIDE` protects against division by zero. The Microsoft documentation for [CALCULATE](https://learn.microsoft.com/en-us/dax/calculate-function-dax) covers the full filter-modification behaviour, and SQLBI has a long-form explanation of the [filter and row context distinction](https://www.sqlbi.com/articles/understanding-dax-filter-context-and-row-context/) that is worth reading once you have written a few measures.

## Your first four formulas, step by step

**Step 1 — Create the measure.** Open Power BI Desktop, click on the Sales table in the Fields pane, then Home > New measure. The formula bar appears.

**Step 2 — Write a base aggregation.**

```dax
Total Sales = SUM ( Sales[Amount] )
```

Press Enter. The measure appears in the Fields pane with a calculator icon. Drag it into a card visual to confirm it returns a number.

**Step 3 — Add a filter to it with CALCULATE.**

```dax
Sales In 2024 =
CALCULATE (
    [Total Sales],
    'Date'[Year] = 2024
)
```

Referencing `[Total Sales]` (with square brackets and no table name) reuses the measure definition. This is better than repeating `SUM ( Sales[Amount] )` internally, because a later change to the base measure propagates automatically. Note the single quotes around `'Date'` — required when a table name starts with or contains reserved-looking words.

**Step 4 — Use a variable for readability.**

```dax
Profit Margin % =
VAR TotalSales = [Total Sales]
VAR TotalProfit = [Total Profit]
RETURN
    DIVIDE ( TotalProfit, TotalSales )
```

`VAR` / `RETURN` lets you name intermediate results. It is not merely cosmetic: a variable is evaluated once, which can materially improve performance when the same expression appears several times. The [DAX variables guide](/tutorials/dax-variables-guide/) goes deeper into scoping rules and debugging.

**Step 5 — Add a calculated column for grouping.** Right-click the Sales table, choose New column:

```dax
Order Size Band =
SWITCH (
    TRUE (),
    Sales[Quantity] >= 100, "Bulk",
    Sales[Quantity] >= 10, "Standard",
    "Small"
)
```

`SWITCH ( TRUE () , ... )` is the idiomatic DAX equivalent of nested IFs. The [SWITCH function guide](/tutorials/dax-switch-function/) shows alternatives, and you can now use this column in a slicer or on a chart axis.

**Step 6 — Create a date table.** Under Table tools > New table:

```dax
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2020, 1, 1 ), DATE ( 2025, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Month Number", MONTH ( [Date] )
)
```

Then mark it as a date table and relate it to Sales on the date column. Time intelligence functions such as `TOTALYTD` only behave correctly on a proper date table.

## Syntax rules that catch people out

DAX is case-insensitive but conventionally uses PascalCase for function names (`CALCULATE`, `SUMX`) and exact table and column casing for identifiers.

- Column references are fully qualified: `Sales[Amount]`.
- Measure references are not: `[Total Sales]`.
- Table names with spaces or reserved names need single quotes: `'Order Details'[Qty]`.
- String literals use double quotes: `"Bulk"`.
- Comparison operators are `=` (equality) and `<>` (not equal); `==` is not valid.
- There is no implicit type coercion worth relying on — use `VALUE()` or formatting functions when needed.

## Where DAX ends and Power Query begins

Power Query (M language) runs before the data is loaded and does row-shaping: renaming columns, splitting text, merging and appending queries, unpivoting. DAX runs after load and works on the shaped model. Anything that can be done in Power Query is usually cheaper there, because it happens once at refresh rather than per visual query.

There is overlap — you can write a calculated column in DAX that strips a prefix, or in Power Query. Prefer Power Query when the column does not depend on relationships or measures. Prefer DAX calculated columns when the value must respond to the model structure or reference another table's columns through relationships.

## A realistic starting checklist

If you are brand new, build these five objects in order and you will have exercised the language properly:

1. A `Total Sales` base measure using `SUM`.
2. A `Sales Prior Year` measure using `CALCULATE` and `DATEADD` or `SAMEPERIODLASTYEAR`.
3. A `YoY %` measure using `DIVIDE` and those two.
4. A `Product Rank` measure using `RANKX`.
5. A calculated column for a grouping band, used on a chart axis.

The [DAX basics](/tutorials/dax-basics/) and [DAX time intelligence](/tutorials/dax-time-intelligence-ytd-qtd-mtd/) articles expand steps 2 and 3.

## FAQ

### Q: Is DAX the same as Excel formulas?

No. They share a large function library (SUM, IF, DATE, and so on) and similar syntax, but Excel operates on cell addresses and DAX operates on columns and tables. The evaluation model is also different: Excel recalculates cells, DAX evaluates expressions against filter context. Functions like `CALCULATE`, `FILTER`, `SUMX`, and `ALL` have no real Excel equivalent, and Excel's `VLOOKUP`-style positional logic is replaced by relationships between tables.

### Q: Can I do DAX in Excel?

Yes. Excel's Power Pivot feature uses the same engine and the same language. Anything you write in Power BI measures works in Power Pivot, with the caveat that Power BI adds some newer functions and visuals. The model designer and DAX editor differ but the syntax is shared.

### Q: Why does my DAX measure return blank instead of zero?

Blank is a distinct value in DAX that means "no value was produced", and it is different from zero. A measure returns blank when the filter context produces an empty table — for example, filtering on a product that has no sales in the selected period. You can convert it with `COALESCE ( [Measure], 0 )` or by adding `+ 0` to the measure, but think first: blank often tells the user something true, and forcing it to zero can misrepresent the data.

### Q: What is the difference between a measure and a calculated column in performance terms?

A calculated column increases the model size and adds processing time at every refresh, because every row must be computed and stored. A measure stores only its definition and is computed per query, so it costs CPU at query time but no storage. Measures are generally preferred for aggregations; calculated columns are for grouping attributes that must appear in slicers, axes, or relationships.

### Q: Do I need to learn DAX to use Power BI?

You can build basic reports without it by dragging fields into visuals, since Power BI auto-creates implicit measures like "Sum of Amount". You will hit a wall quickly: any calculation that involves filtering (`CALCULATE`), ratio of parts, time comparison, or ranking requires DAX. It is the difference between displaying existing data and answering business questions.

### Q: What causes circular dependency errors in DAX?

A circular dependency appears when a calculation depends on itself, directly or through a chain of columns and relationships. Classic causes: a calculated column referring to a measure that aggregates the same table, or two calculated columns that reference each other. The [circular dependency fix guide](/tutorials/dax-circular-dependency-fix/) walks through diagnosis, and the usual fix is to convert one column into a measure or restructure the expression.

## Related Reading

- [DAX Basics: Your First Measures and Columns](/tutorials/dax-basics/)
- [Measure vs Calculated Column in Power BI](/tutorials/measure-vs-calculated-column/)
- [CALCULATE Function: The Heart of DAX](/tutorials/calculate-function/)
- [Filter Context and Row Context Explained](/tutorials/filter-context-row-context-explained/)
- [DAX Variables Guide](/tutorials/dax-variables-guide/)
- [DAX Time Intelligence: YTD, QTD, MTD](/tutorials/dax-time-intelligence-ytd-qtd-mtd/)
- [DAX SWITCH Function](/tutorials/dax-switch-function/)
- [DAX RANKX Function](/tutorials/dax-rankx-function/)
- [DAX Troubleshooting Guide](/tutorials/dax-troubleshooting-guide/)
- [DAX Circular Dependency Fix](/tutorials/dax-circular-dependency-fix/)
