"""Generate PBIR-Enhanced visual JSON files for the Aurum Bank report.

Design:
- Canvas 1440x900
- 240px dark sidebar (#1C1F26) on left with Aurum badge + 7 nav buttons
- Content area: x=260..1420 (1160 wide)
- Every visual gets an altText description explaining its purpose
- KPI cards use auto display units (Power BI picks best)
- Time-intelligence measures anchored to 31.12.2025

Regenerates all pages from scratch. Run after any measure changes.
"""
from __future__ import annotations
import hashlib
import json
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "src/AurumBank/AurumBank.Report/definition/pages"

PALETTE = {
    "primary": "#1C1F26",
    "primary_light": "#2A2E38",  # slightly lighter for active nav
    "secondary": "#C9A961",
    "accent1": "#2E5C6E",
    "accent2": "#E8DCC4",
    "positive": "#7A9B76",
    "negative": "#B85450",
    "neutral": "#8A8578",
    "canvas": "#FAF7F2",
    "card_bg": "#FFFFFF",
    "card_border": "#E8DCC4",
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

NAV_LABELS = [
    ("01_Overview", "Übersicht"),
    ("02_GuV", "GuV"),
    ("03_Retail", "Retail"),
    ("04_Corporate", "Corporate"),
    ("05_Wealth", "Wealth"),
    ("06_Risiko", "Risiko"),
    ("07_Details", "Details"),
]


def page_hash(name: str) -> str:
    return hashlib.sha1(name.encode()).hexdigest()[:20]


# ============= PBIR literal helpers =============
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def lit_str(s): return lit(f"'{s}'")
def lit_bool(b): return lit("true" if b else "false")
def lit_dbl(x): return lit(f"{x}D")
def lit_long(x): return lit(f"{x}L")
def solid_color(hex_color): return {"solid": {"color": lit_str(hex_color)}}

VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json"


# ============= Common containers =============
def container_bg_border(bg=None, border=True, radius=8, border_color=None):
    """Standard card-style background+border for content visuals."""
    out = {}
    out["background"] = [{
        "properties": {
            "show": lit_bool(True),
            "color": solid_color(bg or PALETTE["card_bg"]),
            "transparency": lit_dbl(0),
        }
    }]
    if border:
        out["border"] = [{
            "properties": {
                "show": lit_bool(True),
                "color": solid_color(border_color or PALETTE["card_border"]),
                "radius": lit_dbl(radius),
            }
        }]
    out["dropShadow"] = [{"properties": {"show": lit_bool(False)}}]
    return out


def title_obj(text, color=None, size=11, align="left", bg=None, font_color_override=None):
    props = {
        "show": lit_bool(True),
        "text": lit_str(text),
        "fontColor": solid_color(font_color_override or color or PALETTE["primary"]),
        "alignment": lit_str(align),
        "fontSize": lit_dbl(size),
    }
    if bg:
        props["background"] = solid_color(bg)
    return [{"properties": props}]


# ============= Visual builders =============
def textbox(name, x, y, w, h, z, text, size_pt=11, color="#1C1F26",
            font="Segoe UI", align="left", bg=None, tab_order=1000, bold=False):
    fam = f"{font} Semibold" if bold else font
    text_style = {"fontFamily": fam, "fontSize": f"{size_pt}pt", "color": color}
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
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
    if bg:
        v["visual"]["visualContainerObjects"] = {
            "background": [{
                "properties": {
                    "show": lit_bool(True),
                    "color": solid_color(bg),
                    "transparency": lit_dbl(0),
                }
            }]
        }
    return v


def shape_rect(name, x, y, w, h, z, fill_color, tab_order=100):
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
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
                "line": [{"properties": {"show": lit_bool(False)}}],
            }
        }
    }


def nav_button(name, x, y, w, h, z, label, target_hash, is_active, tab_order=200):
    """Sidebar navigation button."""
    fill = PALETTE["primary_light"] if is_active else PALETTE["primary"]
    text_color = PALETTE["secondary"] if is_active else "#FFFFFF"
    return {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "actionButton",
            "objects": {
                "icon": [{
                    "properties": {"shapeType": lit_str("blank")},
                    "selector": {"id": "default"},
                }],
                "text": [
                    {
                        "properties": {
                            "text": lit_str(label),
                            "fontColor": solid_color(text_color),
                            "verticalAlignment": lit_str("middle"),
                            "horizontalAlignment": lit_str("left"),
                            "leftMargin": lit_long(20),
                            "rightMargin": lit_long(6),
                            "topMargin": lit_long(4),
                            "bottomMargin": lit_long(4),
                            "fontFamily": lit_str("Segoe UI Semibold"),
                            "fontSize": lit_dbl(11),
                        },
                        "selector": {"id": "default"},
                    },
                    {"properties": {"show": lit_bool(True)}},
                ],
                "fill": [
                    {"properties": {"show": lit_bool(True)}},
                    {
                        "properties": {
                            "fillColor": solid_color(fill),
                            "transparency": lit_dbl(0),
                        },
                        "selector": {"id": "default"},
                    },
                ],
                "outline": [{"properties": {"show": lit_bool(False)}}],
            },
            "visualContainerObjects": {
                "visualLink": [{
                    "properties": {
                        "show": lit_bool(True),
                        "type": lit_str("PageNavigation"),
                        "navigationSection": lit_str(target_hash),
                    }
                }],
            }
        }
    }


def _query_measure(entity, prop):
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
        "active": True,
    }


def _query_column(entity, prop):
    return {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
        "active": True,
    }


def card(name, x, y, w, h, z, measure, entity="_Measures", title=None, subtitle=None,
         display_units=0, precision=1, tab_order=2000, title_bg=None,
         title_color=None, alt_text=None, value_font_size=28):
    """KPI card with optional subtitle band and description.

    Default precision=1 for consistent formatting (0 or 1 decimal, never 3).
    Default value_font_size=28pt so long values like '47,2 Mrd €' fit in a 275px card.
    """
    labels_props = {
        "labelDisplayUnits": lit_dbl(display_units),
        "fontSize": lit_dbl(value_font_size),
        "color": solid_color(PALETTE["primary"]),
    }
    if precision is not None:
        labels_props["labelPrecision"] = lit_dbl(precision)

    visual = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "card",
            "query": {
                "queryState": {
                    "Values": {"projections": [_query_measure(entity, measure)]}
                }
            },
            "objects": {
                "labels": [{"properties": labels_props}],
                "categoryLabels": [{"properties": {"show": lit_bool(False)}}],
                "wordWrap": [{"properties": {"show": lit_bool(False)}}],
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(
                    title or measure,
                    bg=title_bg or PALETTE["primary"],
                    font_color_override=title_color or PALETTE["secondary"],
                    size=10, align="left",
                ),
            }
        }
    }
    if alt_text:
        visual["visual"]["objects"]["general"] = [{
            "properties": {"altText": lit_str(alt_text)}
        }]
    return visual


def line_chart(name, x, y, w, h, z, cat_entity, cat_prop, y_measures, title_text,
               alt_text=None, tab_order=3000, small=False):
    """value_measures: list of (entity, measure_name)."""
    y_projs = [_query_measure(e, m) for e, m in y_measures]
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "lineChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [_query_column(cat_entity, cat_prop)]},
                    "Y": {"projections": y_projs},
                }
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def area_chart(name, x, y, w, h, z, cat_entity, cat_prop, y_measures, title_text,
               alt_text=None, tab_order=3000):
    v = line_chart(name, x, y, w, h, z, cat_entity, cat_prop, y_measures, title_text, alt_text, tab_order)
    v["visual"]["visualType"] = "areaChart"
    return v


def bar_chart(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
              title_text, alt_text=None, tab_order=3000):
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "barChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [_query_column(cat_entity, cat_prop)]},
                    "Y": {"projections": [_query_measure(val_entity, val_measure)]},
                }
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def column_chart(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
                 title_text, alt_text=None, tab_order=3000):
    v = bar_chart(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
                  title_text, alt_text, tab_order)
    v["visual"]["visualType"] = "columnChart"
    return v


def donut(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
          title_text, alt_text=None, tab_order=3000):
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "donutChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [_query_column(cat_entity, cat_prop)]},
                    "Y": {"projections": [_query_measure(val_entity, val_measure)]},
                }
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def pie(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
        title_text, alt_text=None, tab_order=3000):
    v = donut(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
              title_text, alt_text, tab_order)
    v["visual"]["visualType"] = "pieChart"
    return v


def gauge(name, x, y, w, h, z, entity, measure, title_text, alt_text=None, tab_order=3000):
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "gauge",
            "query": {
                "queryState": {"Y": {"projections": [_query_measure(entity, measure)]}}
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11, align="center"),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def slicer_col(name, x, y, w, h, z, entity, column, mode="Dropdown", title_text=None,
               tab_order=500):
    """Slicer with optional visible title so it's clear what's being filtered."""
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "slicer",
            "query": {
                "queryState": {"Values": {"projections": [_query_column(entity, column)]}}
            },
            "objects": {
                "data": [{"properties": {"mode": lit_str(mode)}}],
                "header": [{"properties": {"show": lit_bool(False)}}],
                "items": [{"properties": {
                    "fontSize": lit_dbl(11),
                    "verticalAlignment": lit_str("middle"),
                }}],
            },
            "visualContainerObjects": {
                **container_bg_border(),
            },
        }
    }
    if title_text:
        v["visual"]["visualContainerObjects"]["title"] = title_obj(title_text, size=10)
    return v


def table_visual(name, x, y, w, h, z, columns, title_text, alt_text=None, tab_order=4000):
    """columns: list of (entity, prop, is_measure) tuples."""
    projections = []
    for e, p, m in columns:
        projections.append(_query_measure(e, p) if m else _query_column(e, p))
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "tableEx",
            "query": {
                "queryState": {"Values": {"projections": projections}}
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def matrix_visual(name, x, y, w, h, z, rows, cols, values, title_text,
                  alt_text=None, tab_order=4000):
    row_projs = [_query_column(e, p) for e, p in rows]
    col_projs = [_query_column(e, p) for e, p in cols]
    val_projs = [_query_measure(e, m) for e, m in values]
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "pivotTable",
            "query": {
                "queryState": {
                    "Rows": {"projections": row_projs},
                    "Columns": {"projections": col_projs},
                    "Values": {"projections": val_projs},
                }
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def waterfall(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
              title_text, alt_text=None, tab_order=3000):
    v = {
        "$schema": VC_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab_order},
        "visual": {
            "visualType": "waterfallChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [_query_column(cat_entity, cat_prop)]},
                    "Y": {"projections": [_query_measure(val_entity, val_measure)]},
                }
            },
            "visualContainerObjects": {
                **container_bg_border(),
                "title": title_obj(title_text, size=11),
            }
        }
    }
    if alt_text:
        v["visual"]["objects"] = {"general": [{"properties": {"altText": lit_str(alt_text)}}]}
    return v


def treemap(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
            title_text, alt_text=None, tab_order=3000):
    """Treemap fallback: uses barChart because treemap visualType is unstable in PBIR-Enhanced."""
    return bar_chart(name, x, y, w, h, z, cat_entity, cat_prop, val_entity, val_measure,
                     title_text, alt_text, tab_order)


# ============= Sidebar (shared on every page) =============
def build_sidebar(active_page_key, all_page_hashes):
    """Returns list of (name, visual) for the sidebar navigation."""
    visuals = []
    # Sidebar background
    visuals.append(("sidebar-bg", shape_rect("sidebar-bg", 0, 0, 240, 900, 100,
                                             PALETTE["primary"], tab_order=100)))
    # Aurum badge (gold rounded square with "AU"), larger and better positioned
    visuals.append(("sidebar-badge-bg", shape_rect("sidebar-badge-bg", 90, 30, 60, 60, 110,
                                                    PALETTE["secondary"], tab_order=110)))
    visuals.append(("sidebar-badge-text", textbox("sidebar-badge-text", 90, 32, 60, 60, 120,
                                                   "AU", 24, PALETTE["primary"], "Segoe UI Semibold",
                                                   align="center", tab_order=120, bold=True)))
    # Aurum wordmark below badge — extra tall box so ascenders/descenders don't clip
    visuals.append(("sidebar-brand", textbox("sidebar-brand", 5, 100, 230, 42, 130,
                                              "AURUM BANK", 14, "#FFFFFF", "Segoe UI Semibold",
                                              align="center", tab_order=130)))
    visuals.append(("sidebar-tagline", textbox("sidebar-tagline", 5, 148, 230, 32, 131,
                                                "Executive Report", 10, PALETTE["neutral"],
                                                align="center", tab_order=131)))
    # Divider line
    visuals.append(("sidebar-divider", shape_rect("sidebar-divider", 20, 190, 200, 1, 140,
                                                   PALETTE["neutral"], tab_order=140)))

    # 7 nav buttons — start at y=210
    button_y_start = 210
    button_h = 48
    button_gap = 6
    for i, (key, label) in enumerate(NAV_LABELS):
        y = button_y_start + i * (button_h + button_gap)
        active = (key == active_page_key)
        # Active accent gold bar on the left
        if active:
            visuals.append((f"nav-active-{key}",
                            shape_rect(f"nav-active-{key}", 0, y, 4, button_h, 200,
                                       PALETTE["secondary"], tab_order=200 + i * 2)))
        visuals.append((f"nav-{key}",
                        nav_button(f"nav-{key}", 8, y, 220, button_h, 210 + i,
                                   label, all_page_hashes[key], active,
                                   tab_order=210 + i * 2 + 1)))

    # Footer with room for two lines at 10pt
    visuals.append(("sidebar-footer", textbox("sidebar-footer", 5, 810, 230, 80, 150,
                                               "Stand 31.12.2025\n© Aurum Bank AG", 10,
                                               PALETTE["neutral"], align="center", tab_order=150)))
    return visuals


# ============= Page header (shared on every page) =============
def build_page_header(page_title, subtitle):
    visuals = []
    # Header title — very tall box so ascenders (F, E, l, K) don't clip at top
    visuals.append(("page-title", textbox("page-title", 260, 12, 1000, 65, 300,
                                           page_title, 22, PALETTE["primary"],
                                           "Segoe UI Light", tab_order=300)))
    # Header subtitle
    visuals.append(("page-subtitle", textbox("page-subtitle", 260, 80, 1000, 30, 301,
                                              subtitle, 10, PALETTE["neutral"], tab_order=301)))
    return visuals


# ============= PAGES: each returns list of (name, visual) =============

def build_overview(hashes):
    """Executive Overview — 4-column grid layout, consistent 15px gaps."""
    v = []
    v.extend(build_sidebar("01_Overview", hashes))
    v.extend(build_page_header("Executive Overview",
                                "Aurum Private & Commercial Bank · Konsolidierte Kennzahlen zum 31.12.2025"))

    # Layout constants — 4 columns fit 1160px content area with 15px gaps
    CONTENT_X = 260
    CONTENT_W = 1160
    GAP = 15
    COL_W = (CONTENT_W - 3 * GAP) // 4  # 278px per column

    # Row 1: Main KPIs — 4 cards at y=120, h=105
    row1_y = 120
    row1_h = 105
    kpis_row1 = [
        ("Bilanzsumme", "Bilanzsumme", "Gesamtvolumen aller Aktiva zum Stichtag 31.12.2025."),
        ("Return on Equity", "Return on Equity", "Rendite auf das eingesetzte Eigenkapital."),
        ("Cost-Income-Ratio", "Cost-Income-Ratio", "Verwaltungsaufwand geteilt durch Erträge — niedriger ist besser."),
        ("CET1-Quote", "CET1-Quote", "Kernkapitalquote gemäß Basel III. Regulatorischer Floor: 10,5 %."),
    ]
    for i, (short, measure, alt) in enumerate(kpis_row1):
        x = CONTENT_X + i * (COL_W + GAP)
        v.append((f"kpi-r1-{i}",
                  card(f"kpi-r1-{i}", x, row1_y, COL_W, row1_h, 400 + i, measure,
                       title=measure, tab_order=400 + i, alt_text=alt)))

    # Row 2: Secondary KPIs — 4 cards
    row2_y = row1_y + row1_h + GAP
    row2_h = 90
    kpis_row2 = [
        ("AuM", "AuM", "Assets under Management — aktueller Wealth-Bestand zum Stichtag."),
        ("Kreditvolumen", "Kreditvolumen aktuell", "Aktuelle Restschuld über das gesamte Kreditportfolio."),
        ("Aktive Kunden", "Aktive Kunden", "Anzahl derzeit aktiver Kundenbeziehungen."),
        ("Ø Transaktion", "Ø Transaktion", "Durchschnittlicher Betrag einer Einzeltransaktion."),
    ]
    for i, (short, measure, alt) in enumerate(kpis_row2):
        x = CONTENT_X + i * (COL_W + GAP)
        v.append((f"kpi-r2-{i}",
                  card(f"kpi-r2-{i}", x, row2_y, COL_W, row2_h, 410 + i, measure,
                       title=short, tab_order=410 + i, alt_text=alt)))

    # Row 3: Main charts — line (2 cols) + donut (2 cols)
    row3_y = row2_y + row2_h + GAP
    row3_h = 260
    chart_w2 = COL_W * 2 + GAP  # 2 columns wide = 571
    v.append(("chart-pnl-trend",
              line_chart("chart-pnl-trend", CONTENT_X, row3_y, chart_w2, row3_h, 500,
                         "DimDate", "JahrMonat",
                         [("_Measures", "Zinsüberschuss"), ("_Measures", "Ergebnis vor Steuern")],
                         "GuV-Entwicklung: Zinsüberschuss und Ergebnis vor Steuern",
                         alt_text="Monatliche Entwicklung des Zinsüberschusses (Gold) und des Ergebnisses vor Steuern (Petrol) über den gesamten Zeitraum 2021–2025. Zeigt die ECB-Zinswende Mitte 2022 als klaren Wendepunkt.",
                         tab_order=500)))
    v.append(("donut-segments",
              donut("donut-segments", CONTENT_X + chart_w2 + GAP, row3_y, chart_w2, row3_h, 501,
                    "DimSegment", "Segment", "_Measures", "Transaktionsvolumen brutto",
                    "Transaktionsvolumen brutto nach Segment",
                    alt_text="Verteilung des Brutto-Transaktionsvolumens auf die Segmente Retail, Corporate und Wealth. Zeigt den strategischen Mix der Bank.",
                    tab_order=501)))

    # Row 4: Region chart (3 cols) + 2 mini KPIs stacked (1 col)
    row4_y = row3_y + row3_h + GAP
    row4_h = 265  # taller so all regions visible
    chart_w3 = COL_W * 3 + GAP * 2  # 3 columns = 864
    v.append(("bar-region",
              bar_chart("bar-region", CONTENT_X, row4_y, chart_w3, row4_h, 510,
                        "DimCustomer", "Region", "_Measures", "Kreditvolumen Retail aktuell",
                        "Kreditvolumen Retail (aktuell) nach Bundesland",
                        alt_text="Aktueller Retail-Kreditbestand pro Bundesland zum Stichtag 31.12.2025. Zeigt regionale Marktanteile.",
                        tab_order=510)))
    # 3 mini KPIs stacked in the right column
    mini_col_x = CONTENT_X + chart_w3 + GAP
    mini_h = (row4_h - GAP * 2) // 3  # 3 mini cards stacked
    v.append(("mini-tx-brutto",
              card("mini-tx-brutto", mini_col_x, row4_y, COL_W, mini_h, 520,
                   "Transaktionsvolumen brutto",
                   title="Transaktionsvolumen (brutto)", tab_order=520,
                   value_font_size=22,
                   alt_text="Summe aller Transaktionsbeträge in absoluten Werten (Zu- und Abflüsse).")))
    v.append(("mini-tx-count",
              card("mini-tx-count", mini_col_x, row4_y + mini_h + GAP, COL_W, mini_h, 521,
                   "Anzahl Transaktionen",
                   title="Anzahl Transaktionen", tab_order=521,
                   value_font_size=22,
                   alt_text="Gesamtzahl aller ausgeführten Transaktionen.")))
    v.append(("mini-digital",
              card("mini-digital", mini_col_x, row4_y + 2 * (mini_h + GAP), COL_W, mini_h, 522,
                   "Digital-Anteil",
                   title="Digital-Anteil", tab_order=522,
                   value_font_size=22,
                   alt_text="Anteil der Transaktionen über die digitalen Kanäle Online und App.")))
    return v


def build_guv(hashes):
    v = []
    v.extend(build_sidebar("02_GuV", hashes))
    v.extend(build_page_header("GuV & Ertragslage",
                                "Ergebnisrechnung und Kostenstruktur — kumuliert über den gewählten Zeitraum"))

    # 4 KPI cards top
    kpi_y = 120
    kpi_w = 275
    kpi_h = 110
    kpis = [
        ("Zinsüberschuss", "Zinsüberschuss", "Zinserträge abzüglich Zinsaufwendungen — Hauptertragsquelle einer Bank."),
        ("Provisionen", "Provisionsüberschuss", "Provisionserträge abzüglich Provisionsaufwendungen."),
        ("Verwaltung", "Verwaltungsaufwand", "Gesamter operativer Aufwand (Personal, Sach, IT)."),
        ("Ergebnis", "Ergebnis vor Steuern", "Zinsüberschuss + Provisionsüberschuss − Verwaltungsaufwand − Risikovorsorge."),
    ]
    for i, (short, measure, alt) in enumerate(kpis):
        x = 260 + i * (kpi_w + 15)
        v.append((f"kpi-{short.lower()}",
                  card(f"kpi-{short.lower()}", x, kpi_y, kpi_w, kpi_h, 400 + i, measure,
                       title=measure, tab_order=400 + i, alt_text=alt)))

    # Middle: Waterfall + CIR trend
    mid_y = kpi_y + kpi_h + 15
    mid_h = 320
    v.append(("waterfall-gl",
              waterfall("waterfall-gl", 260, mid_y, 700, mid_h, 500,
                        "DimAccount", "Kontobezeichnung", "_Measures", "Ergebnis vor Steuern",
                        "GuV-Wasserfall über die GL-Konten",
                        alt_text="Aufbau des Ergebnisses aus den einzelnen GL-Positionen. Grün = Ertragspositionen, Rot = Kostenpositionen, Gold = Summen.",
                        tab_order=500)))
    v.append(("line-cir",
              line_chart("line-cir", 975, mid_y, 445, mid_h, 510,
                         "DimDate", "JahrMonat", [("_Measures", "Cost-Income-Ratio")],
                         "Cost-Income-Ratio Trend",
                         alt_text="Monatliche Entwicklung der Cost-Income-Ratio. Sinkende Werte zeigen Effizienzgewinne.",
                         tab_order=510)))

    # Bottom row
    bot_y = mid_y + mid_h + 15
    bot_h = 210
    v.append(("col-year",
              column_chart("col-year", 260, bot_y, 460, bot_h, 520,
                           "DimDate", "Jahr", "_Measures", "Ergebnis vor Steuern",
                           "Ergebnis vor Steuern nach Jahr",
                           alt_text="Jahresvergleich des Ergebnisses vor Steuern. Zeigt Wachstumsdynamik.",
                           tab_order=520)))
    v.append(("card-ytd",
              card("card-ytd", 730, bot_y, 230, bot_h, 521, "Ergebnis YTD",
                   title="Ergebnis YTD (2025)", tab_order=521,
                   alt_text="Ergebnis vor Steuern kumuliert seit Jahresbeginn 2025.")))
    v.append(("card-cir-now",
              card("card-cir-now", 970, bot_y, 220, bot_h, 522, "Cost-Income-Ratio",
                   title="CIR aktuell", tab_order=522,
                   alt_text="Cost-Income-Ratio auf Basis der aktuellen Zeitraum-Filter.")))
    v.append(("card-roe-now",
              card("card-roe-now", 1200, bot_y, 220, bot_h, 523, "Return on Equity",
                   title="Return on Equity", tab_order=523,
                   alt_text="Rendite auf das durchschnittliche Eigenkapital.")))
    return v


def build_retail(hashes):
    v = []
    v.extend(build_sidebar("03_Retail", hashes))
    v.extend(build_page_header("Retail Banking",
                                "Privatkundengeschäft — Bestand, Neukundenakquise und Kontoumsätze"))

    # KPI row 4 cards
    kpi_y = 120
    kpi_w = 275
    kpi_h = 100
    kpis = [
        ("Aktive Kunden", "Aktive Kunden", "Anzahl aktiver Privatkunden mit mindestens einem aktiven Produkt."),
        ("Neukunden LTM", "Neukunden LTM", "Neukunden in den letzten 12 Monaten bis 31.12.2025."),
        ("Kredite Retail", "Kreditvolumen Retail", "Aktuelle Restschuld aller Retail-Kredite."),
        ("Digital-Anteil", "Digital-Anteil", "Anteil digitaler Kanäle (Online + App) an allen Transaktionen."),
    ]
    for i, (short, measure, alt) in enumerate(kpis):
        x = 260 + i * (kpi_w + 15)
        v.append((f"kpi-{i}",
                  card(f"kpi-{i}-{short[:6].lower()}", x, kpi_y, kpi_w, kpi_h, 400 + i, measure,
                       title=short, tab_order=400 + i, alt_text=alt)))

    # Middle: cohort matrix + product breakdown
    mid_y = kpi_y + kpi_h + 15
    mid_h = 310
    v.append(("bar-age",
              bar_chart("bar-age", 260, mid_y, 470, mid_h, 500,
                        "DimCustomer", "Altersgruppe", "_Measures", "Aktive Kunden",
                        "Aktive Kunden nach Altersgruppe",
                        alt_text="Verteilung der Kundenbasis auf Altersgruppen — zeigt demografischen Mix.",
                        tab_order=500)))
    v.append(("donut-product",
              donut("donut-product", 740, mid_y, 340, mid_h, 501,
                    "DimProduct", "Produktkategorie",
                    "_Measures", "Transaktionsvolumen brutto",
                    "Volumen nach Produktkategorie",
                    alt_text="Aufteilung des Retail-Transaktionsvolumens auf Produktkategorien.",
                    tab_order=501)))
    v.append(("bar-region",
              bar_chart("bar-region", 1090, mid_y, 330, mid_h, 502,
                        "DimCustomer", "Region", "_Measures", "Kreditvolumen Retail aktuell",
                        "Kreditvolumen (aktuell) nach Region",
                        alt_text="Geografische Verteilung des aktuellen Retail-Kreditvolumens zum Stichtag.",
                        tab_order=502)))

    # Bottom row
    bot_y = mid_y + mid_h + 15
    bot_h = 210
    v.append(("line-neukunden",
              line_chart("line-neukunden", 260, bot_y, 700, bot_h, 510,
                         "DimDate", "JahrMonat", [("_Measures", "Neukunden je Monat")],
                         "Neukunden-Akquise pro Monat",
                         alt_text="Anzahl neuer Kunden, die pro Monat beigetreten sind. Zeigt Akquisitionsdynamik über die Zeit.",
                         tab_order=510)))
    v.append(("line-tx-count",
              line_chart("line-tx-count", 970, bot_y, 450, bot_h, 511,
                         "DimDate", "JahrMonat", [("_Measures", "Anzahl Transaktionen")],
                         "Anzahl Transaktionen im Zeitverlauf",
                         alt_text="Monatliche Anzahl aller Transaktionen — Indikator für Aktivitätsniveau.",
                         tab_order=511)))
    return v


def build_corporate(hashes):
    v = []
    v.extend(build_sidebar("04_Corporate", hashes))
    v.extend(build_page_header("Corporate Banking",
                                "Firmenkundengeschäft, Kreditportfolio und Ausfallrisiko"))

    # KPI row
    kpi_y = 120
    kpi_w = 275
    kpi_h = 110
    kpis = [
        ("Firmenkredit-Exposure", "Firmenkredit-Exposure", "Gesamte Restschuld aller Firmenkredite."),
        ("NPL-Quote", "NPL-Quote", "Non-Performing Loans als Anteil am Gesamtportfolio — kritischer Risikoindikator."),
        ("Anzahl Kredite", "Anzahl Kredite", "Anzahl aktiver Kreditverträge im Bestand."),
        ("Ø Kreditsumme", "Ø Kreditsumme", "Durchschnittliche Restschuld pro Kredit."),
    ]
    for i, (short, measure, alt) in enumerate(kpis):
        x = 260 + i * (kpi_w + 15)
        v.append((f"kpi-{i}",
                  card(f"kpi-{i}-corp", x, kpi_y, kpi_w, kpi_h, 400 + i, measure,
                       title=short, tab_order=400 + i, alt_text=alt)))

    # Middle: industry bar + rating bar (both use latest snapshot so values are correct)
    mid_y = kpi_y + kpi_h + 15
    mid_h = 310
    v.append(("bar-industry",
              bar_chart("bar-industry", 260, mid_y, 580, mid_h, 500,
                        "DimIndustry", "Branche", "_Measures", "Firmenkredit-Exposure aktuell",
                        "Aktuelles Exposure nach Branche",
                        alt_text="Kreditexposure der Bank pro Branche zum Stichtag. Sortiert nach Höhe.",
                        tab_order=500)))
    v.append(("bar-rating",
              bar_chart("bar-rating", 850, mid_y, 570, mid_h, 501,
                        "FactLoanPortfolio", "Rating", "_Measures", "Firmenkredit-Exposure aktuell",
                        "Aktuelles Exposure nach Rating-Klasse",
                        alt_text="Verteilung des Kreditexposures auf Rating-Klassen von AAA bis CCC (aktueller Stand).",
                        tab_order=501)))

    # Bottom: NPL trend + exposure trend + KPI stack
    bot_y = mid_y + mid_h + 15
    bot_h = 210
    v.append(("line-npl",
              line_chart("line-npl", 260, bot_y, 570, bot_h, 510,
                         "DimDate", "JahrMonat", [("_Measures", "NPL-Quote")],
                         "NPL-Quote Entwicklung",
                         alt_text="Monatliche Entwicklung der Non-Performing-Loan-Quote. Anstieg 2023/Q3 sichtbar (Kreditstress-Peak).",
                         tab_order=510)))
    v.append(("line-exposure",
              area_chart("line-exposure", 840, bot_y, 350, bot_h, 511,
                         "DimDate", "JahrMonat", [("_Measures", "Firmenkredit-Exposure")],
                         "Exposure Entwicklung",
                         alt_text="Entwicklung des gesamten Firmenkreditexposures über die Zeit.",
                         tab_order=511)))
    v.append(("card-npl-exp",
              card("card-npl-exp", 1200, bot_y, 220, 100, 512, "NPL-Exposure",
                   title="NPL-Exposure absolut", tab_order=512,
                   alt_text="Absolute Restschuld aller notleidenden Kredite.")))
    v.append(("card-corp-cust",
              card("card-corp-cust", 1200, bot_y + 110, 220, 100, 513, "Corporate-Kunden",
                   title="Corporate-Kunden", tab_order=513,
                   alt_text="Anzahl aktiver Firmenkunden.")))
    return v


def build_wealth(hashes):
    v = []
    v.extend(build_sidebar("05_Wealth", hashes))
    v.extend(build_page_header("Wealth Management",
                                "Vermögensverwaltung, Assets under Management und Berater-Performance"))

    # KPI row
    kpi_y = 120
    kpi_w = 275
    kpi_h = 110
    kpis = [
        ("AuM", "AuM", "Assets under Management — aktueller Gesamtbestand zum letzten Snapshot."),
        ("Wealth-Kunden", "Wealth-Kunden", "Anzahl der Depotkunden mit aktivem Wealth-Mandat."),
        ("Ø AuM/Kunde", "Ø AuM pro Kunde", "Durchschnittliches Depotvolumen pro Kunde."),
        ("YTD-Zufluss", "AuM YTD-Zufluss", "Netto-Zuflüsse in Wealth-Mandate seit Jahresbeginn."),
    ]
    for i, (short, measure, alt) in enumerate(kpis):
        x = 260 + i * (kpi_w + 15)
        v.append((f"kpi-{i}",
                  card(f"kpi-{i}-wea", x, kpi_y, kpi_w, kpi_h, 400 + i, measure,
                       title=short, tab_order=400 + i, alt_text=alt)))

    # Middle: AuM trend + asset allocation (trends use "je Monat", donut uses "je Monat" filtered latest)
    mid_y = kpi_y + kpi_h + 15
    mid_h = 310
    v.append(("area-aum",
              area_chart("area-aum", 260, mid_y, 700, mid_h, 500,
                         "DimDate", "JahrMonat", [("_Measures", "AuM je Monat")],
                         "AuM-Entwicklung",
                         alt_text="Monatliche AuM-Entwicklung. Zeigt Markt-Drawdown 2022 und Recovery 2024/2025.",
                         tab_order=500)))
    v.append(("donut-asset",
              donut("donut-asset", 970, mid_y, 450, mid_h, 501,
                    "FactAuM", "Anlageklasse", "_Measures", "AuM je Monat",
                    "AuM nach Anlageklasse",
                    alt_text="Verteilung der Assets auf Anlageklassen (Aktien, Anleihen, Fonds, Cash, Alternativ).",
                    tab_order=501)))

    # Bottom: advisor ranking + quarterly waterfall
    bot_y = mid_y + mid_h + 15
    bot_h = 210
    v.append(("bar-advisor",
              bar_chart("bar-advisor", 260, bot_y, 700, bot_h, 510,
                        "DimEmployee", "Mitarbeiter", "_Measures", "AuM je Monat",
                        "Top-Berater nach verwaltetem AuM",
                        alt_text="Ranking der Vermögensberater nach verwaltetem AuM. Absteigend sortiert.",
                        tab_order=510)))
    v.append(("waterfall-inflow",
              waterfall("waterfall-inflow", 970, bot_y, 450, bot_h, 511,
                        "DimDate", "Quartal", "_Measures", "Netto-Zufluss AuM",
                        "Netto-Zuflüsse nach Quartal",
                        alt_text="Wasserfall der quartalsweisen Netto-Zuflüsse. Grüne Balken = Zuflüsse, Rote = Abflüsse.",
                        tab_order=511)))
    return v


def build_risiko(hashes):
    v = []
    v.extend(build_sidebar("06_Risiko", hashes))
    v.extend(build_page_header("Risiko & Regulatorik",
                                "Basel-III-Kennzahlen und aufsichtsrechtliche Risikomessung"))

    # 3 Gauges top
    gauge_y = 120
    gauge_w = 385
    gauge_h = 260
    for i, (name, measure, alt) in enumerate([
        ("cet1", "CET1-Quote", "Common Equity Tier 1 Quote — Kernkapital gegen risikogewichtete Aktiva. Reg. Floor 10,5 %."),
        ("lcr", "LCR", "Liquidity Coverage Ratio — hochliquide Aktiva für 30-Tage-Stress. Reg. Floor 100 %."),
        ("nsfr", "NSFR", "Net Stable Funding Ratio — stabile Refinanzierung. Reg. Floor 100 %."),
    ]):
        x = 260 + i * (gauge_w + 5)
        v.append((f"gauge-{name}",
                  gauge(f"gauge-{name}", x, gauge_y, gauge_w, gauge_h, 400 + i,
                        "_Measures", measure, measure,
                        alt_text=alt, tab_order=400 + i)))

    # Middle KPI band
    mid_y = gauge_y + gauge_h + 10
    mid_h = 90
    mid_kpis = [
        ("RWA", "RWA", "Risk Weighted Assets — Bemessungsgröße für Eigenkapitalanforderung."),
        ("RWA-Dichte", "RWA-Dichte", "RWA / Bilanzsumme — Kompaktheit des Risikos."),
        ("CET1 Puffer", "CET1 Puffer", "Puffer der CET1-Quote über dem regulatorischen Floor von 10,5 %."),
        ("Eigenkapital", "Eigenkapital", "Buchmäßiges Eigenkapital der Bank."),
    ]
    mid_w = 275
    for i, (short, measure, alt) in enumerate(mid_kpis):
        x = 260 + i * (mid_w + 15)
        v.append((f"mid-{i}",
                  card(f"mid-{i}-risk", x, mid_y, mid_w, mid_h, 410 + i, measure,
                       title=short, tab_order=410 + i, alt_text=alt)))

    # Bottom trends
    bot_y = mid_y + mid_h + 15
    bot_h = 230
    v.append(("line-cet1",
              line_chart("line-cet1", 260, bot_y, 570, bot_h, 500,
                         "DimDate", "JahrMonat", [("_Measures", "CET1-Quote")],
                         "CET1-Quote Entwicklung",
                         alt_text="Monatliche CET1-Quote. Vergleich zur regulatorischen Mindestanforderung.",
                         tab_order=500)))
    v.append(("line-liq",
              line_chart("line-liq", 840, bot_y, 570, bot_h, 501,
                         "DimDate", "JahrMonat",
                         [("_Measures", "LCR"), ("_Measures", "NSFR")],
                         "LCR & NSFR Entwicklung",
                         alt_text="Kombinierte Entwicklung der beiden Liquiditätskennzahlen LCR und NSFR.",
                         tab_order=501)))
    return v


def build_details(hashes):
    v = []
    v.extend(build_sidebar("07_Details", hashes))
    v.extend(build_page_header("Details & Drill-Through",
                                "Einzelvorgänge — Filterung nach Segment, Jahr, Kanal, Produkt"))

    # KPI row
    kpi_y = 120
    kpi_w = 275
    kpi_h = 100
    v.append(("card-vol-brutto",
              card("card-vol-brutto", 260, kpi_y, kpi_w, kpi_h, 400, "Transaktionsvolumen brutto",
                   title="Volumen (brutto)", tab_order=400,
                   alt_text="Summe der Beträge (absolut) der aktuell gefilterten Transaktionen.")))
    v.append(("card-count",
              card("card-count", 260 + kpi_w + 15, kpi_y, kpi_w, kpi_h, 401, "Anzahl Transaktionen",
                   title="Anzahl", tab_order=401,
                   alt_text="Anzahl der aktuell gefilterten Transaktionen.")))
    v.append(("card-avg",
              card("card-avg", 260 + 2*(kpi_w + 15), kpi_y, kpi_w, kpi_h, 402, "Ø Transaktion",
                   title="Ø Transaktion", tab_order=402,
                   alt_text="Durchschnittlicher Betrag pro Transaktion in der aktuellen Selektion.")))
    v.append(("card-digital-d",
              card("card-digital-d", 260 + 3*(kpi_w + 15), kpi_y, kpi_w, kpi_h, 403, "Digital-Anteil",
                   title="Digital-Anteil", tab_order=403,
                   alt_text="Anteil digitaler Kanäle in der aktuellen Selektion.")))

    # Slicers with visible titles (taller so dropdowns don't clip)
    sl_y = kpi_y + kpi_h + 15
    sl_h = 65
    slicers = [
        ("segment", "DimSegment", "Segment", "Segment filtern"),
        ("year", "DimDate", "Jahr", "Jahr filtern"),
        ("channel", "FactTransactions", "Kanal", "Kanal filtern"),
        ("product", "DimProduct", "Produktkategorie", "Produkt filtern"),
    ]
    sl_w = (kpi_w + 15) * 4 - 15
    sl_each = sl_w // 4
    for i, (name, entity, prop, title) in enumerate(slicers):
        x = 260 + i * (sl_each + 3)
        v.append((f"slicer-{name}",
                  slicer_col(f"slicer-{name}", x, sl_y, sl_each, sl_h, 500 + i,
                             entity, prop, title_text=title, tab_order=500 + i)))

    # Table
    table_y = sl_y + sl_h + 15
    table_h = 900 - table_y - 20
    cols = [
        ("FactTransactions", "Datum", False),
        ("DimCustomer", "Kunde", False),
        ("DimSegment", "Segment", False),
        ("DimProduct", "Produkt", False),
        ("DimBranch", "Filiale", False),
        ("FactTransactions", "Kanal", False),
        ("FactTransactions", "Transaktionstyp", False),
        ("FactTransactions", "Betrag", False),
    ]
    v.append(("table-transactions",
              table_visual("table-transactions", 260, table_y, 1160, table_h, 600,
                           cols, "Transaktionsdetails (Live, gefiltert)",
                           alt_text="Detailtabelle aller Transaktionen — reagiert auf alle Slicer oben und auf Drillthrough-Kontext von anderen Seiten.",
                           tab_order=600)))
    return v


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
    hashes = {k: page_hash(k) for k, _ in PAGES}

    # Wipe old page folders
    for k in hashes.values():
        d = BASE / k
        if d.exists():
            shutil.rmtree(d)

    # Rewrite pages.json
    pages_json = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [hashes[k] for k, _ in PAGES],
        "activePageName": hashes[PAGES[0][0]],
    }
    with open(BASE / "pages.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(pages_json, f, indent=2, ensure_ascii=False)
        f.write("\n")

    total = 0
    for page_key, page_disp in PAGES:
        h = hashes[page_key]
        page_dir = BASE / h
        vdir = page_dir / "visuals"
        vdir.mkdir(parents=True, exist_ok=True)

        # page.json
        page_json = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": h,
            "displayName": page_disp,
            "displayOption": "FitToPage",
            "height": 900,
            "width": 1440,
        }
        with open(page_dir / "page.json", "w", encoding="utf-8", newline="\n") as f:
            json.dump(page_json, f, indent=2, ensure_ascii=False)
            f.write("\n")

        # Visuals
        builder = PAGE_BUILDERS[page_key]
        vlist = builder(hashes)
        for name, vjson in vlist:
            sub = vdir / name
            sub.mkdir(exist_ok=True)
            with open(sub / "visual.json", "w", encoding="utf-8", newline="\n") as f:
                json.dump(vjson, f, indent=2, ensure_ascii=False)
                f.write("\n")
        print(f"{page_key:14} ({h}): {len(vlist):2} visuals")
        total += len(vlist)

    print(f"\nTotal: {total} visuals across 7 pages")


if __name__ == "__main__":
    main()
