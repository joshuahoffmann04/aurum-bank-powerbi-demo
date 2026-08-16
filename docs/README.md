# Aurum Bank — Architektur-Dokumentation

Vollständige technische Dokumentation des Power BI Demo-Reports der **Aurum Private & Commercial Bank**.

## Inhaltsverzeichnis

- [Überblick](#überblick)
- [PBIP-Projektstruktur](#pbip-projektstruktur)
- [Medallion-Architektur](#medallion-architektur)
- [Semantisches Modell](#semantisches-modell)
- [DAX-Maßnahmen](#dax-maßnahmen)
- [Report-Seiten](#report-seiten)
- [Design-System](#design-system)
- [Daten aktualisieren](#daten-aktualisieren)

---

## Überblick

Das Projekt demonstriert eine vollständige, produktionsreife Power BI-Lösung:

| Schicht | Technologie | Beschreibung |
|---------|-------------|--------------|
| Rohdaten | Python + Faker | Deterministischer Generator, `data/AurumBank_RawData.xlsx` |
| Datenvorbereitung | Power Query M (PBIP) | Medallion Bronze/Silver, 26 Ausdrücke |
| Semantisches Modell | TMDL (PBIP) | Star-Schema, 13 Tabellen, 16 Beziehungen |
| Kennzahlen | DAX | 31 Maßnahmen in 7 Display-Ordnern |
| Report | PBIR (PBIP) | 7 Seiten, ~128 Visuals, einheitliches Design |

**Zeitraum der Daten:** 2019–2027 (generiert, kein echter Datensatz)

---

## PBIP-Projektstruktur

PBIP (Power BI Project) ist das git-versionierbare Format von Microsoft. Alle Artefakte werden als Textdateien gespeichert.

```
src/AurumBank/
├── AurumBank.pbip                     ← Projektdatei, in Desktop öffnen
├── AurumBank.SemanticModel/
│   ├── definition.pbism               ← Modell-Metadaten (version 4.0)
│   └── definition/
│       ├── model.tmdl                 ← Modellkonfiguration (Locale, etc.)
│       ├── database.tmdl              ← Datenbankdefinition
│       ├── expressions.tmdl           ← Alle M-Ausdrücke (Bronze + Silver)
│       ├── relationships.tmdl         ← Alle 16 Beziehungen
│       ├── cultures/de-DE.tmdl        ← Deutsche Übersetzungen
│       └── tables/                    ← Eine .tmdl-Datei pro Tabelle
│           ├── DimDate.tmdl
│           ├── DimCustomer.tmdl
│           ├── ... (8 Dimensionen + 5 Facts)
│           └── _Measures.tmdl         ← Alle 31 DAX-Maßnahmen
└── AurumBank.Report/
    ├── definition.pbir                ← Report-Metadaten (version 4.0)
    └── definition/
        ├── report.json                ← Theme, globale Einstellungen
        ├── pages/
        │   ├── pages.json             ← Seitenreihenfolge
        │   └── 01_Overview/           ← Beispiel-Seitenordner
        │       ├── page.json          ← Seitenmetadaten
        │       └── visuals/           ← Ein Unterordner pro Visual
        │           └── kpi_bilanzsumme/
        │               └── visual.json
        └── bookmarks/
            ├── bookmarks.json
            └── reset_filters.json
```

### Warum PBIP?

- **Git-Versionierung:** Jede Änderung am Modell oder Report ist als Diff sichtbar.
- **Peer Review:** Pull Requests für Report-Änderungen möglich.
- **Automatisierung:** CI/CD-Pipelines können TMDL/PBIR direkt verarbeiten.

---

## Medallion-Architektur

Die Datenvorbereitung folgt dem Medallion-Muster in Power Query, vollständig in `expressions.tmdl` definiert.

### Bronze (Rohdaten-Laden)

Die Bronze-Schicht lädt Excel-Sheets ohne jegliche Transformation. Ein einziger Hilfsfunktionsausdruck `fnLoadSheet` wird für alle 13 Sheets wiederverwendet:

```
bronze_Customers     = fnLoadSheet("Customers")
bronze_Transactions  = fnLoadSheet("Transactions")
bronze_LoanPortfolio = fnLoadSheet("LoanPortfolio")
...
```

**Zweck:** Isoliert das Schema von der Quelle. Wenn die Excel-Quelle durch eine Datenbank ersetzt wird, muss nur Bronze angepasst werden.

### Silver (Bereinigung + Anreicherung)

Die Silver-Schicht enthält die Geschäftslogik: Trimmen von Strings, Hinzufügen von berechneten Spalten, Filtern von Null-Werten.

**Beispiel: `bronze_Customers` → `silver_Customers`**

```m
expression silver_Customers =
    let
        Src = bronze_Customers,
        -- Schritt 1: Leerzeichen am Rand entfernen (Datenqualität)
        Trimmed = Table.TransformColumns(Src, {{"CustomerName", Text.Trim, type text}}),
        -- Schritt 2: Klartext-Statusspalte hinzufügen (Geschäftsregel)
        WithActiveText = Table.AddColumn(Trimmed, "AktivStatus",
            each if [IsActive] then "Aktiv" else "Inaktiv", type text)
    in
        WithActiveText
```

Was dieser Ausdruck macht:
1. `Text.Trim` entfernt führende/nachfolgende Leerzeichen aus `CustomerName` — typisches Datenqualitätsproblem bei Excel-Exporten.
2. `Table.AddColumn` erzeugt eine neue Textspalte `AktivStatus` aus dem booleschen Feld `IsActive`. Diese Klartext-Spalte wird später im Report für Slicers und Bezeichnungen verwendet.

Weitere Silver-Transformationen:
- `silver_GLAccounts`: Berechnet `AccountLevel` (1 = Hauptkonto, 2 = Unterkonto) aus `AccountParent IS NULL`.
- `silver_Transactions`: Fügt `Vorzeichen` ("Zufluss"/"Abfluss") aus dem Vorzeichen des Betrags hinzu.
- `silver_LoanPortfolio`: Fügt `NPLKennzeichen` ("NPL"/"Performing") aus dem booleschen `IsNonPerforming` hinzu.
- `silver_Branches`: Trimmt `City` und `Region`.

### Gold (Dimensionen und Fakttabellen)

Die Gold-Schicht ist in den Tabellen-Partitionen der TMDL-Dateien implementiert. Jede Tabelle konsumiert die entsprechende Silver-Quelle und:
1. Typisiert alle Spalten explizit (`Table.TransformColumnTypes`)
2. Wählt nur die benötigten Spalten aus (`Table.SelectColumns`)
3. Benennt Spalten in Deutsche Anzeigenamen um (über TMDL `column`-Eigenschaften)

---

## Semantisches Modell

Vollständige Beschreibung in [data-model.md](data-model.md).

**Kurzübersicht:**

- **8 Dimensionstabellen:** DimDate, DimCustomer, DimSegment, DimProduct, DimAccount, DimBranch, DimEmployee, DimIndustry
- **5 Fakttabellen:** FactGL, FactTransactions, FactLoanPortfolio, FactAuM, FactRiskMetrics
- **16 Beziehungen:** Alle n:1, Standard-Einzelrichtung (außer FactTransactions↔DimCustomer: bidirektional für Segmentfilterung)

---

## DAX-Maßnahmen

Alle 31 Maßnahmen dokumentiert in [measures-glossary.md](measures-glossary.md).

**Display-Ordner:**

| Ordner | Anzahl | Thema |
|--------|--------|-------|
| 01 Base | 4 | Bilanzkennzahlen (Bilanzsumme, EK, RWA, Einlagen) |
| 02 GuV | 7 | Gewinn- und Verlustrechnung, Rentabilität |
| 03 Retail | 6 | Privatkunden, Transaktionen |
| 04 Corporate | 3 | Firmenkredit, NPL-Analyse |
| 05 Wealth | 3 | Assets under Management |
| 06 Risk | 4 | Regulatorische Quoten (CET1, LCR, NSFR) |
| 07 Time Intelligence | 4 | YoY, YTD, LTM Berechnungen |

---

## Report-Seiten

| # | Seite | Deutsch | Kernfrage |
|---|-------|---------|-----------|
| 1 | 01_Overview | Executive Overview | Wie steht die Bank insgesamt da? |
| 2 | 02_GuV | Gewinn & Verlust | Wie entwickelt sich das Ergebnis? |
| 3 | 03_Retail | Retail Banking | Wie wächst das Privatkundengeschäft? |
| 4 | 04_Corporate | Corporate Banking | Wie riskant ist das Kreditbuch? |
| 5 | 05_Wealth | Wealth Management | Wie entwickeln sich die verwalteten Vermögen? |
| 6 | 06_Risiko | Risikoübersicht | Sind die regulatorischen Quoten im grünen Bereich? |
| 7 | 07_Details | Detailansicht | Transaktionsebene, Drilldown |

### Seitenstruktur (alle Seiten identisch)

Jede Seite folgt demselben Layout-Template:
- **Header-Balken** (oben): Seitenname + Bankname
- **Sidebar** (links): Navigation mit sieben Schaltflächen für alle Seiten
- **Aurum-Logo** (Sidebar-Kopf)
- **Content-Bereich** (rechts): seitenspezifische Visuals
- **Footer** (unten): Datenstand, Disclaimer

### Seite 1: Executive Overview

KPI-Cards (Bilanzsumme, RoE, CIR, CET1, AuM, Kreditvolumen), Trendlinie GuV, Donut-Chart Segmentverteilung, Kartenvisual Filialstandorte, Zeitraum-Slicer.

### Seite 2: Gewinn & Verlust

Wasserfalldiagramm GuV-Brücke, YoY-Balkenvergleich, Treemap Kostenstruktur, Trendlinie CIR, Karten für aktuellen CIR und Ergebnis YTD.

### Seite 3: Retail Banking

KPI-Cards (Neukunden LTM, aktive Kunden, Kontobestand, Kreditvolumen), Kohortenmatrix, gestapeltes Balkendiagramm Produktmix, Kartenvisual Kreditvergabe nach Region, Flächendiagramm Neukundenwachstum.

### Seite 4: Corporate Banking

KPI-Cards (Firmenkredit-Exposure, NPL-Quote, Top-20-Exposure), Treemap Branchenverteilung, Heatmap Rating × Segment, Tabelle Top-20-Kreditnehmer, Small-Multiples NPL-Entwicklung.

### Seite 5: Wealth Management

KPI-Cards (AuM, Netto-Zufluss, AuM YTD), Flächendiagramm AuM-Entwicklung, Sunburst-Diagramm Asset-Allokation nach Klasse und Segment.

### Seite 6: Risikoübersicht

KPI-Cards (CET1-Quote, LCR, NSFR, RWA-Dichte), Trendlinien für regulatorische Quoten, RWA-Entwicklung, Ampel-Scorecard gegen regulatorische Mindestanforderungen.

### Seite 7: Detailansicht

Drillthrough-Zielpagina, Transaktions- und Kredittabellen auf Einzelbuchungsebene, unterstützt Cross-Filter aus allen anderen Seiten.

---

## Design-System

Das Aurum-Theme basiert auf einem Goldton-Farbpalette:

| Token | Hex | Verwendung |
|-------|-----|------------|
| Aurum Gold | `#C8A951` | Primärfarbe, Akzente, aktive Nav-Buttons |
| Aurum Dunkel | `#1A1A2E` | Hintergründe, Header, Sidebar |
| Aurum Mittel | `#16213E` | Card-Hintergründe |
| Aurum Hell | `#0F3460` | Sekundäre Flächen |
| Weiß | `#FFFFFF` | Text auf dunklem Hintergrund |
| Text Grau | `#E0E0E0` | Sekundärer Text |

Das Theme-JSON liegt unter `assets/` und ist in `report.json` referenziert.

---

## Daten aktualisieren

### Schritt 1: Rohdaten regenerieren (optional)

Die Excel-Datei ist bereits im Repository. Um neue Daten zu generieren:

```bash
pip install -r requirements.txt
python -m src.generate_data
```

Der Generator ist deterministisch (fester `random.seed`), d.h. gleiche Eingabe → gleiche Ausgabe.

### Schritt 2: Power BI Desktop aktualisieren

1. `src/AurumBank/AurumBank.pbip` öffnen
2. Im Menü: **Start → Alle aktualisieren**
3. Power Query lädt automatisch alle Bronze → Silver → Gold-Schichten neu

### Schritt 3: Pfad anpassen (bei Bedarf)

Der Quellpfad ist als M-Parameter `SourcePath` definiert (`expressions.tmdl`). Bei Bedarf in Power BI Desktop anpassen: **Start → Daten transformieren → Parameter verwalten**.
