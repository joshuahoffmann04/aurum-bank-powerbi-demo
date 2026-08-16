# PBIP File Structure

Complete inventory of every file in a working PBIP project, with the exact schema URL and content format for each.

## Full Layout

```
MyProject/
├── MyProject.pbip                     ← Entry point double-clicked by user
├── MyProject.SemanticModel/
│   ├── .platform                      ← Fabric git-integration metadata
│   ├── .pbi/                          ← Desktop-generated cache (gitignore)
│   │   ├── cache.abf                  ← Binary data cache
│   │   ├── editorSettings.json
│   │   └── localSettings.json         ← Contains machine-specific security signature
│   ├── definition.pbism               ← Semantic-model manifest
│   ├── diagramLayout.json             ← Desktop-generated relationship diagram layout
│   └── definition/
│       ├── database.tmdl              ← Compatibility level
│       ├── model.tmdl                 ← Culture, annotations, table order
│       ├── expressions.tmdl           ← Shared Power Query M expressions (Bronze/Silver)
│       ├── relationships.tmdl         ← All relationships
│       ├── cultures/
│       │   └── de-DE.tmdl             ← Locale (empty stub OK)
│       └── tables/
│           ├── DimDate.tmdl           ← One file per table
│           ├── DimCustomer.tmdl
│           ├── FactTransactions.tmdl
│           ├── ...
│           └── _Measures.tmdl         ← Measure-only table
└── MyProject.Report/
    ├── .platform
    ├── .pbi/localSettings.json         ← Gitignore
    ├── definition.pbir                ← Report manifest (references SemanticModel)
    ├── StaticResources/
    │   └── RegisteredResources/       ← Themes AND images all go here (not SharedResources)
    │       ├── MyProject.json         ← Custom theme
    │       └── MyProject_Logo.svg
    └── definition/
        ├── version.json               ← "2.0.0"
        ├── report.json                ← Theme reference, resourcePackages, settings
        ├── bookmarks/                 ← Optional
        │   ├── bookmarks.json
        │   └── <hash>.bookmark.json
        └── pages/
            ├── pages.json             ← pageOrder + activePageName
            └── <20-char-hex-hash>/
                ├── page.json          ← displayName, height, width, displayOption
                └── visuals/
                    └── <name>/         ← e.g. "kpi-bilanzsumme", "line-trend"
                        └── visual.json ← visualType + query + objects + visualContainerObjects
```

## Exact File Contents

### `MyProject.pbip`
```json
{
  "version": "1.0",
  "artifacts": [
    { "report": { "path": "MyProject.Report" } }
  ],
  "settings": { "enableAutoRecovery": true }
}
```

### `MyProject.Report/definition.pbir`
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
  "version": "4.0",
  "datasetReference": {
    "byPath": { "path": "../MyProject.SemanticModel" }
  }
}
```

### `MyProject.SemanticModel/definition.pbism`
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
  "version": "4.0",
  "settings": {}
}
```

**Critical:** `version: "4.0"` selects TMDL mode. `version: "1.0"` selects legacy JSON-based mode and Desktop will demand a `model.bim` file.

### `MyProject.SemanticModel/definition/database.tmdl`
```
database
	compatibilityLevel: 1567
```
The `compatibilityLevel` line MUST be tab-indented (Desktop may bump to 1600).

### `MyProject.SemanticModel/definition/model.tmdl`
```
model Model
	culture: de-DE
	defaultPowerBIDataSourceVersion: powerBI_V3
	sourceQueryCulture: de-DE
	dataAccessOptions
		legacyRedirects
		returnErrorValuesAsNull

	annotation PBI_QueryOrder = ["bronze_X","silver_X","DimX","FactX","_Measures"]
	annotation __PBI_TimeIntelligenceEnabled = 0
```
All properties and annotations MUST be indented with one tab under `model Model`.

### `MyProject.Report/definition/version.json`
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
  "version": "2.0.0"
}
```
Note: `"2.0.0"` here, not `"4.0"`.

### `MyProject.Report/definition/report.json`
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.2.0/schema.json",
  "themeCollection": {
    "customTheme": {
      "name": "MyProject",
      "reportVersionAtImport": {
        "visual": "2.8.0",
        "report": "3.2.0",
        "page": "2.3.1"
      },
      "type": "RegisteredResources"
    }
  },
  "resourcePackages": [
    {
      "name": "RegisteredResources",
      "type": "RegisteredResources",
      "items": [
        { "name": "MyProject", "path": "MyProject.json", "type": "CustomTheme" },
        { "name": "MyProject_Logo", "path": "MyProject_Logo.svg", "type": "Image" }
      ]
    }
  ],
  "settings": {
    "useStylableVisualContainerHeader": true,
    "exportDataMode": "AllowSummarized",
    "defaultDrillFilterOtherVisuals": true,
    "allowChangeFilterTypes": true,
    "allowInlineExploration": true,
    "useEnhancedTooltips": true,
    "useDefaultAggregateDisplayName": true
  }
}
```

### `MyProject.Report/definition/pages/pages.json`
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
  "pageOrder": ["<hash1>", "<hash2>", ...],
  "activePageName": "<hash1>"
}
```

### `MyProject.Report/definition/pages/<hash>/page.json`
```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
  "name": "<hash>",
  "displayName": "Übersicht",
  "displayOption": "FitToPage",
  "height": 900,
  "width": 1440
}
```

## .gitignore Recommendations

```gitignore
# Power BI Desktop cache & machine-specific state
*.pbix
.pbi/
localSettings.json

# Do NOT gitignore .platform (needed for Fabric git integration)
```

## Hash Convention

Deterministic 20-char hex hash for page folder names:
```python
import hashlib
def page_hash(name: str) -> str:
    return hashlib.sha1(name.encode()).hexdigest()[:20]
```

Do not use pageKey ("01_Overview") as folder name — Power BI Desktop expects hex hashes for `pageOrder`/`activePageName` to match folder names.
