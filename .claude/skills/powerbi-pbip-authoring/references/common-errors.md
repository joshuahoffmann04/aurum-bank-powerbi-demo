# Common Errors — Symptoms & Fixes

The exact errors we hit while building Aurum Bank, in the order Power BI Desktop reports them as it loads a project. Fix top-down.

## Layer 1: PBIP Format Detection

### `Cannot read 'model.bim'. Missing required artifact 'model.bim'.`

**Cause:** `.pbism` file has `"version": "1.0"` — signals legacy JSON format, so Desktop demands `model.bim`.

**Fix:** Change `.pbism` to `"version": "4.0"` (TMDL mode).

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
  "version": "4.0",
  "settings": {}
}
```

Also make sure `.pbir` uses `"version": "4.0"` for PBIR-Enhanced report format.

## Layer 2: Report Format Detection

### `Cannot find file 'version.json'.`

**Cause:** PBIR-Enhanced expects `Report/definition/version.json` and Desktop can't find it.

**Fix:** Create the file:
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
  "version": "2.0.0"
}
```

Note: `"2.0.0"` here, unlike the `"4.0"` in `.pbir`/`.pbism`.

### `Cannot read properties of undefined (reading 'visualContainers')` (JavaScript)

**Cause 1:** Visual JSON files are laid out flat as `visuals/name.json` instead of `visuals/name/visual.json`.

**Fix:** Move each `.json` into a subfolder with the same base name:
```
visuals/kpi-bilanzsumme.json      → visuals/kpi-bilanzsumme/visual.json
visuals/chart-pnl-trend.json      → visuals/chart-pnl-trend/visual.json
```

**Cause 2:** Page folder names are readable strings (`01_Overview`) instead of hex hashes. Desktop can't match `pageOrder`.

**Fix:** Rename each page folder to its 20-char SHA1 hash and update `pages.json`:
```python
import hashlib
folder_name = hashlib.sha1("01_Overview".encode()).hexdigest()[:20]  # "db96b1a19564bac2f8ed"
```

## Layer 3: TMDL Parsing

### `Analysefehlertyp: Indentation. Zeile: compatibilityLevel: 1567`

**Cause:** Property is at column 0 instead of tab-indented under its parent object.

**Fix:** Add a tab:
```
database
	compatibilityLevel: 1567    ← Tab-indent
```

### `Analysefehlertyp: InvalidLineType. Detaillierter Fehler: Unerwarteter Zeilentyp: Empty.`

**Cause:** Empty line between a `///` doc-comment and its target object.

**Fix:** Either delete the empty line OR delete the `///` comment entirely (it's not required):
```tmdl
/// Some comment      ← DELETE
                      ← DELETE THIS EMPTY LINE
measure X = ...
```

### `Analysefehlertyp: UnknownKeyword. "meta" ist im aktuellen Kontext kein unterstütztes untergeordnetes Objekt.`

**Cause:** M-language `meta [...]` annotation on its own line after a multi-line expression body — the TMDL parser interprets it as a new object.

**Fix:** Either delete the standalone meta line (it's a cosmetic hint), OR inline it after the M value on the same line:
```tmdl
expression bronze_X = fnLoadSheet("X") meta [PBI_ResultType="Table"]   ← OK: inline
```

### `Die Eigenschaft „description" ist unbekannt und wird in dieser Situation nicht erwartet.`

**Cause:** A `///` doc-comment before an object type that doesn't support description (relationships, expressions).

**Fix:** Delete the `///` lines before those objects.

## Layer 4: Analysis Services Model Instantiation

### `Es gibt mehrdeutige Pfade zwischen "FactAuM" und "DimBranch"`

**Cause:** Fact table can reach a dimension via two active relationship paths. Classic star-schema diamond.

**Fix:** Mark one relationship as `isActive: false`:
```tmdl
relationship DimCustomer_DimBranch
	isActive: false
	fromColumn: DimCustomer.BranchKey
	toColumn: DimBranch.BranchKey
```

Then measures that need the inactive path can use `USERELATIONSHIP()` explicitly.

## Layer 5: Data Refresh

### `Der angegebene Dateipfad muss ein gültiger absoluter Pfad sein.`

**Cause:** M-code `File.Contents()` receives a relative path.

**Fix:** Use absolute path in `expressions.tmdl`:
```tmdl
expression SourcePath = "C:\Users\joshu\OneDrive\Projekte\MyProject\data\Raw.xlsx" meta [IsParameterQuery=true, Type="Text"]
```

Tradeoff: path is machine-specific. For portability, publish to Power BI Service and use a dataflow or shared dataset instead.

## Layer 6: Report Rendering

### KPI card value shows `47,2 Mr...` (truncated)

**Cause:** Card auto-fits font to ~45pt which is too big for the value + unit + narrow card.

**Fix:** Force `labels.fontSize = 28D` on the card object:
```json
"labels": [{
  "properties": {
    "fontSize": {"expr": {"Literal": {"Value": "28D"}}}
  }
}]
```

For mini cards (h < 90px), use 22pt.

### KPI card shows `(Leer)` — empty

**Cause:** Measure returns BLANK. Usually because `MAX(DimDate[Date])` returns 2027 (end of date table) when data only goes to 2025.

**Fix:** Anchor time-intelligence measures to a fixed as-of date:
```dax
Neukunden LTM =
  VAR asOfDate = DATE(2025, 12, 31)
  ...
```

### Trend line chart shows only one data point OR flat line

**Cause:** Measure returns the SAME value for every date context. Common with "latest snapshot" measures used on time-axis charts.

**Fix:** Create a separate "trend" measure that respects date context:
```dax
AuM je Monat = SUM(FactAuM[AuM])   -- Simple: inherits chart's date filter
```

Use the snapshot measure in KPI cards, the trend measure in line/area charts.

### Region bar chart shows all bars same length

**Cause:** Filter context can't reach the fact table because a relationship is deactivated (diamond fix).

**Fix 1:** Group by a direct column on a related table instead:
```
DimCustomer[Region]   (populated at ETL time)  ✓
DimBranch[Region]     (inactive path)          ✗
```

**Fix 2:** Force the relationship in a measure:
```dax
CALCULATE([X], USERELATIONSHIP(DimCustomer[BranchKey], DimBranch[BranchKey]))
```

### Treemap visual is empty

**Cause:** `treemap` visualType is unstable in PBIR-Enhanced format.

**Fix:** Substitute `barChart` sorted descending by value — visually equivalent for most use cases.

### Textbox text truncated or scrollbar appears

**Cause:** Textbox container height too small for the font size, causing top-of-letter clipping (F, E) or overflow.

**Fix:** Give generous height:
- 22pt Segoe UI Light title: h ≥ 65
- 14pt sidebar wordmark: h ≥ 42
- 10pt tagline: h ≥ 30
- 9pt footer (multi-line): h ≥ 60

### Y-axis shows `,5 Mrd. €` instead of `500 Mio. €`

**Cause:** Auto-scale picks Mrd unit but underlying values are fractions of Mrd, showing without leading zero.

**Fix (optional):** Force smaller display unit via `objects.valueAxis`:
```json
"valueAxis": [{
  "properties": {
    "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}},
    "labelPrecision": {"expr": {"Literal": {"Value": "0D"}}}
  }
}]
```
Or accept the auto-format — some users prefer the compact `,5 Mrd`.

## Layer 7: Desktop File-Lock Issues

### Generator script fails with `PermissionError: [WinError 5] Zugriff verweigert`

**Cause:** Power BI Desktop has the PBIP folder open and holds file locks on `.pbi/cache.abf` or visual JSON files.

**Fix:** Close Desktop first, then run the generator:
```bash
# On Windows: File → Close ohne Speichern → run script → reopen .pbip
python src/build_report_visuals.py
```

Alternatively, deletion via `bash rm -rf` sometimes bypasses Windows lock:
```bash
rm -rf src/AurumBank/AurumBank.Report/definition/pages/*/
```

## Layer 8: Desktop-Reserialization Surprises

### After first successful open, Desktop rewrites some files with `lineageTag` GUIDs

This is expected. Desktop adds tracking IDs to measures, columns, tables. **Do not fight this.** When you edit measures programmatically:

- Use targeted `Edit` operations that only touch specific measures
- Preserve the `lineageTag` line if it exists
- Don't rewrite the entire `_Measures.tmdl` from scratch — you'd wipe Desktop's tracking

## The Golden Debugging Loop

1. Open PBIP in Desktop
2. Read the error dialog: `Detaillierter Fehler` + `Dokument` + `Zeilennummer`
3. Fix that one thing (usually one line, one character)
4. Save file(s)
5. **File → Close** in Desktop (Desktop caches!)
6. Reopen PBIP → next error surfaces
7. Repeat

The error progression is deterministic — each fix advances the load pipeline to the next validation stage. Eventually you reach the report-rendering stage and errors become JavaScript-side.
