# TMDL Authoring

TMDL (Tabular Model Definition Language) is whitespace-sensitive like YAML and strict like Kotlin. These rules are unforgiving; violations produce cryptic error messages.

## Rule 1: Tabs Only, No Spaces

Every indentation level MUST use tab characters. One tab per level.

```tmdl
model Model          ← level 0
	culture: de-DE   ← level 1 = 1 tab
	dataAccessOptions
		legacyRedirects  ← level 2 = 2 tabs
```

Mixed tabs+spaces trigger `Analysefehlertyp: Indentation`.

## Rule 2: No Space After Tab Indentation

A common Python-style pattern breaks TMDL:
```tmdl
	Typed = Table.TransformColumnTypes(Silver,
		{{"A", type text},
		 {"B", type text}})   ← LEADING SPACE after tabs → InvalidIndentation
```
Fix: strip the alignment space:
```tmdl
		{{"A", type text},
		{"B", type text}})    ← Tab-only, no alignment
```

## Rule 3: Properties Must Be Indented One Level Deeper Than Parent

```tmdl
database
	compatibilityLevel: 1567    ← tab-indent under database
```

Not indented = interpreted as new top-level declaration:
```tmdl
database
compatibilityLevel: 1567        ← ERROR: unexpected top-level property
```

## Rule 4: `///` Doc-Comments Become `description` — Only on Objects That Support It

```tmdl
/// User dimension
table DimCustomer                ← OK: table supports description
```

But NOT before relationships or expressions:
```tmdl
/// FactGL to DimDate            ← ERROR: SingleColumnRelationship has no description property
relationship FactGL_DimDate
	fromColumn: ...
```

Rule: only use `///` before `table`, `column`, `measure`, `role`, `dataSource`. Never before `relationship`, `expression`, `partition`. When in doubt, delete the `///` line.

## Rule 5: No Empty Lines After `///` Comments

```tmdl
	/// Trend measures

	measure X = ...                ← ERROR: unexpected Empty line type
```

The doc-comment binds to the following object. An empty line breaks the binding. Fix: remove the blank line or delete the comment entirely.

## Rule 6: `meta [...]` in M-Code — On the SAME Line as the Value

The `meta` keyword adds M-language metadata to an expression value. Placement matters:

```tmdl
expression bronze_X = fnLoadSheet("X") meta [PBI_ResultType="Table"]   ← OK: same line
```

But NOT on its own line after a multi-line M block:
```tmdl
expression silver_X =
		let Src = bronze_X, T = ... in T
	meta [PBI_ResultType="Table"]        ← ERROR: 'meta' is not a supported TMDL child object
```

Fix: either inline the meta into the M code's final expression, or delete the standalone meta line (it's only a UI hint, not required).

## Rule 7: Table Structure

```tmdl
table DimCustomer
	lineageTag: ...                              ← Desktop adds this on save

	column CustomerKey                           ← Columns tab-indented under table
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: CustomerKey                ← Source column name (from Excel/query)
		lineageTag: ...

	column Kunde                                 ← Display name (German) at top
		dataType: string
		summarizeBy: none
		sourceColumn: CustomerName                ← English source column name

	partition DimCustomer = m                    ← Partition = data source
		mode: import
		source =
				let
					Silver = silver_Customers,
					Typed = Table.TransformColumnTypes(Silver, {{"CustomerKey", Int64.Type}})
				in
					Typed

	annotation PBI_ResultType = Table            ← Optional annotations at end
```

## Rule 8: Relationships

Simple two-column relationships:
```tmdl
relationship FactGL_DimDate
	fromColumn: FactGL.SnapshotDate
	toColumn: DimDate.Date

relationship DimCustomer_DimBranch
	isActive: false                              ← Inactive relationship (see Rule 9)
	fromColumn: DimCustomer.BranchKey
	toColumn: DimBranch.BranchKey
```

Never add `///` comments before relationships — they don't support description.

## Rule 9: Avoid Ambiguous Paths — Deactivate Diamond Relationships

If a fact table can reach a dimension via two paths, Analysis Services refuses to load with `PFE_XL_USERELATIONSHIP_AMBIGUOUS_PATH`. Example:

- FactAuM → DimCustomer → DimBranch
- FactAuM → DimEmployee → DimBranch

Fix: mark one dim-to-dim relationship as `isActive: false`. The measure that needs it can still use `USERELATIONSHIP()` explicitly. Or route the analysis via a direct column (e.g. `DimCustomer[Region]` if the column exists on both dims).

## Rule 10: `formatString` Uses Neutral (Non-Locale) Format

Even for German-locale reports:
```tmdl
formatString: #.##0 €;-#.##0 €;–              ← Semicolons separate positive/negative/zero
formatString: 0.00%
formatString: +0.0%;-0.0%;0.0%                ← Force sign on positives
```
Do not quote format strings unless they contain special chars. TMDL parses them as identifiers.

## Rule 11: Measures — Multi-Line Syntax

Simple measure:
```tmdl
measure Bilanzsumme = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "1000")
	formatString: #.##0 €;-#.##0 €;–
	displayFolder: 01 Base
	lineageTag: ...
```

Multi-line (use `=` alone, indent the RETURN block):
```tmdl
measure 'Neukunden LTM' =
		VAR asOfDate = DATE(2025, 12, 31)
		VAR firstDay = EDATE(asOfDate, -12) + 1
		RETURN CALCULATE(
			DISTINCTCOUNT(DimCustomer[CustomerKey]),
			DimCustomer[Beitrittsdatum] >= firstDay && DimCustomer[Beitrittsdatum] <= asOfDate
		)
	formatString: #.##0
	displayFolder: 03 Retail
```

- Measure name in single quotes if it contains spaces or German umlauts
- DAX body indented one level deeper than the `measure` line
- Property lines (`formatString`, `displayFolder`, `lineageTag`) at measure indent level

## Rule 12: File Encoding — UTF-8 Without BOM

TMDL files must be UTF-8. BOM (byte-order mark) is optional but Desktop is happier without it. Python `open(path, "w", encoding="utf-8")` produces the correct format.

## Preserving `lineageTag` During Edits

When you edit a TMDL file that Desktop has previously touched, DO NOT rewrite the whole file — you'll wipe the `lineageTag` GUIDs that Desktop uses to track measure/column history across sessions. Use targeted Edit operations that preserve the surrounding structure.

## Debugging TMDL Errors

Every TMDL error message names:
- **Dokument** — the file path (`./tables/_Measures` = `definition/tables/_Measures.tmdl`)
- **Zeilennummer** — 1-based line number
- **Analysefehlertyp** — the parser rule violated (`Indentation`, `UnknownKeyword`, `InvalidLineType`)

Fix that one line, save, retry. The parser is deterministic — once past the reported line, it will hit any next violation on the next line.
