# DAX Measure Patterns

Patterns that were tricky to get right in the Aurum Bank demo. Copy these — they're battle-tested.

## Pattern 1: Snapshot vs Flow — Balance Sheet Items Need Latest-Only

**Problem:** Balance-sheet measures (Bilanzsumme, Eigenkapital, RWA, Kreditvolumen) stored as monthly snapshots. A naive `SUM()` sums across ALL months → returns 60× the true value (2.7 trillion instead of 45 billion).

**Wrong:**
```dax
Bilanzsumme = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "1000")
```

**Right — latest snapshot only:**
```dax
Bilanzsumme =
  VAR latestDate = MAXX(ALL(FactGL), FactGL[SnapshotDate])
  RETURN CALCULATE(
    SUM(FactGL[Betrag]),
    DimAccount[Kontocode] = "1000",
    FactGL[SnapshotDate] = latestDate
  )
```

**Rule of thumb:** for snapshot-natured facts (stock, positions, balances), always filter to the latest snapshot when the caller doesn't provide a date filter. For flow-natured facts (transactions, GL flows, sales), plain `SUM` is correct.

## Pattern 2: Latest-Snapshot with an Extra Filter

Same pattern, filter added:
```dax
Kreditvolumen Retail aktuell =
  VAR latestDate = MAXX(ALL(FactLoanPortfolio), FactLoanPortfolio[SnapshotDate])
  RETURN CALCULATE(
    SUM(FactLoanPortfolio[Restschuld]),
    FactLoanPortfolio[SegmentKey] = "RET",
    FactLoanPortfolio[SnapshotDate] = latestDate
  )
```

Note the `ALL(FactLoanPortfolio)` inside MAXX — necessary so that when the measure is used inside a filter context (e.g. filtered to a single Region), `latestDate` still refers to the model-wide latest snapshot, not the latest within the filter.

## Pattern 3: Time-Intelligence Anchored to Fixed As-Of-Date

**Problem:** LTM/YTD measures using `MAX(DimDate[Date])` return the last date in DimDate — which for a date table spanning 2019–2027 is `2027-12-31`. No customer joined in 2027 → LTM returns 0.

**Wrong:**
```dax
Neukunden LTM =
  VAR lastDay = MAX(DimDate[Date])   ← returns 2027-12-31
  VAR firstDay = EDATE(lastDay, -12) + 1
  RETURN CALCULATE(...)
```

**Right — anchor to fixed as-of date:**
```dax
Neukunden LTM =
  VAR asOfDate = DATE(2025, 12, 31)
  VAR firstDay = EDATE(asOfDate, -12) + 1
  RETURN CALCULATE(
    DISTINCTCOUNT(DimCustomer[CustomerKey]),
    DimCustomer[Beitrittsdatum] >= firstDay && DimCustomer[Beitrittsdatum] <= asOfDate
  )
```

**When to use fixed vs dynamic:**
- Fixed as-of-date — for demo reports, screenshots, published dashboards that should always show the same numbers
- Dynamic `TODAY()` or `MAX(DimDate[Date])` — for live reports refreshed daily against real data

## Pattern 4: Context-Aware Trend Measures for Line Charts

**Problem:** A KPI-friendly measure like `AuM = <latest snapshot>` returns the same value for every date. Used on a line chart's X-axis, it renders as a flat line or a single data point.

**Solution:** Provide TWO measures — one KPI (latest snapshot), one trend (context-aware):

```dax
AuM = <latest snapshot>                          ← KPI card

AuM je Monat = SUM(FactAuM[AuM])                 ← line chart X-axis
```

The trend measure is trivially simple because it inherits the date filter from the chart axis. Use the fitting measure per visual.

## Pattern 5: Neukunden per Month (Non-Related Date Column)

`DimCustomer[Beitrittsdatum]` is a date column with no active relationship to DimDate. To count customers per month in a chart with DimDate on the axis:

```dax
Neukunden je Monat =
  CALCULATE(
    DISTINCTCOUNT(DimCustomer[CustomerKey]),
    TREATAS(VALUES(DimDate[Date]), DimCustomer[Beitrittsdatum])
  )
```

`TREATAS` casts the current DimDate filter onto DimCustomer's Beitrittsdatum column, filtering customers to those joined in the current date context. Works on any date column without relationships.

## Pattern 6: Deactivated Relationship + USERELATIONSHIP

Multi-path relationships are deactivated to prevent ambiguity (see [tmdl-authoring.md](tmdl-authoring.md) Rule 9). When you need the inactive path, activate it in the measure:

```dax
Kreditvolumen nach Filiale =
  CALCULATE(
    [Kreditvolumen aktuell],
    USERELATIONSHIP(DimCustomer[BranchKey], DimBranch[BranchKey])
  )
```

## Pattern 7: Bypass Relationship With a Direct Column

Simpler than USERELATIONSHIP: if the dimension has a direct copy of the target column, use that. E.g. `DimCustomer[Region]` is populated at ETL time, so you can group by that directly without traversing DimCustomer → DimBranch → DimBranch[Region].

```dax
-- On bar chart X-axis, use DimCustomer[Region] instead of DimBranch[Region]
```

## Pattern 8: Cost-Income-Ratio (Ratio of Aggregates)

```dax
Cost-Income-Ratio =
  DIVIDE(
    [Verwaltungsaufwand],
    [Zinsüberschuss] + [Provisionsüberschuss]
  )
```

Always `DIVIDE()` — never `/`. `DIVIDE` returns BLANK for zero-denominator; `/` raises errors.

## Pattern 9: Signed vs Absolute Transaction Volumes

Transaction amounts are signed in our data (negative for outflows). For "Transaktionsvolumen" KPI:

- Signed sum → often close to zero (in/out cancel):
  ```dax
  Transaktionsvolumen = SUM(FactTransactions[Betrag])
  ```
- Absolute sum → total business volume:
  ```dax
  Transaktionsvolumen brutto = SUMX(FactTransactions, ABS(FactTransactions[Betrag]))
  ```

Choose the one that matches your KPI's meaning.

## Pattern 10: Ranking with TOPN + KEEPFILTERS

```dax
Top-20-Exposure =
  VAR topLoans = TOPN(20, VALUES(FactLoanPortfolio[LoanKey]), [Firmenkredit-Exposure], DESC)
  RETURN CALCULATE([Firmenkredit-Exposure], KEEPFILTERS(topLoans))
```

`TOPN` returns the top-N table, `KEEPFILTERS` applies it as an additional filter without overwriting existing ones.

## Format String Conventions

Consistent formatting across a report:

| Value type | formatString |
|---|---|
| Currency | `#.##0 €;-#.##0 €;–` |
| Currency, 2 decimals | `#.##0,00 €;-#.##0,00 €;–` |
| Percent | `0.00%` |
| Signed percent (deltas) | `+0.0%;-0.0%;0.0%` |
| Count | `#.##0` |
| Date | `dd.MM.yyyy` |

## Display Folders for Model Organization

Group measures by domain:
```tmdl
measure Bilanzsumme = ...
	displayFolder: 01 Base
	
measure Zinsüberschuss = ...
	displayFolder: 02 GuV
```

Numeric prefixes (`01`, `02`) force sort order in Power BI's Fields pane.

## Debugging "(Leer)" in KPI Cards

If a card shows `(Leer)`:
1. The measure returns BLANK
2. Usually caused by time-intelligence with no matching data (`MAX(DimDate[Date])` returning a date beyond data range)
3. Fix by anchoring to as-of-date (Pattern 3) or wrapping in `COALESCE([Measure], 0)` if you want to display 0 instead
