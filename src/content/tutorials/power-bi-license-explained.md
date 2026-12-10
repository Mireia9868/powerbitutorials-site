---
title: "Power BI Licence Explained: Pro, PPU and Fabric Costs"
description: "Power BI licensing comes down to three paid options: Pro, Premium Per User (PPU) and Fabric capacity, and the right choice depends on how you share"
pubDate: 2026-12-10
category: service
tags: ["power", "bing-keyword"]
difficulty: Beginner
author: Mireia
featured: false
draft: false
---

Power BI licensing comes down to three paid options: Pro, Premium Per User (PPU) and Fabric capacity, and the right choice depends on how you share content and whether you need advanced features. This article walks through what each licence gives you, what it costs, and how to match a licence type to a real team.

## The Four Licence Types You Will Meet

Microsoft splits Power BI access into per-user licences and capacity licences. Every user needs at least a Free or Pro identity to sign in; the licence then decides what they can create and consume.

| Licence | Who it is for | Approximate list price (USD) | Sharing model |
|---|---|---|---|
| Free | Anyone exploring their own data | $0 | Workspace-only, no app sharing |
| Pro | Individual authors and small teams | ~$14 per user/month | Share via workspaces and apps within a Pro workspace |
| Premium Per User (PPU) | Analysts who need premium features without a capacity | ~$24 per user/month | Premium features, still per-user |
| Fabric capacity (F SKU) | Organisations sharing at scale | From ~$262/month (F2) upward | Capacity-based, viewer licences not required |

Prices change and regional pricing differs, so treat the figures above as ballpark only and confirm against the official Microsoft licensing page before budgeting. The structure, not the exact number, is what matters for planning.

### Free

The Free licence lets a single person build reports against their own data in Power BI Desktop and publish to "My Workspace" or a shared workspace, but consumption by others is restricted. Free users can view content only in workspaces hosted on a Fabric capacity (the F SKU), or in a Premium capacity. In a plain Pro workspace, a Free user cannot open shared reports.

### Pro

Pro is the default workplace licence. A Pro user can publish to shared workspaces, build apps, schedule refreshes, and share dashboards and reports with other Pro users. The catch is the reciprocity rule: everyone who views shared content in a Pro workspace also needs Pro. That simple rule drives most licence cost surprises.

### Premium Per User

PPU gives a single user most of the Premium feature set without buying a dedicated capacity. That includes larger semantic models (up to 100 GB), more frequent refreshes, deployment pipelines, dataflows with the enhanced compute engine, and paginated reports. Crucially, PPU also relaxes the reciprocity rule inside PPU workspaces: a Pro user can view shared content in a PPU workspace without upgrading, though they still need some paid licence. PPU is a per-user cost, so at roughly 20 regular viewers it usually costs more than a small capacity.

### Fabric Capacity

A Fabric capacity (the F SKUs, from F2 upward) is a shared pool of compute purchased at the tenant level. Any user with a Free licence can view content published to a workspace assigned to that capacity, which removes per-viewer licensing. Capacity also unlocks all the Premium features plus the broader Fabric workloads (Lakehouse, Data Factory, notebooks). The trade-off is that you pay for compute whether or not people use it, and you must manage capacity throttling and autoscale.

## Step 1: Map Your Sharing Pattern

Before comparing prices, answer two questions:

1. Who authors content? Usually a small group of analysts.
2. Who consumes content, and how many?

Consumers are the cost driver. Draw the audience:

- A handful of colleagues who all build their own reports → Pro for everyone is simplest.
- 50+ viewers who only look at dashboards → a capacity is almost always cheaper per head than 50 Pro seats.
- A team of five analysts who need big models and deployment pipelines → PPU.

This is the same author-versus-consumer split that shapes data model design, which you can read more about in our [data modeling star schema guide](/tutorials/data-modeling-star-schema/).

## Step 2: Understand the Reciprocity Rule

The single most common licensing mistake is assuming a Pro author can share with Free viewers. In a Pro workspace they cannot. The viewer needs Pro, PPU, or the content must live on a capacity.

A quick mental check when a manager asks "how much will this cost?":

- Workspace type = Pro → every distinct viewer needs a paid per-user licence.
- Workspace type = PPU → viewers need Pro or PPU.
- Workspace type = Fabric capacity → Free viewers can consume.

## Step 3: Decide Between PPU and a Small Capacity

PPU and an F2/F4 capacity sit close in price, so the decision usually comes down to behaviour rather than cost.

Choose PPU when:

- Your audience is under roughly 15–20 regular viewers.
- You want Premium features without a procurement process for a capacity.
- You do not need Fabric workloads beyond Power BI.

Choose a capacity when:

- Many Free or occasional viewers need access.
- You want to consolidate data engineering (lakehouse, pipelines) into the same platform.
- You are comfortable monitoring capacity usage and setting autoscale.

## Step 4: Count Seats Accurately

It is easy to undercount viewers because some people only open a report "now and then". Recurring access needs a licence regardless of frequency. Pull the actual access list from the workspace (Workspace → Access) and the app audience list, then deduplicate.

A DAX expression is not going to tell you your licence count, but you can keep a small planner model to model the cost manually. A simple calculated table is enough to compare scenarios:

```dax
LicenceCostScenarios =
VAR ProPrice = 14
VAR PPUPrice = 24
VAR CapacityMonthly = 262
VAR ProSeats = 40
VAR PpuSeats = 6
VAR ViewerSeats = 120
RETURN
    DATATABLE (
        "Scenario", STRING,
        "MonthlyCost", CURRENCY,
        {
            { "All Pro (every author + viewer)", ProPrice * ( ProSeats + ViewerSeats ) },
            { "PPU authors, Pro viewers", ( PPUPrice * PpuSeats ) + ( ProPrice * ( ProSeats - PpuSeats + ViewerSeats ) ) },
            { "Pro authors, F2 capacity viewers", ( ProPrice * ProSeats ) + CapacityMonthly }
        }
    )
```

This is a scenario table, not a live cost feed; edit the variables as seat counts change. The pattern of writing small what-if tables in DAX is covered in our [calculated tables and what-if parameters guide](/tutorials/calculated-tables-what-if-parameters/).

## Step 5: Watch the Feature Differences That Force an Upgrade

A handful of features are licence-gated, and they frequently push a Pro team to PPU or capacity:

- **Paginated (pixel-perfect) reports** need PPU or capacity.
- **Deployment pipelines** need PPU or above.
- **Larger model size** (beyond 1 GB in shared capacity) needs PPU or capacity.
- **Frequent scheduled refresh** (more than eight per day in shared capacity) needs PPU or a capacity.
- **XMLA read/write and external tools** need Premium or PPU.

If your team builds basic dashboards, none of these matter and Pro is sufficient. Microsoft's [Power BI pricing page](https://www.microsoft.com/en-us/power-platform/products/power-bi/pricing) lists current per-user and per-capacity prices, and the [Power BI service licence documentation](https://learn.microsoft.com/en-us/power-bi/fundamentals/service-features-license-type) is the authoritative comparison of which feature sits behind which licence.

## Step 6: Plan for Change

Licence decisions age badly if nobody revisits them. Two habits keep costs sane:

- Review seat counts quarterly against actual workspace access logs.
- Tag the reason for each licence upgrade (a specific feature, a specific user) so you can demote the licence if that need disappears.

If your reports are already in production and performance is the complaint rather than access, a capacity buys more compute; the techniques in our [DAX optimization guide](/tutorials/dax-optimization-techniques/) often recover the same headroom for free before you commit to a capacity.

## Common Pitfalls

- **Assuming Pro viewers can see Free-authored content.** They cannot in a Pro workspace.
- **Buying PPU for a handful of occasional viewers.** A small capacity may cost less.
- **Skipping the app.** Publishing an app rather than sharing workspaces directly simplifies audience management and auditing.
- **Forgetting Premium embed (P SKUs).** If you embed reports in a custom app for external users, the licensing path is different; P SKUs are Microsoft's dedicated embed capacity.

A workspace's licence type is set when it is created and can be changed later, so test both a Pro and a PPU workspace on the same model before committing. If you want to sanity-check the model itself first, our [DAX basics tutorial](/tutorials/dax-basics/) covers the fundamentals you will write in either licence tier.

## FAQ

### Q: Do report viewers always need a paid licence?

Only when the content lives on a Pro workspace. In a Pro workspace, every distinct viewer needs Pro or PPU. In a workspace backed by Premium Per User, viewers need Pro or PPU (Pro is enough). In a workspace on a Fabric or Premium capacity, Free users can view without a paid licence, which is the main reason large teams buy capacity.

### Q: Is PPU cheaper than a Fabric capacity?

It depends on the number of viewers. PPU is ~$24 per user per month, so 10 PPU seats run roughly $240/month, close to an F2 capacity's starting price. Beyond about 20 regular viewers, a capacity generally wins because viewer seats drop to Free. Under that threshold, PPU avoids the procurement and operational overhead of a capacity.

### Q: Can I mix Pro and PPU in the same tenant?

Yes. Pro and PPU users coexist in the same organisation and the same workspace as long as the workspace is PPU-type or Premium. A Pro user can view content in a PPU workspace without upgrading. What you cannot do is give a Free user access to shared content in a PPU or Pro workspace without also giving them a paid seat.

### Q: What is the cheapest way to share a report with a few external users?

For a small external audience, buying Pro seats for the external users (or using Power BI Embedded with an A or P SKU) is usually cheapest. For larger external audiences, the P SKUs (Premium embed) are designed for this case and are billed by capacity, not per external viewer. Confirm the embed path against Microsoft's licensing documentation before quoting.

## Related Reading

- [DirectQuery vs Import Mode](/tutorials/directquery-vs-import-mode/)
- [Data Modeling: Star Schema](/tutorials/data-modeling-star-schema/)
- [DAX Basics](/tutorials/dax-basics/)
- [Calculated Tables and What-If Parameters](/tutorials/calculated-tables-what-if-parameters/)
- [Measure vs Calculated Column](/tutorials/measure-vs-calculated-column/)
- [DAX Optimization Techniques](/tutorials/dax-optimization-techniques/)
- [Power BI Common Mistakes for Beginners](/tutorials/power-bi-common-mistakes-beginners/)
