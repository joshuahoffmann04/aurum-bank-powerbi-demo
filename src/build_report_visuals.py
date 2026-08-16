"""Generate PBIR-Enhanced visual JSON files for all 7 report pages.

Uses proven patterns from working reference PBIP. Every visual follows the
exact schema of Microsoft Fabric visualContainer/2.8.0.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "src/AurumBank/AurumBank.Report/definition/pages"

PALETTE = {
    "primary": "#1C1F26",
    "secondary": "#C9A961",
    "accent1": "#2E5C6E",
    "accent2": "#E8DCC4",
    "positive": "#7A9B76",
    "negative": "#B85450",
    "neutral": "#8A8578",
    "canvas": "#FAF7F2",
}

PAGES = [
    ("01_Overview", "Übersicht"),
    ("02_GuV", "GuV & Ertragslage"),
    ("03_Retail", "Retail Banking"),
    ("04_Corporate", "Corporate Banking"),
    ("05_Wealth", "Wealth Management"),
    ("06_Risiko", "Risiko & Regulatorik"),
    ("07_Details", "Details & Drill-Through"),
]


def page_hash(name: str) -> str:
    return hashlib.sha1(name.encode()).hexdigest()[:20]


# -- Literal helpers (PBIR wraps EVERY property value in {expr:{Literal:{Value:"..."}}}) --
def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def lit_str(s):
    return lit(f"'{s}'")


def lit_bool(b):
    return lit("true" if b else "false")


def lit_dbl(x):
    return lit(f"{x}D")


def lit_long(x):
    return lit(f"{x}L")


def solid_color(hex_color):
    return {"solid": {"color": lit_str(hex_color)}}


VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json"


def textbox(name, x, y, width, height, z, text, font_size_pt, color, font_family="Segoe UI", align="left",
            bg_color=None, tab_order=1000, bold=False):
    text_style = {
        "fontFamily": font_family,
        "fontSize": f"{font_size_pt}pt",
        "color": color,
    }
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [{
                    "properties": {
                        "paragraphs": [{
                            "textRuns": [{"value": text, "textStyle": text_style}],
                            "horizontalTextAlignment": align,
                        }]
                    }
                }]
            }
        }
    }
    if bg_color:
        v["visual"]["visualContainerObjects"] = {
            "background": [{
                "properties": {
                    "show": lit_bool(True),
                    "color": solid_color(bg_color),
                    "transparency": lit_dbl(0),
                }
            }]
        }
    return v


def shape_rect(name, x, y, width, height, z, fill_color, tab_order=100):
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "basicShape",
            "objects": {
                "shape": [{
                    "properties": {
                        "shapeType": lit_str("rectangle"),
                        "tileShape": lit_bool(False),
                    }
                }],
                "fill": [{
                    "properties": {
                        "show": lit_bool(True),
                        "fillColor": solid_color(fill_color),
                        "transparency": lit_dbl(0),
                    }
                }],
                "line": [{
                    "properties": {
                        "show": lit_bool(False),
                    }
                }],
            }
        }
    }


def image_visual(name, x, y, width, height, z, image_name, tab_order=1010):
    """Image visual referencing a RegisteredResource."""
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "image",
            "objects": {
                "general": [{
                    "properties": {
                        "imageUrl": lit_str(image_name),
                        "imageScalingType": lit_str("Fit"),
                    }
                }]
            }
        }
    }


def card(name, x, y, width, height, z, measure_name, title_text, entity="_Measures",
         display_units="0", precision=None, tab_order=2000):
    """KPI card visual bound to a measure. display_units: 0=auto, 1=none, 1000=thousands, 1000000=millions,
    1000000000=billions.
    """
    labels_props = {"labelDisplayUnits": lit_dbl(display_units)}
    if precision is not None:
        labels_props["labelPrecision"] = lit_dbl(precision)

    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "card",
            "query": {
                "queryState": {
                    "Values": {
                        "projections": [{
                            "field": {
                                "Measure": {
                                    "Expression": {"SourceRef": {"Entity": entity}},
                                    "Property": measure_name,
                                }
                            },
                            "queryRef": f"{entity}.{measure_name}",
                            "nativeQueryRef": measure_name,
                            "active": True,
                        }]
                    }
                }
            },
            "objects": {
                "labels": [{"properties": labels_props}],
                "categoryLabels": [{"properties": {"show": lit_bool(False)}}],
            },
            "visualContainerObjects": {
                "title": [{
                    "properties": {
                        "show": lit_bool(True),
                        "text": lit_str(title_text),
                        "background": solid_color(PALETTE["primary"]),
                        "fontColor": solid_color(PALETTE["secondary"]),
                        "alignment": lit_str("left"),
                    }
                }],
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
                "dropShadow": [{"properties": {"show": lit_bool(False)}}],
            }
        }
    }


def line_chart(name, x, y, width, height, z, category_entity, category_prop,
               value_measures, title_text, tab_order=3000):
    """Simple line chart. value_measures is a list of (entity, measure_name) tuples."""
    y_projs = [{
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": e}},
                "Property": m,
            }
        },
        "queryRef": f"{e}.{m}",
        "nativeQueryRef": m,
        "active": True,
    } for e, m in value_measures]

    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "lineChart",
            "query": {
                "queryState": {
                    "Category": {
                        "projections": [{
                            "field": {
                                "Column": {
                                    "Expression": {"SourceRef": {"Entity": category_entity}},
                                    "Property": category_prop,
                                }
                            },
                            "queryRef": f"{category_entity}.{category_prop}",
                            "nativeQueryRef": category_prop,
                            "active": True,
                        }]
                    },
                    "Y": {"projections": y_projs}
                }
            },
            "visualContainerObjects": {
                "title": [{
                    "properties": {
                        "show": lit_bool(True),
                        "text": lit_str(title_text),
                        "fontColor": solid_color(PALETTE["primary"]),
                        "alignment": lit_str("left"),
                    }
                }],
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
            }
        }
    }


def donut(name, x, y, width, height, z, category_entity, category_prop,
          value_entity, value_measure, title_text, tab_order=3000):
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "donutChart",
            "query": {
                "queryState": {
                    "Category": {
                        "projections": [{
                            "field": {
                                "Column": {
                                    "Expression": {"SourceRef": {"Entity": category_entity}},
                                    "Property": category_prop,
                                }
                            },
                            "queryRef": f"{category_entity}.{category_prop}",
                            "nativeQueryRef": category_prop,
                            "active": True,
                        }]
                    },
                    "Y": {
                        "projections": [{
                            "field": {
                                "Measure": {
                                    "Expression": {"SourceRef": {"Entity": value_entity}},
                                    "Property": value_measure,
                                }
                            },
                            "queryRef": f"{value_entity}.{value_measure}",
                            "nativeQueryRef": value_measure,
                            "active": True,
                        }]
                    }
                }
            },
            "visualContainerObjects": {
                "title": [{
                    "properties": {
                        "show": lit_bool(True),
                        "text": lit_str(title_text),
                        "fontColor": solid_color(PALETTE["primary"]),
                        "alignment": lit_str("left"),
                    }
                }],
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
            }
        }
    }


def bar_chart(name, x, y, width, height, z, category_entity, category_prop,
              value_entity, value_measure, title_text, tab_order=3000):
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "barChart",
            "query": {
                "queryState": {
                    "Category": {
                        "projections": [{
                            "field": {
                                "Column": {
                                    "Expression": {"SourceRef": {"Entity": category_entity}},
                                    "Property": category_prop,
                                }
                            },
                            "queryRef": f"{category_entity}.{category_prop}",
                            "nativeQueryRef": category_prop,
                            "active": True,
                        }]
                    },
                    "Y": {
                        "projections": [{
                            "field": {
                                "Measure": {
                                    "Expression": {"SourceRef": {"Entity": value_entity}},
                                    "Property": value_measure,
                                }
                            },
                            "queryRef": f"{value_entity}.{value_measure}",
                            "nativeQueryRef": value_measure,
                            "active": True,
                        }]
                    }
                }
            },
            "visualContainerObjects": {
                "title": [{
                    "properties": {
                        "show": lit_bool(True),
                        "text": lit_str(title_text),
                        "fontColor": solid_color(PALETTE["primary"]),
                        "alignment": lit_str("left"),
                    }
                }],
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
            }
        }
    }


def column_chart(name, x, y, width, height, z, category_entity, category_prop,
                 value_entity, value_measure, title_text, tab_order=3000):
    v = bar_chart(name, x, y, width, height, z, category_entity, category_prop,
                  value_entity, value_measure, title_text, tab_order)
    v["visual"]["visualType"] = "columnChart"
    return v


def gauge(name, x, y, width, height, z, entity, measure, title_text, tab_order=3000):
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "gauge",
            "query": {
                "queryState": {
                    "Y": {
                        "projections": [{
                            "field": {
                                "Measure": {
                                    "Expression": {"SourceRef": {"Entity": entity}},
                                    "Property": measure,
                                }
                            },
                            "queryRef": f"{entity}.{measure}",
                            "nativeQueryRef": measure,
                            "active": True,
                        }]
                    }
                }
            },
            "visualContainerObjects": {
                "title": [{
                    "properties": {
                        "show": lit_bool(True),
                        "text": lit_str(title_text),
                        "fontColor": solid_color(PALETTE["primary"]),
                        "alignment": lit_str("center"),
                    }
                }],
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
            }
        }
    }


def slicer_year(name, x, y, width, height, z, tab_order=500):
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "slicer",
            "query": {
                "queryState": {
                    "Values": {
                        "projections": [{
                            "field": {
                                "Column": {
                                    "Expression": {"SourceRef": {"Entity": "DimDate"}},
                                    "Property": "Jahr",
                                }
                            },
                            "queryRef": "DimDate.Jahr",
                            "nativeQueryRef": "Jahr",
                            "active": True,
                        }]
                    }
                }
            },
            "objects": {
                "data": [{"properties": {"mode": lit_str("Dropdown")}}],
                "header": [{"properties": {"show": lit_bool(False)}}],
            },
            "visualContainerObjects": {
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
            }
        }
    }


def table_visual(name, x, y, width, height, z, columns, title_text, tab_order=4000):
    """columns: list of (entity, property, is_measure) tuples."""
    projections = []
    for entity, prop, is_measure in columns:
        if is_measure:
            field = {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}
        else:
            field = {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}
        projections.append({
            "field": field,
            "queryRef": f"{entity}.{prop}",
            "nativeQueryRef": prop,
            "active": True,
        })

    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": height, "width": width, "tabOrder": tab_order},
        "visual": {
            "visualType": "tableEx",
            "query": {
                "queryState": {
                    "Values": {"projections": projections}
                }
            },
            "visualContainerObjects": {
                "title": [{
                    "properties": {
                        "show": lit_bool(True),
                        "text": lit_str(title_text),
                        "fontColor": solid_color(PALETTE["primary"]),
                        "alignment": lit_str("left"),
                    }
                }],
                "background": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color("#FFFFFF"),
                        "transparency": lit_dbl(0),
                    }
                }],
                "border": [{
                    "properties": {
                        "show": lit_bool(True),
                        "color": solid_color(PALETTE["accent2"]),
                        "radius": lit_dbl(8),
                    }
                }],
            }
        }
    }


# ------------------ PAGES ------------------

def build_overview():
    """Executive Overview: 6 KPI cards + line chart + donut."""
    visuals = []
    # Header bar
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  Executive Overview", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    # Subtitle
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Aurum Private & Commercial Bank · Stand 31.12.2025", 10,
                                        PALETTE["neutral"], align="left", tab_order=200)))
    # Period slicer
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    # 6 KPI cards, row at y=140, height 110, width 220 each, x = 20, 260, 500, 740, 980, 1220
    kpis = [
        ("card-bilanzsumme", "Bilanzsumme", "Bilanzsumme", 1_000_000_000, 1),
        ("card-roe", "Return on Equity", "Return on Equity", 0, None),
        ("card-cir", "Cost-Income-Ratio", "Cost-Income-Ratio", 0, None),
        ("card-cet1", "CET1-Quote", "CET1-Quote", 0, None),
        ("card-aum", "AuM (Wealth)", "AuM", 1_000_000_000, 1),
        ("card-kredite", "Kredite Retail", "Kreditvolumen Retail", 1_000_000_000, 1),
    ]
    for i, (name, title, measure, du, prec) in enumerate(kpis):
        x = 20 + i * 240
        visuals.append((name, card(name, x, 140, 220, 110, 400 + i, measure, title,
                                   display_units=du, precision=prec, tab_order=400 + i)))

    # Line chart: Monthly Zinsüberschuss + Ergebnis
    visuals.append(("chart-pnl-trend",
                    line_chart("chart-pnl-trend", 20, 270, 940, 300, 500, "DimDate", "JahrMonat",
                               [("_Measures", "Zinsüberschuss"), ("_Measures", "Ergebnis vor Steuern")],
                               "GuV-Entwicklung: Zinsüberschuss und Ergebnis vor Steuern",
                               tab_order=500)))

    # Donut: Transaktionsvolumen by Segment
    visuals.append(("donut-segments",
                    donut("donut-segments", 980, 270, 440, 300, 510, "DimSegment", "Segment",
                          "_Measures", "Transaktionsvolumen",
                          "Transaktionsvolumen nach Segment", tab_order=510)))

    # Bar chart: Aktive Kunden by Region
    visuals.append(("bar-customers-region",
                    bar_chart("bar-customers-region", 20, 590, 940, 290, 520, "DimBranch", "Region",
                              "_Measures", "Aktive Kunden",
                              "Aktive Kunden nach Region", tab_order=520)))

    # Card small: Anzahl Transaktionen
    visuals.append(("card-tx-count",
                    card("card-tx-count", 980, 590, 440, 140, 530, "Anzahl Transaktionen",
                         "Anzahl Transaktionen (LTM)", display_units=1_000_000, precision=1,
                         tab_order=530)))
    # Card small: Kreditvolumen LTM
    visuals.append(("card-kv-ltm",
                    card("card-kv-ltm", 980, 740, 440, 140, 540, "Kreditvolumen LTM",
                         "Kreditvolumen LTM", display_units=1_000_000_000, precision=1,
                         tab_order=540)))
    return visuals


def build_guv():
    visuals = []
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  GuV & Ertragslage", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Ergebnisrechnung und Kostenstruktur · Stand 31.12.2025", 10,
                                        PALETTE["neutral"], tab_order=200)))
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    # 4 KPI cards
    kpis = [
        ("card-zinsueberschuss", "Zinsüberschuss (Jahr)", "Zinsüberschuss", 1_000_000, 1),
        ("card-provisions", "Provisionsüberschuss", "Provisionsüberschuss", 1_000_000, 1),
        ("card-verwaltung", "Verwaltungsaufwand", "Verwaltungsaufwand", 1_000_000, 1),
        ("card-ergebnis", "Ergebnis vor Steuern", "Ergebnis vor Steuern", 1_000_000, 1),
    ]
    for i, (name, title, measure, du, prec) in enumerate(kpis):
        x = 20 + i * 355
        visuals.append((name, card(name, x, 140, 335, 110, 400 + i, measure, title,
                                   display_units=du, precision=prec, tab_order=400 + i)))

    # Column chart: GuV Bausteine by Year
    visuals.append(("chart-pnl-by-year",
                    column_chart("chart-pnl-by-year", 20, 270, 700, 340, 500, "DimDate", "Jahr",
                                 "_Measures", "Ergebnis vor Steuern",
                                 "Ergebnis vor Steuern pro Jahr", tab_order=500)))
    # Line chart: CIR trend
    visuals.append(("chart-cir",
                    line_chart("chart-cir", 740, 270, 680, 340, 510, "DimDate", "JahrMonat",
                               [("_Measures", "Cost-Income-Ratio")],
                               "Cost-Income-Ratio Trend", tab_order=510)))

    # Card: Ergebnis YTD
    visuals.append(("card-ergebnis-ytd",
                    card("card-ergebnis-ytd", 20, 630, 340, 250, 520, "Ergebnis YTD",
                         "Ergebnis YTD", display_units=1_000_000, precision=1, tab_order=520)))
    # Card: CIR aktuell
    visuals.append(("card-cir-current",
                    card("card-cir-current", 380, 630, 340, 250, 530, "Cost-Income-Ratio",
                         "Cost-Income-Ratio aktuell", tab_order=530)))
    # Line chart: Bilanzsumme YoY
    visuals.append(("chart-bilanzsumme-yoy",
                    line_chart("chart-bilanzsumme-yoy", 740, 630, 680, 250, 540, "DimDate", "JahrMonat",
                               [("_Measures", "Bilanzsumme")],
                               "Bilanzsumme Entwicklung", tab_order=540)))
    return visuals


def build_retail():
    visuals = []
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  Retail Banking", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Privatkundengeschäft · Stand 31.12.2025", 10,
                                        PALETTE["neutral"], tab_order=200)))
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    kpis = [
        ("card-neukunden", "Neukunden LTM", "Neukunden LTM", 0, None),
        ("card-aktive", "Aktive Kunden", "Aktive Kunden", 0, None),
        ("card-tx-vol", "Transaktionsvolumen", "Transaktionsvolumen", 1_000_000_000, 1),
        ("card-kv-retail", "Kreditvolumen Retail", "Kreditvolumen Retail", 1_000_000_000, 1),
    ]
    for i, (name, title, measure, du, prec) in enumerate(kpis):
        x = 20 + i * 355
        visuals.append((name, card(name, x, 140, 335, 110, 400 + i, measure, title,
                                   display_units=du, precision=prec, tab_order=400 + i)))

    # Bar: Aktive Kunden by Altersgruppe
    visuals.append(("bar-age",
                    bar_chart("bar-age", 20, 270, 700, 300, 500, "DimCustomer", "Altersgruppe",
                              "_Measures", "Aktive Kunden",
                              "Aktive Kunden nach Altersgruppe", tab_order=500)))
    # Column: Transaktionsvolumen by Produktkategorie
    visuals.append(("col-product",
                    column_chart("col-product", 740, 270, 680, 300, 510, "DimProduct", "Produktkategorie",
                                 "_Measures", "Transaktionsvolumen",
                                 "Transaktionsvolumen nach Produktkategorie", tab_order=510)))
    # Bar: Kreditvolumen by Region
    visuals.append(("bar-region",
                    bar_chart("bar-region", 20, 590, 700, 290, 520, "DimBranch", "Region",
                              "_Measures", "Kreditvolumen Retail",
                              "Kreditvolumen Retail nach Region", tab_order=520)))
    # Line: Neukunden LTM Trend
    visuals.append(("line-newcust",
                    line_chart("line-newcust", 740, 590, 680, 290, 530, "DimDate", "JahrMonat",
                               [("_Measures", "Neukunden LTM")],
                               "Neukunden LTM Entwicklung", tab_order=530)))
    return visuals


def build_corporate():
    visuals = []
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  Corporate Banking", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Firmenkundengeschäft und Kreditrisiko · Stand 31.12.2025", 10,
                                        PALETTE["neutral"], tab_order=200)))
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    kpis = [
        ("card-fk-exposure", "Firmenkredit-Exposure", "Firmenkredit-Exposure", 1_000_000_000, 1),
        ("card-npl", "NPL-Quote", "NPL-Quote", 0, None),
        ("card-top20", "Top-20-Exposure", "Top-20-Exposure", 1_000_000_000, 1),
    ]
    for i, (name, title, measure, du, prec) in enumerate(kpis):
        x = 20 + i * 475
        visuals.append((name, card(name, x, 140, 455, 110, 400 + i, measure, title,
                                   display_units=du, precision=prec, tab_order=400 + i)))

    # Bar: Exposure by Branche
    visuals.append(("bar-industry",
                    bar_chart("bar-industry", 20, 270, 700, 340, 500, "DimIndustry", "Branche",
                              "_Measures", "Firmenkredit-Exposure",
                              "Exposure nach Branche", tab_order=500)))
    # Bar: Exposure by Rating
    visuals.append(("bar-rating",
                    bar_chart("bar-rating", 740, 270, 680, 340, 510, "FactLoanPortfolio", "Rating",
                              "_Measures", "Firmenkredit-Exposure",
                              "Exposure nach Rating", tab_order=510)))
    # Line: NPL-Quote Trend
    visuals.append(("line-npl",
                    line_chart("line-npl", 20, 630, 700, 250, 520, "DimDate", "JahrMonat",
                               [("_Measures", "NPL-Quote")],
                               "NPL-Quote Entwicklung", tab_order=520)))
    # Line: Exposure Trend
    visuals.append(("line-exposure",
                    line_chart("line-exposure", 740, 630, 680, 250, 530, "DimDate", "JahrMonat",
                               [("_Measures", "Firmenkredit-Exposure")],
                               "Exposure Entwicklung", tab_order=530)))
    return visuals


def build_wealth():
    visuals = []
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  Wealth Management", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Vermögensverwaltung und Depot · Stand 31.12.2025", 10,
                                        PALETTE["neutral"], tab_order=200)))
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    kpis = [
        ("card-aum", "AuM (Durchschnitt)", "AuM", 1_000_000_000, 1),
        ("card-inflow", "Netto-Zufluss AuM", "Netto-Zufluss AuM", 1_000_000, 1),
        ("card-aum-ytd", "AuM YTD", "AuM YTD", 1_000_000_000, 1),
    ]
    for i, (name, title, measure, du, prec) in enumerate(kpis):
        x = 20 + i * 475
        visuals.append((name, card(name, x, 140, 455, 110, 400 + i, measure, title,
                                   display_units=du, precision=prec, tab_order=400 + i)))

    # Line: AuM development
    visuals.append(("line-aum",
                    line_chart("line-aum", 20, 270, 700, 340, 500, "DimDate", "JahrMonat",
                               [("_Measures", "AuM")],
                               "AuM Entwicklung", tab_order=500)))
    # Donut: Anlageklasse
    visuals.append(("donut-asset",
                    donut("donut-asset", 740, 270, 680, 340, 510, "FactAuM", "Anlageklasse",
                          "_Measures", "AuM",
                          "AuM nach Anlageklasse", tab_order=510)))
    # Bar: Berater Ranking
    visuals.append(("bar-advisor",
                    bar_chart("bar-advisor", 20, 630, 700, 250, 520, "DimEmployee", "Mitarbeiter",
                              "_Measures", "AuM",
                              "Top-Berater nach AuM", tab_order=520)))
    # Column: Quarterly inflows
    visuals.append(("col-inflow",
                    column_chart("col-inflow", 740, 630, 680, 250, 530, "DimDate", "Quartal",
                                 "_Measures", "Netto-Zufluss AuM",
                                 "Netto-Zuflüsse nach Quartal", tab_order=530)))
    return visuals


def build_risiko():
    visuals = []
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  Risiko & Regulatorik", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Basel-III-Kennzahlen und Risikomessung · Stand 31.12.2025", 10,
                                        PALETTE["neutral"], tab_order=200)))
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    # 3 gauges
    visuals.append(("gauge-cet1",
                    gauge("gauge-cet1", 20, 140, 460, 280, 400, "_Measures", "CET1-Quote",
                          "CET1-Quote", tab_order=400)))
    visuals.append(("gauge-lcr",
                    gauge("gauge-lcr", 500, 140, 460, 280, 401, "_Measures", "LCR",
                          "LCR", tab_order=401)))
    visuals.append(("gauge-nsfr",
                    gauge("gauge-nsfr", 980, 140, 440, 280, 402, "_Measures", "NSFR",
                          "NSFR", tab_order=402)))

    # 2 cards
    visuals.append(("card-rwa",
                    card("card-rwa", 20, 440, 460, 140, 410, "RWA", "RWA",
                         display_units=1_000_000_000, precision=1, tab_order=410)))
    visuals.append(("card-rwa-dichte",
                    card("card-rwa-dichte", 500, 440, 460, 140, 411, "RWA-Dichte", "RWA-Dichte",
                         tab_order=411)))
    visuals.append(("card-eigenkapital",
                    card("card-eigenkapital", 980, 440, 440, 140, 412, "Eigenkapital", "Eigenkapital",
                         display_units=1_000_000_000, precision=1, tab_order=412)))

    # Line: CET1 trend
    visuals.append(("line-cet1",
                    line_chart("line-cet1", 20, 600, 700, 280, 500, "DimDate", "JahrMonat",
                               [("_Measures", "CET1-Quote")],
                               "CET1-Quote Entwicklung", tab_order=500)))
    # Line: LCR + NSFR
    visuals.append(("line-lcr-nsfr",
                    line_chart("line-lcr-nsfr", 740, 600, 680, 280, 510, "DimDate", "JahrMonat",
                               [("_Measures", "LCR"), ("_Measures", "NSFR")],
                               "LCR & NSFR Entwicklung", tab_order=510)))
    return visuals


def build_details():
    visuals = []
    visuals.append(("title-header", textbox("title-header", 0, 0, 1440, 80, 100,
                                            "AURUM  |  Details & Drill-Through", 22,
                                            "#FFFFFF", "Segoe UI Light", "center",
                                            bg_color=PALETTE["primary"], tab_order=100)))
    visuals.append(("subtitle", textbox("subtitle", 20, 90, 1400, 30, 200,
                                        "Transaktionsdetails · gefiltert nach aktueller Auswahl", 10,
                                        PALETTE["neutral"], tab_order=200)))
    visuals.append(("slicer-year", slicer_year("slicer-year", 1220, 90, 200, 40, 300, tab_order=300)))

    # KPI: Transaktionsvolumen selektiert
    visuals.append(("card-tx-vol",
                    card("card-tx-vol", 20, 140, 460, 110, 400, "Transaktionsvolumen",
                         "Transaktionsvolumen", display_units=1_000_000, precision=1,
                         tab_order=400)))
    visuals.append(("card-tx-count",
                    card("card-tx-count", 500, 140, 460, 110, 401, "Anzahl Transaktionen",
                         "Anzahl Transaktionen", display_units=1_000, precision=0,
                         tab_order=401)))
    visuals.append(("card-avg-tx",
                    card("card-avg-tx", 980, 140, 440, 110, 402, "Transaktionsvolumen",
                         "Ø Transaktion", display_units=0, precision=None,
                         tab_order=402)))

    # Transaction table
    columns = [
        ("FactTransactions", "Datum", False),
        ("DimCustomer", "Kunde", False),
        ("DimProduct", "Produkt", False),
        ("DimBranch", "Filiale", False),
        ("FactTransactions", "Kanal", False),
        ("FactTransactions", "Transaktionstyp", False),
        ("_Measures", "Transaktionsvolumen", True),
    ]
    visuals.append(("table-transactions",
                    table_visual("table-transactions", 20, 270, 1400, 610, 500,
                                 columns, "Transaktionsdetails", tab_order=500)))
    return visuals


PAGE_BUILDERS = {
    "01_Overview": build_overview,
    "02_GuV": build_guv,
    "03_Retail": build_retail,
    "04_Corporate": build_corporate,
    "05_Wealth": build_wealth,
    "06_Risiko": build_risiko,
    "07_Details": build_details,
}


def main():
    total = 0
    for page_key, page_disp in PAGES:
        h = page_hash(page_key)
        vdir = BASE / h / "visuals"
        vdir.mkdir(parents=True, exist_ok=True)
        builder = PAGE_BUILDERS[page_key]
        vlist = builder()
        for name, vjson in vlist:
            sub = vdir / name
            sub.mkdir(exist_ok=True)
            with open(sub / "visual.json", "w", encoding="utf-8", newline="\n") as f:
                json.dump(vjson, f, indent=2, ensure_ascii=False)
                f.write("\n")
        print(f"{page_key} ({h}): {len(vlist)} visuals")
        total += len(vlist)
    print(f"\nTotal: {total} visuals across 7 pages")


if __name__ == "__main__":
    main()
