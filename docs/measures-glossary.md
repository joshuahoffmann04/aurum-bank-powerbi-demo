# DAX-Maßnahmen-Glossar — Aurum Bank

Alle 31 Maßnahmen der Tabelle `_Measures`, gruppiert nach Display-Ordner.
Format: **Anzeigename** / Ordner / DAX-Code / Erklärung auf Deutsch.

---

## 01 Base — Bilanzkennzahlen

Grundlegende Bilanzpositionen, die auf anderen Seiten als Basiswerte verwendet werden.

---

### Bilanzsumme

**Ordner:** 01 Base  
**Format:** `#.##0 €`

```dax
CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "1000")
```

**Erklärung:** Summiert alle Buchungen des Hauptbuchs, die dem Kontocode `1000` zugeordnet sind. Konto 1000 repräsentiert die Gesamtsumme der Aktivseite der Bilanz. Das Ergebnis entspricht der regulatorischen Bilanzsumme der Bank.

**Beispiel:** Wenn im Dezember 2024 alle Buchungen unter Konto 1000 einen Gesamtbetrag von 4,2 Mrd. EUR ergeben, zeigt diese Maßnahme 4.200.000.000 €.

---

### Eigenkapital

**Ordner:** 01 Base  
**Format:** `#.##0 €`

```dax
CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "3000")
```

**Erklärung:** Summiert alle Buchungen unter Konto 3000, dem Eigenkapitalkonto. Das Eigenkapital ist die Differenz zwischen Vermögen und Verbindlichkeiten der Bank und der wichtigste Puffer für Verluste.

---

### RWA

**Ordner:** 01 Base  
**Format:** `#.##0 €`

```dax
AVERAGE(FactRiskMetrics[RWA])
```

**Erklärung:** Berechnet den Durchschnitt der risikogewichteten Aktiva (Risk-Weighted Assets) über den gefilterten Zeitraum. Da `FactRiskMetrics` monatliche Snapshots enthält, liefert `AVERAGE` den repräsentativen Wert für den ausgewählten Zeitraum. RWA ist Grundlage für die Berechnung regulatorischer Kapitalquoten (CET1, RWA-Dichte).

---

### Kundeneinlagen

**Ordner:** 01 Base  
**Format:** `#.##0 €`

```dax
CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontocode] = "2100")
```

**Erklärung:** Summiert alle Buchungen unter Konto 2100 (Einlagen von Kunden auf der Passivseite). Kundeneinlagen sind die primäre Refinanzierungsquelle einer Retail-Bank.

---

## 02 GuV — Gewinn- und Verlustrechnung

Maßnahmen für die Ergebnisrechnung. Aufbauend auf Kontokategorie-Filtern in `DimAccount`.

---

### Zinsüberschuss

**Ordner:** 02 GuV  
**Format:** `#.##0 €`

```dax
VAR interestIncome  = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Interest Income")
VAR interestExpense = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Interest Expense")
RETURN interestIncome - interestExpense
```

**Erklärung:** Berechnet den Zinsüberschuss als Differenz zwischen Zinserträgen und Zinsaufwendungen. Der Zinsüberschuss ist die wichtigste Ertragsquelle einer Universalbank. Positiver Wert bedeutet: Die Bank verdient mehr an Zinsen, als sie zahlt.

---

### Provisionsüberschuss

**Ordner:** 02 GuV  
**Format:** `#.##0 €`

```dax
VAR commissionIncome  = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Commission Income")
VAR commissionExpense = CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Commission Expense")
RETURN commissionIncome - commissionExpense
```

**Erklärung:** Netto-Provisions- und Gebührenertrag der Bank (z.B. aus Wertpapiergeschäft, Zahlungsverkehr, Versicherungsvermittlung). Weniger zinsabhängig als der Zinsüberschuss, daher wichtig für die Diversifikation der Ertragsbasis.

---

### Verwaltungsaufwand

**Ordner:** 02 GuV  
**Format:** `#.##0 €`

```dax
CALCULATE(
    SUM(FactGL[Betrag]),
    DimAccount[Kontokategorie] = "OpEx",
    DimAccount[Elternkonto] = BLANK()
)
```

**Erklärung:** Summiert die betrieblichen Aufwendungen (Operating Expenses), jedoch nur auf der obersten Hierarchieebene (`Elternkonto = BLANK()` entspricht `AccountLevel = 1`). Dies verhindert Doppelzählung, da Unterkonten bereits in ihren Hauptkonten enthalten sind.

---

### Risikovorsorge

**Ordner:** 02 GuV  
**Format:** `#.##0 €`

```dax
CALCULATE(SUM(FactGL[Betrag]), DimAccount[Kontokategorie] = "Risk")
```

**Erklärung:** Wertberichtigungen für Kreditausfälle (Loan Loss Provisions). Hohe Risikovorsorge signalisiert steigende Kreditrisiken im Portfolio. In der GuV-Brücke ist dies ein Abzugsposten vom operativen Ergebnis.

---

### Ergebnis vor Steuern

**Ordner:** 02 GuV  
**Format:** `#.##0 €`

```dax
[Zinsüberschuss] + [Provisionsüberschuss] - [Verwaltungsaufwand] - [Risikovorsorge]
```

**Erklärung:** Das Vorsteuerergebnis ergibt sich aus den Erträgen minus Aufwendungen. Dieser Wert entspricht dem Gewinn vor Körperschaftsteuer. Positive Werte bedeuten Gewinn, negative Verlust.

**GuV-Brücke:**
```
Zinsüberschuss
+ Provisionsüberschuss
- Verwaltungsaufwand
- Risikovorsorge
= Ergebnis vor Steuern
```

---

### Cost-Income-Ratio

**Ordner:** 02 GuV  
**Format:** `0.0%`

```dax
DIVIDE([Verwaltungsaufwand], [Zinsüberschuss] + [Provisionsüberschuss])
```

**Erklärung:** Das Aufwand-Ertrags-Verhältnis (CIR) misst, wie viel Cent Verwaltungskosten je Euro Ertrag anfallen. Ein CIR von 55% bedeutet: 55 Cent Kosten je Euro Erlös. Niedrigerer Wert ist besser. Europäische Universalbanken streben i.d.R. CIR < 60% an. `DIVIDE` verhindert Division-durch-Null-Fehler.

---

### Return on Equity

**Ordner:** 02 GuV  
**Format:** `0.00%`

```dax
DIVIDE([Ergebnis vor Steuern], [Eigenkapital])
```

**Erklärung:** Eigenkapitalrendite — wie viel Gewinn wird je eingesetztem Eigenkapital-Euro erzielt. Regulatorische Mindestanforderung (Kapitalkosten) liegt typischerweise bei 8–12%. Werte darunter bedeuten Wertvernichtung aus Aktionärssicht.

---

## 03 Retail — Privatkundengeschäft

Maßnahmen für die Analyse des Retail-Banking-Segments.

---

### Aktive Kunden

**Ordner:** 03 Retail  
**Format:** `#.##0`

```dax
CALCULATE(
    DISTINCTCOUNT(DimCustomer[CustomerKey]),
    DimCustomer[AktivStatus] = "Aktiv"
)
```

**Erklärung:** Zählt eindeutige Kunden mit `AktivStatus = "Aktiv"`. `DISTINCTCOUNT` stellt sicher, dass ein Kunde nur einmal gezählt wird, auch wenn er in mehreren Tabellen vorkommt. Der Filter auf "Aktiv" schließt gekündigte oder inaktive Kundenbeziehungen aus.

---

### Neukunden LTM

**Ordner:** 03 Retail  
**Format:** `#.##0`

```dax
VAR lastDay  = MAX(DimDate[Date])
VAR firstDay = EDATE(lastDay, -12) + 1
RETURN CALCULATE(
    DISTINCTCOUNT(DimCustomer[CustomerKey]),
    DimCustomer[Beitrittsdatum] >= firstDay &&
    DimCustomer[Beitrittsdatum] <= lastDay
)
```

**Erklärung:** Zählt Neukunden der letzten 12 Monate (Last Twelve Months). `MAX(DimDate[Date])` bestimmt das späteste Datum im aktuellen Filterkontext — damit passt sich die LTM-Berechnung automatisch an den ausgewählten Zeitraum an. `EDATE(lastDay, -12) + 1` ergibt den ersten Tag vor genau 12 Monaten.

---

### Kontobestand Retail

**Ordner:** 03 Retail  
**Format:** `#.##0 €`

```dax
CALCULATE(
    SUM(FactTransactions[Betrag]),
    CROSSFILTER(FactTransactions[CustomerKey], DimCustomer[CustomerKey], BOTH),
    DimSegment[SegmentKey] = "RET"
)
```

**Erklärung:** Summiert Transaktionsbeträge für Retail-Kunden. `CROSSFILTER(..., BOTH)` aktiviert bidirektionale Filterung, damit der Segmentfilter aus `DimSegment` über `DimCustomer` auf `FactTransactions` propagiert. Ohne `CROSSFILTER` würde der Segmentfilter die Fakttabelle nicht erreichen.

---

### Kreditvolumen Retail

**Ordner:** 03 Retail  
**Format:** `#.##0 €`

```dax
CALCULATE(SUM(FactLoanPortfolio[Restschuld]), FactLoanPortfolio[SegmentKey] = "RET")
```

**Erklärung:** Summiert die ausstehenden Kreditbeträge (Restschuld) aller Retail-Kredite. Direkter Filter auf `FactLoanPortfolio[SegmentKey]`, da die Fakttabelle das Segment-Attribut direkt enthält.

---

### Transaktionsvolumen

**Ordner:** 03 Retail  
**Format:** `#.##0 €`

```dax
SUM(FactTransactions[Betrag])
```

**Erklärung:** Einfache Summe aller Transaktionsbeträge im aktuellen Filterkontext. Wird auf dem Retail-Dashboard nach Kanal, Produktkategorie oder Zeitraum segmentiert.

---

### Anzahl Transaktionen

**Ordner:** 03 Retail  
**Format:** `#.##0`

```dax
COUNTROWS(FactTransactions)
```

**Erklärung:** Zählt die Anzahl der Transaktionen im Filterkontext. Im Zusammenspiel mit `Transaktionsvolumen` ergibt sich der durchschnittliche Transaktionsbetrag.

---

## 04 Corporate — Firmenkundengeschäft

Maßnahmen für die Analyse des Kreditbuchs im Corporate-Segment.

---

### Firmenkredit-Exposure

**Ordner:** 04 Corporate  
**Format:** `#.##0 €`

```dax
CALCULATE(SUM(FactLoanPortfolio[Restschuld]), FactLoanPortfolio[SegmentKey] = "COR")
```

**Erklärung:** Gesamtexposure im Firmenkundengeschäft — Summe aller ausstehenden Kreditbeträge von Corporate-Kunden. Direktes Äquivalent zu `Kreditvolumen Retail`, jedoch für das COR-Segment.

---

### NPL-Quote

**Ordner:** 04 Corporate  
**Format:** `0.00%`

```dax
VAR nplExposure    = CALCULATE(SUM(FactLoanPortfolio[Restschuld]), FactLoanPortfolio[IstNPL] = TRUE())
VAR totalExposure  = SUM(FactLoanPortfolio[Restschuld])
RETURN DIVIDE(nplExposure, totalExposure)
```

**Erklärung:** Non-Performing Loan Ratio — Anteil der notleidenden Kredite am Gesamtkreditbuch. NPL-Kredite sind Darlehen, bei denen der Schuldner die Zahlung seit mehr als 90 Tagen eingestellt hat. Regulatorisch relevante Kennzahl; EBA empfiehlt NPL < 5%. `DIVIDE` vermeidet Division-durch-Null bei leerem Portfolio.

---

### Top-20-Exposure

**Ordner:** 04 Corporate  
**Format:** `#.##0 €`

```dax
VAR topLoans = TOPN(20, VALUES(FactLoanPortfolio[LoanKey]), [Firmenkredit-Exposure], DESC)
RETURN CALCULATE([Firmenkredit-Exposure], KEEPFILTERS(topLoans))
```

**Erklärung:** Summiert das Kreditexposure der 20 größten Einzelkredite. `TOPN` wählt die 20 Kredite mit dem höchsten Exposure. `KEEPFILTERS` stellt sicher, dass bestehende Filterkontext-Filter erhalten bleiben (kein REMOVEFILTERS-Nebeneffekt). Diese Kennzahl misst Klumpenrisiko im Kreditbuch.

---

## 05 Wealth — Vermögensverwaltung

Maßnahmen für das Wealth-Management-Segment (Assets under Management).

---

### AuM

**Ordner:** 05 Wealth  
**Format:** `#.##0 €`

```dax
AVERAGEX(VALUES(DimDate[Date]), CALCULATE(SUM(FactAuM[AuM])))
```

**Erklärung:** Durchschnittlicher Bestand der verwalteten Vermögen (Assets under Management). `AVERAGEX` iteriert über jeden Datumswert im Kontext und berechnet den täglichen AuM-Bestand, dann den Durchschnitt. Das verhindert Überzählung bei mehreren Snapshots pro Monat.

---

### Netto-Zufluss AuM

**Ordner:** 05 Wealth  
**Format:** `#.##0 €`

```dax
SUM(FactAuM[NettoZufluss])
```

**Erklärung:** Netto-Mittelzuflüsse ins verwaltete Vermögen (Einzahlungen minus Entnahmen im Betrachtungszeitraum). Positiver Wert = Kunden investieren mehr, als sie entnehmen. Wichtige Wachstumskennzahl für Wealth Management.

---

### AuM YTD

**Ordner:** 05 Wealth  
**Format:** `#.##0 €`

```dax
TOTALYTD([AuM], DimDate[Date])
```

**Erklärung:** Kumulierter AuM-Wert seit Jahresbeginn bis zum aktuell gefilterten Datum. `TOTALYTD` ist eine Time-Intelligence-Funktion, die automatisch den Jahresbeginn (1. Januar) als Startpunkt verwendet. Ermöglicht YTD-Vergleiche auf der Wealth-Seite.

---

## 06 Risk — Regulatorische Risikokennzahlen

Maßnahmen für die Risikoübersicht. Quelle: `FactRiskMetrics` (monatliche Snapshots auf Bankebene).

---

### CET1-Quote

**Ordner:** 06 Risk  
**Format:** `0.00%`

```dax
AVERAGE(FactRiskMetrics[CET1Quote])
```

**Erklärung:** Common Equity Tier 1 Ratio — Verhältnis des harten Kernkapitals zu den risikogewichteten Aktiva. Regulatorisches Mindestkapital nach Basel III: CET1 ≥ 4.5% (plus Kapitalerhaltungspuffer 2.5% = effektiv ≥ 7%). Europäische Großbanken halten typisch 13–18%. `AVERAGE` über den Zeitraum gibt den repräsentativen Wert.

---

### LCR

**Ordner:** 06 Risk  
**Format:** `0.00%`

```dax
AVERAGE(FactRiskMetrics[LCR])
```

**Erklärung:** Liquidity Coverage Ratio — Verhältnis hochliquider Aktiva zu den Netto-Mittelabflüssen der nächsten 30 Tage unter Stressbedingungen. Regulatorisches Minimum: LCR ≥ 100%. Misst die kurzfristige Liquiditätssicherheit der Bank.

---

### NSFR

**Ordner:** 06 Risk  
**Format:** `0.00%`

```dax
AVERAGE(FactRiskMetrics[NSFR])
```

**Erklärung:** Net Stable Funding Ratio — Verhältnis der verfügbaren stabilen Refinanzierung zur erforderlichen stabilen Refinanzierung über einen 1-Jahres-Horizont. Regulatorisches Minimum: NSFR ≥ 100%. Ergänzt die kurzfristige LCR um eine strukturelle Liquiditätsperspektive.

---

### RWA-Dichte

**Ordner:** 06 Risk  
**Format:** `0.00%`

```dax
DIVIDE([RWA], [Bilanzsumme])
```

**Erklärung:** Verhältnis der risikogewichteten Aktiva zur Gesamtbilanzsumme. Misst, wie risikoreich das Vermögensportfolio der Bank im Durchschnitt ist. Niedrigere Werte deuten auf ein konservativeres Portfolio (z.B. mehr Staatsanleihen, weniger riskante Unternehmenskredite). `DIVIDE` schützt vor Division-durch-Null.

---

## 07 Time Intelligence — Zeitreihenanalysen

Maßnahmen für Periodenvergleiche: Year-over-Year, Year-to-Date, Last-Twelve-Months.

---

### Zinsüberschuss YoY

**Ordner:** 07 Time Intelligence  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
VAR curr = [Zinsüberschuss]
VAR prev = CALCULATE([Zinsüberschuss], SAMEPERIODLASTYEAR(DimDate[Date]))
RETURN DIVIDE(curr - prev, prev)
```

**Erklärung:** Prozentuales Wachstum des Zinsüberschusses gegenüber dem Vorjahreswert. `SAMEPERIODLASTYEAR` verschiebt den Datumsfilter um exakt ein Jahr zurück. Das Formatstring `+0.0%;-0.0%;0.0%` zeigt Wachstum mit Pluszeichen, Rückgang mit Minuszeichen und null als "0.0%".

**Beispiel:** Januar–Dezember 2024: Zinsüberschuss = 520 Mio. EUR; 2023 = 480 Mio. EUR → YoY = +8,3%.

---

### Bilanzsumme YoY

**Ordner:** 07 Time Intelligence  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
VAR curr = [Bilanzsumme]
VAR prev = CALCULATE([Bilanzsumme], SAMEPERIODLASTYEAR(DimDate[Date]))
RETURN DIVIDE(curr - prev, prev)
```

**Erklärung:** Prozentuales Wachstum der Bilanzsumme gegenüber dem Vorjahr. Identisches Muster wie `Zinsüberschuss YoY`, jedoch auf Basis von `[Bilanzsumme]`. Zeigt, ob die Bank organisch wächst.

---

### Ergebnis YTD

**Ordner:** 07 Time Intelligence  
**Format:** `#.##0 €`

```dax
TOTALYTD([Ergebnis vor Steuern], DimDate[Date])
```

**Erklärung:** Kumuliertes Vorsteuerergebnis seit Jahresbeginn bis zum letzten Datum im Filterkontext. `TOTALYTD` legt automatisch den 1. Januar als Jahresstart fest. Auf dem GuV-Dashboard als Karte dargestellt, um den aktuellen Stand des Jahresergebnisses zu zeigen.

---

### Kreditvolumen LTM

**Ordner:** 07 Time Intelligence  
**Format:** `#.##0 €`

```dax
VAR lastDay  = MAX(DimDate[Date])
VAR firstDay = EDATE(lastDay, -12) + 1
RETURN CALCULATE(
    SUM(FactLoanPortfolio[Restschuld]),
    DimDate[Date] >= firstDay && DimDate[Date] <= lastDay
)
```

**Erklärung:** Kreditvolumen der letzten 12 Monate (Last Twelve Months). Analoges Muster zu `Neukunden LTM`: Der LTM-Zeitraum wird dynamisch aus dem maximalen Datum im Kontext berechnet. Ermöglicht rollierenden Jahresvergleich unabhängig vom Kalenderjahr.

---

## Hinweise zur Implementierung

### Muster: DIVIDE statt Division

Alle Quotienten verwenden `DIVIDE(Zähler, Nenner)` statt `Zähler / Nenner`. `DIVIDE` gibt `BLANK()` zurück, wenn der Nenner null oder leer ist, anstatt einen Fehler zu werfen.

### Muster: VAR für Lesbarkeit

Maßnahmen mit mehreren Teilberechnungen nutzen `VAR`/`RETURN`, um Zwischenergebnisse zu benennen. Das verbessert die Lesbarkeit und verhindert mehrfache Auswertung derselben Berechnung.

### Muster: CALCULATE für Kontext-Modifikation

`CALCULATE` wird eingesetzt, um den Filterkontext zu modifizieren (z.B. auf eine bestimmte Kontokategorie einschränken). Ohne `CALCULATE` würden Maßnahmen den aktuellen Report-Filterkontext unkontrolliert erben.

### Formatstrings

| Format | Verwendung |
|--------|------------|
| `"#.##0 €;-#.##0 €;–"` | Beträge in EUR (positiv/negativ/null) |
| `"#.##0,00 €;-#.##0,00 €;–"` | Beträge mit Cent-Genauigkeit |
| `0.00%` | Prozentsätze (2 Dezimalstellen) |
| `0.0%` | Prozentsätze (1 Dezimalstelle) |
| `+0.0%;-0.0%;0.0%` | YoY-Wachstumsraten mit Vorzeichen |
| `"#.##0"` | Ganze Zahlen (Kunden, Transaktionen) |
