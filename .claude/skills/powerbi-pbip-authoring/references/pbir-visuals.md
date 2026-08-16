# PBIR Visual JSON Patterns

Every PBIR-Enhanced visual is a single `visual.json` file inside a `visuals/<name>/` folder. All follow the same envelope:

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json",
  "name": "unique-name-in-page",
  "position": { "x": 260, "y": 120, "z": 400, "height": 105, "width": 278, "tabOrder": 400 },
  "visual": {
    "visualType": "card",           ← determines the visual type
    "query": { ... },                ← data binding (measure/column projections)
    "objects": { ... },              ← type-specific properties (labels, axis, etc)
    "visualContainerObjects": {      ← chrome (title, background, border)
      "title": [...],
      "background": [...],
      "border": [...]
    }
  }
}
```

## Universal Literal-Wrapping

Every property value MUST be wrapped in `{"expr": {"Literal": {"Value": "..."}}}`:

```json
"fontSize": {"expr": {"Literal": {"Value": "11D"}}}
"text":     {"expr": {"Literal": {"Value": "'Bilanzsumme'"}}}
"show":     {"expr": {"Literal": {"Value": "true"}}}
```

Value-string conventions:
- Numbers: append type suffix — `"11D"` (double), `"2000L"` (long int), `"0D"`
- Strings: wrap in single quotes — `"'Bilanzsumme'"` (yes, quotes inside the string)
- Booleans: literal — `"true"` / `"false"`
- Colors: `{"solid": {"color": {"expr": {"Literal": {"Value": "'#C9A961'"}}}}}`

## Query Projections

Measure reference:
```json
{
  "field": {
    "Measure": {
      "Expression": {"SourceRef": {"Entity": "_Measures"}},
      "Property": "Bilanzsumme"
    }
  },
  "queryRef": "_Measures.Bilanzsumme",
  "nativeQueryRef": "Bilanzsumme",
  "active": true
}
```

Column reference:
```json
{
  "field": {
    "Column": {
      "Expression": {"SourceRef": {"Entity": "DimDate"}},
      "Property": "JahrMonat"
    }
  },
  "queryRef": "DimDate.JahrMonat",
  "nativeQueryRef": "JahrMonat",
  "active": true
}
```

## Visual Types That Work Reliably

| Type | `visualType` string | Note |
|---|---|---|
| KPI card | `"card"` | Set `labels.fontSize=28D` to avoid truncation |
| Textbox | `"textbox"` | Use paragraphs/textRuns for styled text |
| Shape rectangle | `"basicShape"` | Requires `shape.shapeType='rectangle'` |
| Image | `"image"` | References `RegisteredResources` |
| Action button | `"actionButton"` | Use `visualLink.type='PageNavigation'` for nav |
| Line chart | `"lineChart"` | Category + Y projections |
| Area chart | `"areaChart"` | Same as line, filled area |
| Bar chart | `"barChart"` | Horizontal bars |
| Column chart | `"columnChart"` | Vertical bars |
| Donut chart | `"donutChart"` | Category + Y |
| Pie chart | `"pieChart"` | Same as donut |
| Waterfall | `"waterfallChart"` | Category + Y (positive/negative/total) |
| Gauge | `"gauge"` | Y only |
| Slicer | `"slicer"` | Set `data.mode='Dropdown'` or `'List'` |
| Table | `"tableEx"` | Values projections list |
| Matrix | `"pivotTable"` | Rows, Columns, Values projections |
| Map | `"map"` / `"filledMap"` | Requires lat/lon/category data categories in TMDL |

## AVOID: `"treemap"` visualType

Treemap sometimes renders empty in PBIR-Enhanced. Fall back to `barChart` sorted by value — visually equivalent for most purposes.

## Card Visual — Full Example

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json",
  "name": "kpi-bilanzsumme",
  "position": {"x": 260, "y": 120, "z": 400, "height": 105, "width": 278, "tabOrder": 400},
  "visual": {
    "visualType": "card",
    "query": {
      "queryState": {
        "Values": {
          "projections": [{
            "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": "Bilanzsumme"}},
            "queryRef": "_Measures.Bilanzsumme",
            "nativeQueryRef": "Bilanzsumme",
            "active": true
          }]
        }
      }
    },
    "objects": {
      "labels": [{
        "properties": {
          "labelDisplayUnits": {"expr": {"Literal": {"Value": "0D"}}},
          "fontSize": {"expr": {"Literal": {"Value": "28D"}}},
          "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#1C1F26'"}}}}},
          "labelPrecision": {"expr": {"Literal": {"Value": "1D"}}}
        }
      }],
      "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
      "wordWrap": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
      "general": [{"properties": {"altText": {"expr": {"Literal": {"Value": "'Aktuelle Bilanzsumme zum Stichtag.'"}}}}}]
    },
    "visualContainerObjects": {
      "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}}, "transparency": {"expr": {"Literal": {"Value": "0D"}}}}}],
      "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E8DCC4'"}}}}}, "radius": {"expr": {"Literal": {"Value": "8D"}}}}}],
      "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "'Bilanzsumme'"}}}, "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#C9A961'"}}}}}, "background": {"solid": {"color": {"expr": {"Literal": {"Value": "'#1C1F26'"}}}}}, "alignment": {"expr": {"Literal": {"Value": "'left'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10D"}}}}}],
      "dropShadow": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]
    }
  }
}
```

Critical for cards:
- `labels.fontSize: 28D` — default is ~45pt which truncates long values in narrow cards
- `categoryLabels.show: false` — hide the raw measure name (the title displays a better label)
- `labels.labelDisplayUnits: 0D` — auto-scale (Power BI picks Mio/Mrd)
- `labels.labelPrecision: 1D` — one decimal, consistent

## Sidebar Navigation Button

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json",
  "name": "nav-01_Overview",
  "position": {"x": 8, "y": 210, "z": 210, "height": 48, "width": 220, "tabOrder": 211},
  "visual": {
    "visualType": "actionButton",
    "objects": {
      "icon": [{"properties": {"shapeType": {"expr": {"Literal": {"Value": "'blank'"}}}}, "selector": {"id": "default"}}],
      "text": [
        {
          "properties": {
            "text": {"expr": {"Literal": {"Value": "'Übersicht'"}}},
            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#C9A961'"}}}}},
            "verticalAlignment": {"expr": {"Literal": {"Value": "'middle'"}}},
            "horizontalAlignment": {"expr": {"Literal": {"Value": "'left'"}}},
            "leftMargin": {"expr": {"Literal": {"Value": "20L"}}},
            "fontFamily": {"expr": {"Literal": {"Value": "'Segoe UI Semibold'"}}},
            "fontSize": {"expr": {"Literal": {"Value": "11D"}}}
          },
          "selector": {"id": "default"}
        },
        {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}}
      ],
      "fill": [
        {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}},
        {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#2A2E38'"}}}}}, "transparency": {"expr": {"Literal": {"Value": "0D"}}}}, "selector": {"id": "default"}}
      ],
      "outline": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]
    },
    "visualContainerObjects": {
      "visualLink": [{
        "properties": {
          "show": {"expr": {"Literal": {"Value": "true"}}},
          "type": {"expr": {"Literal": {"Value": "'PageNavigation'"}}},
          "navigationSection": {"expr": {"Literal": {"Value": "'db96b1a19564bac2f8ed'"}}}
        }
      }]
    }
  }
}
```

Notes:
- The `selector: {"id": "default"}` targets the button's default state (vs hover, pressed)
- Some object arrays (like `text` and `fill`) contain multiple entries: one for the default-state properties, one for the global "show" toggle
- `navigationSection` value = the 20-char hex hash of the target page folder

## Textbox

For a simple styled text label:

```json
{
  "visualType": "textbox",
  "objects": {
    "general": [{
      "properties": {
        "paragraphs": [{
          "textRuns": [{
            "value": "AURUM BANK",
            "textStyle": {
              "fontFamily": "Segoe UI Semibold",
              "fontSize": "14pt",
              "color": "#FFFFFF"
            }
          }],
          "horizontalTextAlignment": "center"
        }]
      }
    }]
  }
}
```

Notes:
- Text goes as raw string (not literal-wrapped) inside `textRuns.value`
- `fontSize` has units (`"14pt"`), not just a number
- `horizontalTextAlignment` is at paragraph level

## Container Chrome — Standard Card Look

```json
"visualContainerObjects": {
  "background": [{"properties": {"show": {"expr":{"Literal":{"Value":"true"}}}, "color": {"solid":{"color":{"expr":{"Literal":{"Value":"'#FFFFFF'"}}}}}, "transparency": {"expr":{"Literal":{"Value":"0D"}}}}}],
  "border":     [{"properties": {"show": {"expr":{"Literal":{"Value":"true"}}}, "color": {"solid":{"color":{"expr":{"Literal":{"Value":"'#E8DCC4'"}}}}}, "radius": {"expr":{"Literal":{"Value":"8D"}}}}}],
  "dropShadow": [{"properties": {"show": {"expr":{"Literal":{"Value":"false"}}}}}]
}
```

## altText (Description)

Add on every visual so hover tooltips explain the content:
```json
"objects": {
  "general": [{"properties": {"altText": {"expr":{"Literal":{"Value":"'Kurze Erklärung was das Visual zeigt.'"}}}}}]
}
```

## The Python Generator Approach

Hand-writing this JSON is painful. The [templates/build_report_visuals.py](../templates/build_report_visuals.py) script wraps every visual type in a Python function. Layout becomes:

```python
v.append(("kpi-bilanzsumme",
          card("kpi-bilanzsumme", CONTENT_X, ROW1_Y, COL_W, KPI_H, 400,
               "Bilanzsumme", title="Bilanzsumme", tab_order=400,
               alt_text="Aktuelle Bilanzsumme zum Stichtag.")))
```

Then a single generator loop writes all 190 visual.json files. Much easier to iterate.
