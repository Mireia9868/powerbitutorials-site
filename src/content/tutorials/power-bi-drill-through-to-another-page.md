---
title: "Power BI Drill Through to Another Page: Cross-Report Setup"
description: "Drill through to another Power BI report: publish both reports to one workspace, set the target page's drill-through field, and fix the menu that never appears."
pubDate: 2026-12-09
category: "visualization"
difficulty: "Intermediate"
tags: ["visualization", "drill-through", "cross-report", "navigation", "troubleshooting"]
author: Mireia
featured: false
draft: false
---

You built the detail page. You added the drill-through field. In Desktop it works perfectly. Then you publish both reports, open the summary from the Service, right-click a bar — and there is no drill-through option anywhere.

Cross-report drill through fails for reasons that have nothing to do with the field you placed in the well. Both reports have to live in the same place, the target has to be reachable by the person clicking, and one setting on the target page decides whether the menu appears at all. This guide walks through the setup that survives publishing, then the failures that only show up after you publish.

If you have not set up drill through inside a single report yet, start with the [drill-through fields guide](/tutorials/power-bi-drill-through/) first. This one assumes you know what the well does and focuses on the jump between two separate reports.

## What cross-report drill through actually needs

Three conditions have to hold at the same time:

1. Both reports are published to the same workspace.
2. The target report has at least one page with a field in its **Drill through** well.
3. The user clicking has build or read access to both reports — and to the semantic model behind them.

Miss any one and the menu either disappears or opens an empty page. Condition one is the one people miss most often, because Desktop does not care where a report will eventually live. You can drill from any report to any other report locally. The Service enforces the workspace boundary.

A practical layout: a **Contoso Regional Sales** summary report and a separate **Contoso Transaction Detail** report, both published to the same `Sales Analytics` workspace. Users open the summary from a Power BI app, click a region, and land on the detail report filtered to that region.

## Step 1 — Publish both reports to the same workspace

Publish the target report first. In Power BI Desktop, open the detail report, choose **Publish**, and select the workspace that will host both files. If the workspace is in a Premium or Fabric capacity, that is fine — cross-report drill through works on shared capacity too, as long as both reports are in the same workspace.

Then publish the source report to that same workspace. The order matters only for convenience: you cannot pick a cross-report target in Desktop until the target is already in the Service.

One detail worth catching now. If either report is published to **My Workspace**, cross-report drill through will not work for anyone else. My Workspace is private to your account. Move both reports to a shared workspace before you go further.

## Step 2 — Set the drill-through field on the target page

Open the target report in Desktop and go to the page you want people to land on. In the **Fields** pane, drag the field you want to filter by into the **Drill through** well at the bottom of the **Visualizations** pane. For a region drill, that is usually `DimRegion[Region]`.

That field is the contract between the two reports. When someone right-clicks a bar labelled "West" in the summary and chooses drill through, Power BI looks for a target page whose drill-through well expects `Region`, then passes the value `West` across.

You can put more than one field in the well. Each additional field becomes a filter the source must supply. That sounds useful until you realize the source has to send every one of them, or the menu will not appear. Start with one field. Add more only when you have a specific reason.

A useful option here is **Keep all filters**, which sits just below the well. Turn it on when you want every slicer and cross-filter from the source page to carry into the detail page. Turn it off when the detail report should respond only to the drill-through field. For a transaction detail page, keeping all filters usually matches what users expect.

## Step 3 — Point the source at the target page

Back in the source report, you do not configure anything on the visual itself. The connection is made on the target side.

In Power BI Service, open the target report, select the page with the drill-through field, and open **View → Drill-through pages** or check the page's drill-through settings. The page must be discoverable as a drill-through target. A hidden page can still be a target, but if you hide it you need to know its exact name when you test.

Now open the source report in the Service. Right-click a data point on a visual that contains the same field you placed in the target's well. If both reports are in the same workspace and your account can read both, Power BI shows a **Drill through** menu entry listing the target page.

That is the whole setup. The rest of this guide is about what breaks.

## The menu is missing — the four real causes

### The reports are in different workspaces

This is the most common cause by a wide margin. Open each report in the Service and check the workspace name in the left navigation. They have to match exactly. Moving a published report between workspaces does not preserve cross-report links reliably; republish from Desktop instead.

### The source visual does not contain the drill-through field

Right-clicking a bar only offers drill through if the field behind that bar matches the target's well. If the target expects `Region` but the visual you clicked shows `Sales Amount`, nothing appears. Add the field to the visual's tooltip or axis so it is part of the click context, then try again.

### The target page is not enabled as a drill-through target

Open the target report in Desktop, select the page, and look at the **Drill through** well. If it is empty, the page is a normal page. Drag the field in, republish, and retry.

### You have read access to the source but not the target

Permissions are checked on every hop. If you can see the summary but not the detail report, the menu disappears rather than showing an error. Ask an admin to grant read access to both reports and to the shared semantic model. In an app, confirm that both reports are included in the same app audience.

## The menu appears but the detail page is empty

This usually means the filter value did not match anything on the target. Two typical causes:

The target report uses a different semantic model with its own `Region` column. The values look the same but the column is not the one in the drill-through well, so the filter lands on a field that does not drive the visuals. Check that the target's drill-through field comes from the same semantic model the target visuals use.

The source passed a value the target does not contain. If the summary has a "West" region and the detail model only has "Western", the filter returns no rows. Standardize the values in the model rather than trying to paper over it with a measure.

## Back navigation: give people a way home

A cross-report drill lands in a different report. The browser back button sometimes returns to the previous report and sometimes does not, depending on how the app was opened. Put an explicit path home on the target page.

Add a button to the target page and set its action to **Back**. Power BI remembers the drill-through origin even across reports, so this button returns to the source report with its filter state intact. Label it "Back to summary" so it is obvious.

If the back button does not appear for a user, they likely opened the detail report directly rather than arriving through drill through. Add a second button with a **Web URL** action pointing at the summary report as a fallback.

## When drill through is the wrong tool

Drill through is built for a filtered jump, not for a general navigation menu. If you want users to move between sections of a report without carrying a filter, use [bookmarks](/tutorials/power-bi-bookmarks/) or a [page navigator](/tutorials/bookmarks-navigation-power-bi/) instead. If you want the detail to appear inside the same visual context, a tooltip page is a better fit.

Drill through earns its place when the destination is genuinely a different granularity — summary to transaction, region to store, month to day. For anything else it adds a menu step without adding information.

## A worked example: region summary to transaction detail

Here is the full setup as it would look in a real Contoso model. The summary report has a matrix showing revenue by region. The detail report has one page with a table of individual orders. The business question is simple: a regional manager sees that West is down, clicks it, and wants the orders behind that number.

In the detail report, drag `DimRegion[Region]` into the **Drill through** well on the Orders page. Add a card showing total orders and a table with `Order Date`, `Customer Name`, `Product`, and `Line Amount`. Turn **Keep all filters** on if the summary has a date slicer you want to carry across — a regional review almost always starts from a date range, and losing it in the jump sends people back to re-select everything.

Publish that report to the `Sales Analytics` workspace. Then publish the summary report to the same workspace. Open the summary in the Service, right-click the West row in the matrix, and choose **Drill through → Orders**. The detail page opens with the table filtered to West and the date range still applied.

Now add the back button on the Orders page. A button with action **Back** and label "Back to regional summary" returns the manager to the matrix with the original selection intact. Test this from a colleague's account, not your own — the most common permission problems are invisible to the person who published the reports.

One more thing worth doing before you call it finished. Add a note at the top of the detail page saying which filters arrived. A small text box with "Filtered by: West · FY2026 Q2" removes the ambiguity about what the user is looking at, especially when they land from a bookmark or a shared link rather than a fresh drill.

## Cross-report drill through in an app

Most end users never open a workspace directly. They open an app, and that changes what they can reach. When you package both reports into an app, confirm that the target report is included in the audience that will be drilling into it. A report that exists in the workspace but is not added to the app is still technically reachable — but if the user has no direct workspace access, the drill-through menu will not appear.

The same applies to the semantic model. Apps surface reports, but the underlying model permissions still come from the workspace. If your audience has app access only, check that the app's audience has been granted access to the model through the app's permissions settings. This is a frequent source of "works for me, not for them" reports.

If your app has multiple audiences with different security requirements, test the drill with a user in the most restricted audience. Row-level security on the target model can filter out rows silently, leaving a detail page that opens but shows nothing useful.

## Common mistakes

- **Publishing the target after the source.** Cross-report targets are not visible until the target is in the Service. Publish target first, then source.
- **Using My Workspace for either report.** Nobody else can reach it. Use a shared workspace.
- **Putting three fields in the drill-through well.** Every field becomes a required filter. Start with one.
- **Hiding the target page without naming it clearly.** Hidden pages still work as targets, but your users will not know where they landed. Name the page "Detail — Transactions", not "Page 4".
- **Forgetting the semantic model permissions.** Report access alone is not enough. Users need read access to the model behind both reports.
- **Assuming Desktop behavior carries over.** Local drill through ignores workspace boundaries. Always test after publishing, from an account with the same permissions as your users.

## FAQ

**Does cross-report drill through work on Power BI Shared capacity?**
Yes. Both reports need to be in the same workspace, and that workspace can be on shared capacity. Premium or Fabric is not required.

**Can I drill through to a page in a different app?**
You can drill between reports in the same workspace even if they are surfaced in different apps, as long as the user has access to both reports and the underlying model. If either report is excluded from the app audience, the menu disappears for those users.

**Why does drill through work for me but not for my colleagues?**
Almost always permissions. Compare your access to the target report and its semantic model against theirs. The source report working fine is not evidence that the target is reachable.

**Can I pass more than one filter value across reports?**
Yes, through multiple fields in the target's drill-through well. Each one must be present in the source visual's context. If a value is missing, the menu will not appear.

**Does "Keep all filters" carry slicers from the source page?**
It carries the filter state, including slicer selections, into the target page. It does not carry the slicer visual itself. Make sure the target report has matching fields for those filters to act on.

## What's next

Cross-report drill through is one of several ways to connect reports. For a broader look at navigation patterns, read the [dashboard design principles](/tutorials/power-bi-dashboard-design-principles/) guide. If your target page is slow once filters arrive, the [performance analyzer](/tutorials/power-bi-performance-analyzer/) walkthrough shows how to find the visual causing the delay.
