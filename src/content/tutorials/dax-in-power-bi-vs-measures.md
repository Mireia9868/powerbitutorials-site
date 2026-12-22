---
title: "DAX in Power BI: Where Measures, Columns and Queries Fit"
description: "DAX (Data Analysis Expressions) is the formula language you use inside Power BI to create calculated columns, measures and calculated tables."
pubDate: 2026-12-22
category: dax
tags: ["dax", "bing-keyword"]
difficulty: Beginner
author: Mireia
featured: false
draft: false
---

DAX (Data Analysis Expressions) is the formula language you use inside Power BI to create calculated columns, measures and calculated tables. If you have written an Excel formula such as `=SUM(B2:B10)`, you already understand the shape of DAX; what changes is that DAX works on whole columns and on filter context rather than on individual cells.

This tutorial explains where the three main kinds of DAX expressions live in Power BI, what each one is good for, and why choosing the right container matters more than memorising function names.

## What DAX actually is

DAX is a library of functions, operators and constants developed by Microsoft for Power BI, Excel Power Pivot and Azure Analysis Services. It has two linguistic halves:

- **Functions** such as `SUM`, `CALCULATE`, `FILTER`, `LOOKUPVALUE` and `DIVIDE`.
- **An expression evaluation model** built on filter context and row context.

The official [DAX function reference](https://learn.microsoft.com/en-us/dax/dax-function-reference) groups functions into categories: aggregation, filter, time intelligence, mathematical, text, relationship and so on. Beginners usually start with aggregation functions and later discover that `CALCULATE` is the function that bends filter context and unlocks almost everything interesting.

## The three places DAX lives

In Power BI Desktop, DAX appears in three containers. They look similar in the formula bar but behave completely differently.

| Container | Created in | Evaluated | Typical use |
|---|---|---|---|
| Calculated column | Table view, New column | Row by row, during refresh | A value you want to slice or filter by |
| Measure | Report view, New measure | At query time, in filter context | Aggregations shown in visuals |
| Calculated table | Table view, New table | Once, during refresh | Small lookup tables, date tables, parameter tables |

A fourth place — the DAX query window in DAX Studio or Power BI's query view — is for inspecting and benchmarking models, not for building the model itself.

### Calculated columns

A calculated column is added to an existing table and evaluated for every row when the model is refreshed and compressed. The result is stored in the model, so a column costs memory and slightly slows refresh. Columns can reference other columns in the same row, which makes them useful for row-level logic:

```dax
Sales[Gross Profit] =
Sales[Sales Amount] - Sales[Total Cost]
```

You can also build conditions once, so visuals can filter on them:

```dax
Customer[Customer Tier] =
SWITCH(
    TRUE(),
    Customer[Lifetime Value] >= 10000, "Platinum",
    Customer[Lifetime Value] >= 3000, "Gold",
    Customer[Lifetime Value] >= 500, "Silver",
    "Standard"
)
```

The `SWITCH(TRUE(), ...)` form is a compact way to write a cascading `IF`, and it is easier to read and to debug than nested `IF` calls. The alternative `SWITCH` usage over an expression's values is covered in the [SWITCH function reference](https://learn.microsoft.com/en-us/dax/switch-function-dax).

Columns do not aggregate. If you put a column in a card visual, Power BI either shows the first value or generates an implicit measure — both usually not what you want.

### Measures

A measure is a formula that is not stored per row. It is evaluated when a visual asks for it, against the filter context that the visual has established: the row you clicked, the slicer selections, the page filter, the visual's own axis. This is why a single measure such as

```dax
Total Sales = SUM(Sales[Sales Amount])
```

starts showing total revenue when you drop a column of customers next to it, and starts recycling revenue by product when you swap the column.

Most real measures use `CALCULATE`, the only function that can change filter context:

```dax
Sales YoY % =
VAR CurrentSales = [Total Sales]
VAR PreviousSales =
    CALCULATE(
        [Total Sales],
        DATEADD('Date'[Date], -1, YEAR)
    )
RETURN
    DIVIDE(CurrentSales - PreviousSales, PreviousSales)
```

`DIVIDE` returns blank instead of an error when the denominator is zero or blank, which is the usual reason beginners reach for it over `/`. `VAR` improves readability and avoids recomputing expensive sub-expressions. Microsoft's [CALCULATE reference](https://learn.microsoft.com/en-us/dax/calculate-function-dax) documents filter-modifier behaviour, including how `KEEPFILTERS` and `USERELATIONSHIP` change the result.

The critical mental model is that a measure responds to context, while a column is fixed. SQLBI's article on [row context vs filter context](https://www.sqlbi.com/articles/row-context-and-filter-context-in-dax/) is the classic explanation of why this distinction causes so many beginner bugs.

### Calculated tables

A calculated table runs a DAX expression and produces a new model table. The two common cases are small lookup/parameter tables and a custom date table:

```dax
Date =
ADDCOLUMNS(
    CALENDAR(DATE(2022, 1, 1), DATE(2026, 12, 31)),
    "Year", YEAR([Date]),
    "Month Number", MONTH([Date]),
    "Month", FORMAT([Date], "mmm"),
    "Quarter", "Q" & FORMAT([Date], "Q")
)
```

Because calculated tables are materialised, a date table works best when it is compact and marked as a date table. Large fact tables should usually not be calculated tables — do the heavy lifting in Power Query instead, where the transformation is compressed before it reaches the model.

## Choosing the container: a short decision list

1. **Do you need it as a visual axis, slicer, filter or legend item?** It has to be a column (calculated or Power Query).
2. **Do you want a number that reacts to slicers and charts?** It has to be a measure.
3. **Do you need a small table of static values or a calendar?** A calculated table.
4. **Is this transformation better done before import?** Power Query.

Beginners often create a calculated column such as `Total Sales = SUM(Sales[Sales Amount])` and then wonder why every row shows the same grand total. That is exactly what should happen: aggregation ignores row context and returns the total. The fix is a measure.

A useful mental test: if a formula aggregates across tables or depends on what the user selected, it is a measure. If it computes something per row that you plan to group by, it is a column.

## Where DAX queries fit

A DAX query is a `EVALUATE` statement sent to the model, for example by DAX Studio:

```dax
EVALUATE
SUMMARIZECOLUMNS(
    'Product'[Category],
    TREATAS({"Bikes", "Accessories"}, 'Product'[Category]),
    "Revenue", [Total Sales],
    "Prior Year", CALCULATE([Total Sales], DATEADD('Date'[Date], -1, YEAR))
)
```

Queries do not change the model. They exist to verify results, benchmark measures and export data. Early in learning, being able to write a simple `EVALUATE` query to sanity check a measure is one of the fastest ways to build intuition about filter context.

## Practical next steps

Build a small calendar table, add `Total Sales` as a measure, drag it into a matrix with Product Category on rows and Year on columns, then duplicate the measure and wrap it in `CALCULATE`. Watching the values change is worth more than reading three more pages of definitions. From there, move on to variables and time intelligence; both extend the same model.

## FAQ

### Q: Is DAX the same as an Excel formula?

No. The syntax looks similar, but DAX operates on tables and columns, and its evaluation depends on filter and row context. A DAX column cannot reference a single cell the way Excel can.

### Q: Should I use a measure or a calculated column for a profit margin?

If you want the margin per row and to filter or slice by it, use a calculated column. If you want the margin across whatever the visual currently shows, use a measure — percentage aggregates are not additive, and a measure recalculates against the right denominator.

### Q: Can a measure refer to another measure?

Yes, and it should. Measures such as `DIVIDE([Gross Profit], [Total Sales])` are standard practice; reusing base measures keeps logic in one place and makes debugging simpler.

### Q: Why does my calculated column show the same value in every row?

Because it contains an aggregation such as `SUM`, `AVERAGE` or `COUNT`. Aggregations ignore row context and return the value for the whole column. Convert the calculation to a measure, or remove the aggregation if it truly belongs at row level.

### Q: Do DAX queries belong in a Power BI report?

No. A report uses visuals and measures. DAX queries are for external tools and performance work; Power BI's query view also uses them for inspection and debugging rather than report rendering.

## Related Reading

- /tutorials/dax-basics/
- /tutorials/measure-vs-calculated-column/
- /tutorials/calculate-function/
- /tutorials/filter-context-row-context-explained/
- /tutorials/dax-variables-guide/
- /tutorials/dax-time-intelligence-ytd-qtd-mtd/
- /tutorials/dax-query-basics/
- /tutorials/dax-switch-function/
