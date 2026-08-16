# Aurum Bank — Executive Power BI Demo

> Ein produktionsreifer Power BI Demo-Report für die fiktive **Aurum Private & Commercial Bank**, komplett als git-versionierbares PBIP-Projekt entwickelt. Zeigt, was mit modernem Power BI möglich ist — Medallion-Architektur, Star-Schema, 40+ DAX-Measures, sieben professionell gestaltete Report-Seiten mit einheitlichem Design-System.

**Technologie**: PBIP (Power BI Project Format · Jan 2025 GA) · TMDL Semantic Model · PBIR-Enhanced Report · Power Query M · DAX · Python (Datengenerierung)
**Sprache**: Frontend deutsch · Code & Doku englisch
**Design**: Aurum-Brand mit Anthrazit + Champagner-Gold, einheitliches 4-Spalten-Grid über alle Seiten

---

## Der Report auf einen Blick

**7 Seiten** mit **190 Visuals** — komplett hand-kodiert aus TMDL + PBIR-JSON, keine Desktop-Klickerei:

| Seite | Fokus | Key-Visuals |
|---|---|---|
| **Übersicht** | C-Level KPIs | 6 KPI-Karten, GuV-Trend, Segment-Split, Region-Balken |
| **GuV & Ertragslage** | Ergebnisrechnung | GuV-Wasserfall, CIR-Trend, Jahresvergleich |
| **Retail Banking** | Privatkunden | Altersgruppen-Cohorten, Produktmix, Regional-Karte |
| **Corporate Banking** | Firmen & Risiko | Branchen-Exposure, Rating-Verteilung, NPL-Trend |
| **Wealth Management** | Vermögensverwaltung | AuM-Entwicklung, Anlageklassen-Donut, Berater-Ranking |
| **Risiko & Regulatorik** | Basel III | 3 Gauges (CET1/LCR/NSFR), Puffer-Metriken, Trend-Linien |
| **Details & Drill-Through** | Einzelvorgänge | 4 Slicer, Transaktions-Tabelle, Drill-Through-Ziel |

### Navigation-Sidebar
Auf jeder Seite links: dunkles Panel mit Aurum-Badge, 7 klickbaren Nav-Buttons (aktive Seite gold-highlighted), Footer mit Stand-Datum. Realisiert über `actionButton`-Visuals mit `PageNavigation`.

### Semantisches Modell
- **13 Tabellen** im Star-Schema (8 Dimensionen + 5 Fakten + 1 Measure-Table)
- **16 Relationships** (davon 1 deaktiviert zur Vermeidung von Ambiguity)
- **43 DAX-Measures** in 7 Display-Ordnern
- **26 Power Query M-Expressions** (Bronze/Silver Medallion Layer)

### Datengrundlage
- **10 MB Excel** mit 15.000 Kunden, 75.000 Transaktionen, 42.000 Kredit-Snapshots
- **Deterministisch generiert** via `python -m src.generate_data` (SEED=42 → byte-identisch reproduzierbar)
- **Realistisches Makro-Narrativ** eingebaut: ECB-Zinswende 2022, Kreditstress-Peak Q3/2023, Recovery 2024/25

---

## Warum dieses Projekt

Das ist mein erstes öffentliches Aushängeschild für professionelle Power-BI-Entwicklung im modernen PBIP-Format. Es zeigt:

1. **PBIP als Code** — komplettes Modell und Report als reine Textdateien, git-versioniert, code-review-fähig
2. **Medallion-Architektur** in Power Query (Bronze → Silver → Gold)
3. **Sauberes Star-Schema** ohne Snowflaking-Fallen
4. **Programmatische Report-Generierung** — 190 Visuals aus ~1000 Zeilen Python (siehe [`src/build_report_visuals.py`](src/build_report_visuals.py))
5. **Einheitliches Design-System** — Layout-Konstanten, Farbpalette, Font-Hierarchie über alle Seiten
6. **Wiederverwendbares Wissen** als [Claude Code Skill](.claude/skills/powerbi-pbip-authoring/) konserviert

---

## Quick Start

**Voraussetzungen**
- Power BI Desktop **Januar 2025** oder neuer (für PBIR-Enhanced Support)
- Python 3.11+ (optional, nur wenn du die Rohdaten neu generieren willst)

**Öffnen**
```bash
# 1. Repo klonen
git clone https://github.com/<dein-user>/aurum-bank-powerbi-demo.git
cd aurum-bank-powerbi-demo

# 2. (Optional) Daten neu generieren
pip install -r requirements.txt
python -m src.generate_data

# 3. Power BI Desktop öffnen
# Doppelklick auf: src/AurumBank/AurumBank.pbip
```

**Bekannter Konfigurationspunkt**: Der Excel-Pfad ist in [`src/AurumBank/AurumBank.SemanticModel/definition/expressions.tmdl`](src/AurumBank/AurumBank.SemanticModel/definition/expressions.tmdl) absolut. Für dein Setup einmalig anpassen:
```tmdl
expression SourcePath = "C:\<dein-pfad>\data\AurumBank_RawData.xlsx" meta [...]
```

---

## Architektur

```
data/AurumBank_RawData.xlsx  ← Excel als "Bronze source of truth"
        │
        ▼
Power Query M (Bronze → Silver → Gold Layer)
        │
        ▼
TMDL Semantic Model
├─ 8 Dimensions:  DimDate, DimCustomer, DimBranch, DimEmployee,
│                 DimProduct, DimSegment, DimAccount, DimIndustry
├─ 5 Facts:       FactGL, FactTransactions, FactLoanPortfolio,
│                 FactAuM, FactRiskMetrics
└─ 43 DAX Measures (organized in 7 display folders)
        │
        ▼
PBIR-Enhanced Report
├─ Aurum Custom Theme (JSON)
├─ SVG Logo
├─ Sidebar-Navigation (jede Seite)
└─ 7 Pages · 190 Visuals
```

**Ausführlich**: siehe [`docs/data-model.md`](docs/data-model.md) mit Mermaid-ER-Diagramm und Bronze/Silver Walkthrough.

---

## Projekt-Struktur

```
.
├── data/AurumBank_RawData.xlsx          ← Generierte Rohdaten (10 MB, versioniert)
├── src/
│   ├── generate_data/                   ← Python: deterministische Datengenerierung
│   ├── build_report_visuals.py          ← Python: 190 Visuals aus TMDL/Layout-Constants
│   └── AurumBank/                       ← PBIP-Projekt
│       ├── AurumBank.pbip
│       ├── AurumBank.SemanticModel/     ← TMDL: model, tables, measures, relationships
│       └── AurumBank.Report/            ← PBIR-Enhanced: pages, visuals, theme
├── tests/                               ← pytest: Determinismus + Business Rules
├── docs/
│   ├── README.md                        ← Detaillierte Nutzer-Doku
│   ├── data-model.md                    ← Star-Schema + Bronze/Silver Walkthrough
│   ├── measures-glossary.md             ← Alle Measures erklärt
│   └── report-buildout-guide.md         ← Wie man Visuals in Desktop anlegt
└── .claude/
    └── skills/powerbi-pbip-authoring/   ← Wiederverwendbares Wissen (Claude Skill)
        ├── SKILL.md
        ├── references/                  ← Details zu jedem Aspekt
        └── templates/                   ← Reusable code
```

---

## Wiederverwendbares Wissen: Die Claude Skill

Alles Erfahrungswissen aus diesem Projekt — PBIP-Format, TMDL-Syntax-Fallen, PBIR-Visual-Patterns, DAX-Snapshot-vs-Sum, Layout-System, Debug-Reihenfolge — steckt als **Claude Code Skill** im Ordner [`.claude/skills/powerbi-pbip-authoring/`](.claude/skills/powerbi-pbip-authoring/).

Beim nächsten PBIP-Projekt einfach den Skill-Ordner in `~/.claude/skills/` kopieren oder symlinken — Claude Code weiß dann automatisch, wie PBIP korrekt gebaut wird.

**Enthaltene Referenzen** (alle englisch, tief-technisch):
- [`SKILL.md`](.claude/skills/powerbi-pbip-authoring/SKILL.md) — Skill-Einstieg
- [`pbip-file-structure.md`](.claude/skills/powerbi-pbip-authoring/references/pbip-file-structure.md) — Ordnerlayout & Schema-Versionen
- [`tmdl-authoring.md`](.claude/skills/powerbi-pbip-authoring/references/tmdl-authoring.md) — TMDL-Regeln & Fallstricke
- [`pbir-visuals.md`](.claude/skills/powerbi-pbip-authoring/references/pbir-visuals.md) — Visual JSON pro Typ
- [`dax-measure-patterns.md`](.claude/skills/powerbi-pbip-authoring/references/dax-measure-patterns.md) — Snapshot vs Flow, Time-Intelligence
- [`layout-system.md`](.claude/skills/powerbi-pbip-authoring/references/layout-system.md) — 4-Spalten-Grid
- [`data-generation.md`](.claude/skills/powerbi-pbip-authoring/references/data-generation.md) — Reproduzierbare Dummy-Daten
- [`common-errors.md`](.claude/skills/powerbi-pbip-authoring/references/common-errors.md) — Alle Fehler, alle Fixes

---

## Design-System (Aurum-Brand)

**Farbpalette** (in [`AurumBank.Report/StaticResources/RegisteredResources/AurumBank.json`](src/AurumBank/AurumBank.Report/StaticResources/RegisteredResources/AurumBank.json)):

| Rolle | Hex | Verwendung |
|---|---|---|
| Primary | `#1C1F26` | Anthrazit — Sidebar, Header, Fließtext |
| Secondary | `#C9A961` | Champagner-Gold — Highlights, aktive Nav, Akzente |
| Accent 1 | `#2E5C6E` | Petrol — Sekundäre Chart-Serie |
| Accent 2 | `#E8DCC4` | Beige — Card-Rahmen |
| Positive | `#7A9B76` | Salbei — positive Deltas |
| Negative | `#B85450` | Terrakotta — negative Deltas, NPL |
| Neutral | `#8A8578` | Warmgrau — Sekundär-Text, Gridlines |
| Canvas | `#FAF7F2` | Cremeweiß — Report-Hintergrund |

**Layout-Grid** (in [`src/build_report_visuals.py`](src/build_report_visuals.py)):
- Canvas 1440 × 900
- Sidebar 240 px
- Content-Area x=260..1420, w=1160
- 4-Spalten-Grid: `COL_W = 278px`, `GAP = 15px`
- Standard-Zeilen: `KPI_H=105`, `CHART_H=260`, `CHART_H_LG=285`

---

## Roadmap

Mögliche Ausbaustufen:

- [ ] Bookmark-System für Sidebar-Toggle (auf-/zuklappbar)
- [ ] Custom Tooltips mit Sparkline pro KPI
- [ ] Drill-Through von Overview → Details mit Kunden-/Filial-Kontext
- [ ] Zweite Kultur (`en-US`) für internationale Präsentation
- [ ] Dark-Mode-Variante über Bookmark-Toggle
- [ ] Live-Deployment nach Power BI Service via Fabric Deployment Pipeline
- [ ] Row-Level Security (RLS) für Berater-Sicht auf eigene Kunden

---

## Lizenz

MIT — Nutzung, Adaption, Fork frei erlaubt. Freue mich über Sterne und Feedback.

## Kontakt

Erstellt von **Joshua Hoffmann** · [hoffmann.joshuat@gmail.com](mailto:hoffmann.joshuat@gmail.com)

Der Report wurde vollständig mit [Claude Code](https://claude.com/claude-code) und dem PBIP-Format entwickelt — die Erfahrungen aus dem Aufbau sind als [Claude Skill](.claude/skills/powerbi-pbip-authoring/) für zukünftige Projekte konserviert.
