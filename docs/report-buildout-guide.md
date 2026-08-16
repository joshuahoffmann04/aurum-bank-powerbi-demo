# Aurum Bank — Report Buildout Guide

Praktische Anleitung, um die 7 leeren Seiten in Power BI Desktop mit Visuals zu füllen. Das Semantic Model (13 Tabellen, 16 Relationships, 31 DAX-Measures) und das Aurum-Theme sind fertig — du musst nur noch die Visuals per Drag & Drop auf die Canvas ziehen.

**Vorgehen für jede Seite:**
1. Seite links im Reiter auswählen
2. Header + Sidebar-Menü kopieren (siehe "Shared Elements" unten) — beim ersten Mal bauen, danach von Seite 1 auf die anderen 6 kopieren
3. Die seitenspezifischen Visuals aus der Tabelle einfügen
4. Theme sorgt für einheitliches Aussehen automatisch

**Canvas-Setup:** Ansicht → Seiten → Seitengröße auf **Benutzerdefiniert 1440 × 900**, Anzeige "An Seite anpassen".

---

## Shared Elements (auf jeder Seite)

### Header (oben, zentriert)
- **Logo** (Bild-Visual, oben links, 24 × 24 bis 216 × 60): Einfügen → Bild → `assets/AurumBank_Logo.svg`
- **Titel** (Textfeld, x=260, y=24, breit 900px): Seitenname, 22pt Segoe UI Light, Farbe `#1C1F26`
- **Untertitel** (Textfeld darunter): "Aurum Private & Commercial Bank · Stand 31.12.2025", 10pt Segoe UI, Farbe `#8A8578`

### Sidebar links (240 × 900, dunkler Hintergrund)
- **Rechteck-Shape** als Hintergrund: Farbe `#1C1F26` (Primary), keine Umrandung
- **7 Button-Visuals** (jeweils 200 × 40, x=20, y-Positionen 100/148/196/244/292/340/388):
  - Aktion → Typ "Seitennavigation" → Zielseite entsprechend
  - Text = deutscher Seitenname ("Übersicht", "GuV", "Retail", "Corporate", "Wealth", "Risiko", "Details")
  - Textfarbe `#C9A961` (Gold), Hintergrund `#1C1F26`, aktive Seite bekommt Hintergrund `#2E5C6E` (Petrol)

### Zeitraum-Slicer (rechts oben, 240 × 80)
- **Slicer** auf `DimDate[Jahr]`
- Orientierung horizontal, Modus "Kachel"
- **Wichtig:** Slicer-Sync aktivieren (Menü Ansicht → Slicer synchronisieren) → alle 7 Seiten checken, damit ein Filter auf allen Seiten wirkt

### Footer (unten, 1156 × 20, y=880)
- **Textfeld**: "Stand: 31.12.2025 · Aurum Private & Commercial Bank · Executive Report · Vertraulich"
- 8pt Segoe UI, Farbe `#8A8578`

---

## Seite 1: Übersicht (01_Overview)

**Landing Page — 6 KPIs oben, 2 große Charts unten, 1 Karte.**

| Position | Visual | Feld / Measure | Anmerkungen |
|---|---|---|---|
| KPI-Reihe (y=110, jeweils 180×110) | Karte | `[Bilanzsumme]` | Anzeige "Mrd. €", 1 Dezimal |
| x=460 | Karte | `[Return on Equity]` | Format 0,00% |
| x=660 | Karte | `[Cost-Income-Ratio]` | Format 0,00% |
| x=860 | Karte | `[CET1-Quote]` | Format 0,00% |
| x=1060 | Karte | `[AuM]` | Anzeige "Mrd. €" |
| x=1260 | Karte | `[Kreditvolumen Retail]` | Anzeige "Mrd. €" |
| x=260, y=250, 760×300 | **Linien- + gestapeltes Säulendiagramm** | Achse: `DimDate[JahrMonat]`, Säulen-Y: `[Zinsüberschuss]`, Linien-Y: `[Ergebnis vor Steuern]` | Titel: "GuV-Entwicklung" |
| x=1040, y=250, 376×300 | **Ringdiagramm** | Legende: `DimSegment[Segment]`, Werte: `[Transaktionsvolumen]` | Farben: Gold/Petrol/Salbei |
| x=260, y=570, 780×300 | **Karte (Map)** | Standort: `DimBranch[Stadt]`, Breitengrad: `[Latitude]`, Längengrad: `[Longitude]`, Größe: `[Anzahl Transaktionen]` | Kartenstil "Graustufen" |

---

## Seite 2: GuV & Ertragslage (02_GuV)

**GuV-Waterfall + YoY-Vergleich + Kostenstruktur.**

| Position | Visual | Feld / Measure |
|---|---|---|
| x=260, y=110, 760×380 | **Wasserfall-Diagramm** | Kategorie: `DimAccount[Kontobezeichnung]`, Y: `[Ergebnis vor Steuern]`. Farben: positiv `#7A9B76`, negativ `#B85450`, Summe `#C9A961` |
| x=260, y=510, 380×360 | **Balkendiagramm (gruppiert)** | Achse: `DimDate[Jahr]`, Werte: `[Ergebnis vor Steuern]`, Farbe nach Delta |
| x=660, y=510, 380×360 | **Treemap** | Kategorie: `DimAccount[Kontobezeichnung]` (Filter: `Kontokategorie = "OpEx"`), Werte: `[Verwaltungsaufwand]` |
| x=1040, y=110, 376×380 | **Liniendiagramm** | Achse: `DimDate[JahrMonat]`, Y: `[Cost-Income-Ratio]` |
| x=1040, y=510, 376×180 | **Karte** | `[Ergebnis YTD]` |
| x=1040, y=690, 376×180 | **Karte** | `[Cost-Income-Ratio]` (aktueller Wert) |

---

## Seite 3: Retail Banking (03_Retail)

**Kundenbestand + Produktmix + Regional-Karte.**

| Position | Visual | Feld / Measure |
|---|---|---|
| KPI-Reihe y=110, jeweils 270×110 | 4× Karte | `[Neukunden LTM]`, `[Aktive Kunden]`, `[Kontobestand Retail]`, `[Kreditvolumen Retail]` |
| x=260, y=240, 580×340 | **Matrix** | Zeilen: `DimCustomer[Altersgruppe]`, Spalten: `DimDate[Jahr]`, Werte: `[Aktive Kunden]` |
| x=860, y=240, 556×340 | **Gestapelte Säulen (100%)** | Achse: `DimDate[Jahr]`, Legende: `DimProduct[Produktkategorie]`, Werte: `[Transaktionsvolumen]` |
| x=260, y=600, 580×280 | **Formatierte Karte (Filled Map)** | Standort: `DimBranch[Region]`, Farbsättigung: `[Kreditvolumen Retail]` |
| x=860, y=600, 556×280 | **Flächendiagramm** | Achse: `DimDate[JahrMonat]`, Y: `[Neukunden LTM]` |

---

## Seite 4: Corporate Banking (04_Corporate)

**Branchen-Exposure + Rating-Heatmap + Top-20-Tabelle + NPL-Trend.**

| Position | Visual | Feld / Measure |
|---|---|---|
| 3× Karte y=110 (je 400×110) | Karten | `[Firmenkredit-Exposure]`, `[NPL-Quote]`, `[Top-20-Exposure]` |
| x=260, y=240, 580×320 | **Treemap** | Kategorie: `DimIndustry[Branche]`, Werte: `[Firmenkredit-Exposure]` |
| x=860, y=240, 556×320 | **Matrix mit Farbskala** | Zeilen: `FactLoanPortfolio[Rating]`, Spalten: `DimDate[Jahr]`, Werte: `[Firmenkredit-Exposure]`, Bedingte Formatierung → Hintergrundfarbe → Farbskala |
| x=260, y=580, 580×300 | **Tabelle** | Spalten: `DimCustomer[Kunde]`, `DimIndustry[Branche]`, `FactLoanPortfolio[Rating]`, `[Firmenkredit-Exposure]`. Filter: Top 20 nach Exposure |
| x=860, y=580, 556×300 | **Liniendiagramm mit kleinen Vielfachen** | Achse: `DimDate[JahrMonat]`, Y: `[NPL-Quote]`, kleine Vielfache: `DimIndustry[Branche]` (Top 4) |

---

## Seite 5: Wealth Management (05_Wealth)

**AuM-Entwicklung + Asset Allocation + Berater-Ranking + Zuflüsse.**

| Position | Visual | Feld / Measure |
|---|---|---|
| 3× Karte y=110 | Karten | `[AuM]`, `[Netto-Zufluss AuM]`, `[AuM YTD]` |
| x=260, y=240, 580×320 | **Flächendiagramm** | Achse: `DimDate[JahrMonat]`, Y: `[AuM]` |
| x=860, y=240, 556×320 | **Ringdiagramm** | Legende: `FactAuM[Anlageklasse]`, Werte: `[AuM]` |
| x=260, y=580, 580×300 | **Balkendiagramm** | Achse: `DimEmployee[Mitarbeiter]` (Filter: Rolle="Vermögensberater"), Werte: `[AuM]`, Sortierung absteigend, Top 15 |
| x=860, y=580, 556×300 | **Wasserfall** | Kategorie: `DimDate[Quartal]`, Y: `[Netto-Zufluss AuM]` |

---

## Seite 6: Risiko & Regulatorik (06_Risiko)

**Gauges für Regulatorik + Trends + Segment-Heatmap.**

| Position | Visual | Feld / Measure |
|---|---|---|
| x=260, y=110, 280×280 | **Messgerät (Gauge)** | Wert: `[CET1-Quote]`, Min 0, Max 0,20, Ziel 0,105 (regulatorischer Floor) |
| x=560, y=110, 280×280 | **Gauge** | Wert: `[LCR]`, Min 0, Max 2,0, Ziel 1,0 |
| x=860, y=110, 280×280 | **Gauge** | Wert: `[NSFR]`, Min 0, Max 1,5, Ziel 1,0 |
| x=1160, y=110, 256×140 | Karte | `[RWA]` |
| x=1160, y=250, 256×140 | Karte | `[RWA-Dichte]` |
| x=260, y=410, 580×460 | **Liniendiagramm mit Referenzlinie** | Achse: `DimDate[JahrMonat]`, Y: `[CET1-Quote]`. Analyseoptionen → Konstante Linie bei 0,105 (regulatorischer Floor), Farbe `#B85450` |
| x=860, y=410, 556×210 | **Liniendiagramm** | Achse: `DimDate[JahrMonat]`, Y: `[LCR]`, `[NSFR]` (beide) |
| x=860, y=630, 556×240 | **Matrix mit Farbskala** | Zeilen: `DimSegment[Segment]`, Spalten: `DimDate[Jahr]`, Werte: `[NPL-Quote]`, Bedingte Formatierung Grün→Rot |

---

## Seite 7: Details & Drill-Through (07_Details)

**Transaktions-Tabelle mit Slicern; ist gleichzeitig Drill-Through-Ziel.**

| Position | Visual | Feld / Measure |
|---|---|---|
| x=260, y=110, 1156×60 | **Textfeld** | "Details — gefiltert nach aktueller Auswahl" |
| 3× Slicer y=190 (je 380×80) | Slicer als Kacheln | `DimSegment[Segment]`, `DimDate[Jahr]`, `FactTransactions[Kanal]` |
| x=260, y=290, 1156×580 | **Tabelle** | Spalten: `FactTransactions[Datum]`, `DimCustomer[Kunde]`, `DimProduct[Produkt]`, `DimBranch[Filiale]`, `FactTransactions[Kanal]`, `FactTransactions[Betrag]`. Sortierung nach Datum absteigend |

**Drill-Through konfigurieren:** In Seiten-Pane rechts → Drillthrough-Filter → `DimCustomer[Kunde]` und `DimBranch[Filiale]` reinziehen → "Als Seite verwenden" aktivieren. Danach kannst du auf anderen Seiten rechtsklick → Drillthrough → Details → Kunde/Filiale wird als Kontext übernommen.

---

## Design-Konsistenz-Checkliste

Nach dem Bauen jeder Seite prüfen:

- [ ] Header, Sidebar und Footer sind auf allen 7 Seiten gleich (Copy&Paste zwischen Seiten via Strg+C/Strg+V)
- [ ] Aktive Sidebar-Button-Position ist mit `#2E5C6E` (Petrol) hinterlegt
- [ ] Alle Titel-Fonts sind Segoe UI Semibold 12pt für Visual-Titel, 22pt Light für Seitentitel
- [ ] Zahlen sind im deutschen Format (1.234,56 € nicht 1,234.56 $)
- [ ] Slicer-Sync ist aktiv für den Zeitraum-Slicer über alle 7 Seiten
- [ ] Visual-Rahmen sind deaktiviert (Format-Pane → Rahmen → Aus)
- [ ] Karten-Hintergrund ist `#FFFFFF` mit dezentem Schatten
- [ ] Report-Canvas-Hintergrund ist `#FAF7F2` (Cremeweiß, vom Theme automatisch)

## Nach dem Bauen

Datei → Speichern (Strg+S). Power BI Desktop serialisiert deine Änderungen zurück in die JSON-Struktur unter `definition/pages/*/visuals/`. Das kannst du dann committen — du hast quasi den `feat(report): page N Visuals`-Commit selbst gemacht, jetzt mit garantiert funktionierendem PBIR-Output.
