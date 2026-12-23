---
title: "Power BI Tutorial: From Data to Report in One Workflow"
description: "A Power BI tutorial in the practical sense means building one complete report from raw data: connect a source, clean it in Power Query, shape a model"
pubDate: 2026-12-23
category: visualization
tags: ["power", "bing-keyword"]
difficulty: Beginner
author: Mireia
featured: false
draft: false
---

A Power BI tutorial in the practical sense means building one complete report from raw data: connect a source, clean it in Power Query, shape a model with relationships and measures, then lay out a report page that answers a business question. This guide walks through that whole sequence in a single sitting, using a small retail sales dataset, so you finish with a working workbook and a repeatable process rather than a pile of disconnected features.

The workflow below is intentionally linear. Each stage feeds the next, and the most common beginner mistake is to skip a stage — usually modeling — then fight the symptoms later in DAX or visuals. Follow the order once and the sequence becomes your template for every future report.

## Step 1: Get the data into Power BI Desktop

Open Power BI Desktop, choose **Get data**, and pick your source. For a flat file that is **Text/CSV** or **Excel workbook**; for a database it is **SQL Server** or **PostgreSQL**, and so on. After the preview loads, click **Transform Data** instead of **Load**, because you want the Power Query Editor to open first.

Decide early how the data will be refreshed. Import mode copies the data into the Power BI file and gives you the fastest visuals; DirectQuery sends queries against the source on every interaction. Most beginner reports should use Import. The trade-offs are covered in detail in [DirectQuery vs Import Mode](/tutorials/directquery-vs-import-mode/).

If your only source is an Excel file that changes often, check [Excel File Changes Not Refreshing](/tutorials/excel-file-changes-not-refreshing/) before you go further, since workbook-level refresh problems are common.

## Step 2: Clean and shape in Power Query

The Power Query Editor is where you fix column names, set data types, remove empty rows, split columns, and merge tables. Three rules keep this stage predictable:

1. **Set data types explicitly.** Click the type icon in the column header rather than letting Power BI infer it. Text dates and numbers stored as text break measures later.
2. **Rename columns to business names.** `Sales_Amount` is better than `Column6`.
3. **Keep steps small and readable.** Every action you click lands in the Applied Steps pane and becomes a line of M code.

A typical cleaning block in the Advanced Editor looks like this:

```powerquery
let
    Source = Csv.Document(
        File.Contents("C:\Data\sales.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"OrderDate", type date},
            {"CustomerKey", Int64.Type},
            {"ProductKey", Int64.Type},
            {"Quantity", Int64.Type},
            {"UnitPrice", type number}
        }
    ),
    RemovedBlankRows = Table.SelectRows(ChangedTypes, each not List.IsEmpty(List.RemoveMatchingItems(Record.FieldValues(_), {"", null}))),
    AddedRevenue = Table.AddColumn(RemovedBlankRows, "Revenue", each [Quantity] * [UnitPrice], type number)
in
    AddedRevenue
```

Apply the changes with **Close & Apply**. If you are already comfortable with Excel-based transforms, [Power Query Getting Started](/tutorials/power-query-getting-started/) and [Convert Power Query to Power BI](/tutorials/convert-power-query-to-power-bi/) cover the same mechanics with more examples.

## Step 3: Model the tables

Switch to **Model view**. You now have one or more query results and need relationships between them. A star schema is the standard shape: one fact table (transactions, with keys and numeric values) surrounded by dimension tables (Customer, Product, Date).

Drag the `CustomerKey` from the fact table onto `CustomerKey` in the Customer table to create a relationship. In the Edit Relationship dialog, ensure:

- Cardinality is **Many to one**, with the fact table on the many side.
- **Single** cross-filter direction unless you have a documented reason for bidirectional filters. Bidirectional filtering can create ambiguous filter paths and slow visuals; the trade-offs are explained in [Bidirectional Filtering Guide](/tutorials/bidirectional-filtering-guide/).
- **Mark the Date table as a date table** so time intelligence functions work correctly.

If your source has one wide table, split it into fact and dimension queries rather than building a report on the wide table. The reasoning is covered in [Data Modeling Star Schema](/tutorials/data-modeling-star-schema/).

## Step 4: Create measures with DAX

Measures are calculations that respond to the filter context of each visual — the selection in a slicer or a row in a table. That is different from calculated columns, which are evaluated once at refresh and stored per row. The distinction trips up almost everyone the first time; [Measure vs Calculated Column](/tutorials/measure-vs-calculated-column/) and [Filter Context and Row Context Explained](/tutorials/filter-context-row-context-explained/) spell it out.

With your date table marked, add these three measures:

```dax
Total Revenue = SUM ( Sales[Revenue] )

Revenue LY =
CALCULATE (
    [Total Revenue],
    SAMEPERIODLASTYEAR ( 'Date'[Date] )
)

Revenue YoY % =
IF (
    NOT ISBLANK ( [Revenue LY] ),
    DIVIDE ( [Total Revenue] - [Revenue LY], [Revenue LY] )
)
```

`CALCULATE` is the function that changes filter context; `SAMEPERIODLASTYEAR` shifts the date filter back one year. Both are worth understanding early. Read the [CALCULATE function reference](https://learn.microsoft.com/en-us/dax/calculate-function-dax) and the [time intelligence patterns on SQLBI](https://www.sqlbi.com/articles/time-intelligence-in-power-bi-desktop/) for how they behave in edge cases, such as incomplete years.

If you prefer to explore before committing, the [DAX Basics](/tutorials/dax-basics/) tutorial builds many of these from scratch, and [DAX Time Intelligence YTD, QTD, MTD](/tutorials/dax-time-intelligence-ytd-qtd-mtd/) covers the year-to-date variants.

## Step 5: Lay out the report page

Now switch to **Report view** and build one page that answers one question: how are sales doing. A workable layout is:

| Position | Visual | Purpose |
|---|---|---|
| Top row | Card x3 | Total Revenue, Revenue YoY %, Revenue LY |
| Middle left | Line chart | Revenue by month across two years |
| Middle right | Clustered bar | Revenue by product category |
| Bottom | Table | Customer, Revenue, YoY % |
| Top edge | Slicers | Date range, Category |

Every visual needs at least one field from a fact table or a measure. Drop `Total Revenue` into the card; drag `Date[Month]` and `[Total Revenue]` onto a line chart; drop `Product[Category]` and `[Total Revenue]` onto a bar chart. The visuals respond to every slicer you add, because they all read the same filter context that the model and measures produced.

Format with purpose: turn off redundant axis titles, align cards, and apply conditional formatting only where a number needs a signal (for example, making negative YoY % values red). The mechanics of that are in [Conditional Formatting Based on a Measure](/tutorials/conditional-formatting-based-on-measure/).

## Step 6: Add navigation and bookmarks

A second report page is often useful for detail. Instead of hard-coding filters, use bookmarks and buttons so the user can jump between a summary view and a filtered drill-down. Bookmarks store the exact visual and filter state at the moment you save them, which makes them the cleanest way to implement simple in-page navigation. [Bookmarks and Navigation in Power BI](/tutorials/bookmarks-navigation-power-bi/) and the [Power BI Bookmarks](/tutorials/power-bi-bookmarks/) walkthrough show the step-by-step.

At this point you have a complete report: a source connection, a cleaned Power Query layer, a modeled set of related tables, measures that respond to filters, a formatted page, and simple navigation. Save the .pbix file, then use **Publish** to send it to your Power BI workspace so the report appears in the service and can be shared.

## A note on scope

Everything above is available in Power BI Desktop free of charge. The service (app.powerbi.com) is what adds sharing, scheduled refresh, row-level security, and dashboards, and it is where published reports land. Building locally first is not just a learning habit — it keeps iterations fast because you are not waiting on a cloud round-trip for every tweak. For the modeling side of the desktop-vs-service distinction, see [Data Modeling Star Schema](/tutorials/data-modeling-star-schema/).

If a measure returns an unexpected result, check filter context before editing the formula: [DAX Troubleshooting Guide](/tutorials/dax-troubleshooting-guide/) is a useful checklist. And if you hit a circular-dependency error while writing calculated columns, [DAX Circular Dependency Fix](/tutorials/dax-circular-dependency-fix/) explains the two common causes.

## FAQ

### Q: How long does it take to build a first Power BI report?

With a small source and the six steps above, expect two to four hours for a complete page including cleanup and modeling. The first report is always the slowest; the same workflow on a second dataset typically takes under an hour.

### Q: Do I need to know DAX before I start?

No. You can build a fully functional report with one or two `SUM` measures. Learn `CALCULATE` and context modification once you need comparisons over time or conditional logic, since those functions are what make measures respond to filters rather than fixed values.

### Q: What is the difference between a measure and a calculated column, and why does it matter?

A calculated column is computed row-by-row when the data is refreshed and stored in the model, so it is fixed. A measure is computed at query time and evaluated under the filter context of the visual. Use columns for attributes you filter or group by, and measures for anything numeric that changes with the user's selections.

### Q: Should I use Import mode or DirectQuery?

Import mode loads the data into the model and gives the best visual performance and full DAX support. DirectQuery queries the source on every interaction and is worth using when the dataset is too large to load or the data must be current to the second. Most small and medium reports should start in Import mode.

### Q: Why does "Mark as date table" matter?

Time intelligence functions like `SAMEPERIODLASTYEAR` and `TOTALYTD` need a contiguous date column and know which column it is. Marking the date table tells Power BI how to construct the internal date hierarchy, and it removes the built-in auto date/time behavior that otherwise creates a separate hidden table for every date field.

### Q: Where should the report go after I publish it?

Published reports appear in the workspace you chose. From there you can put them in a Power BI app for distribution, or pin visuals to a dashboard. Scheduled refresh runs against the published copy, which is why refreshing in Desktop alone does not update the version other people see.

## Related Reading

- [DAX Basics](/tutorials/dax-basics/)
- [Measure vs Calculated Column](/tutorials/measure-vs-calculated-column/)
- [Filter Context and Row Context Explained](/tutorials/filter-context-row-context-explained/)
- [Data Modeling Star Schema](/tutorials/data-modeling-star-schema/)
- [DirectQuery vs Import Mode](/tutorials/directquery-vs-import-mode/)
- [Bookmarks and Navigation in Power BI](/tutorials/bookmarks-navigation-power-bi/)
- [Conditional Formatting Based on a Measure](/tutorials/conditional-formatting-based-on-measure/)
- [DAX Time Intelligence YTD, QTD, MTD](/tutorials/dax-time-intelligence-ytd-qtd-mtd/)
