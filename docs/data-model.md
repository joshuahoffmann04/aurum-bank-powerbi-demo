# Datenmodell — Aurum Bank

Star-Schema-Referenz: Tabellen, Spalten, Beziehungen und Medallion-Ausdrücke.

---

## Star-Schema-Diagramm

```mermaid
erDiagram
    DimDate {
        date Date PK
        int Jahr
        string Quartal
        int Monat
        string Monatsname
        string MonatKurz
        int Tag
        string JahrMonat
        bool IstWochenende
    }
    DimCustomer {
        int CustomerKey PK
        string Kunde
        string SegmentKey FK
        int IndustryKey FK
        int BranchKey FK
        string Altersgruppe
        date Beitrittsdatum
        string Region
        string AktivStatus
    }
    DimSegment {
        string SegmentKey PK
        string Segment
    }
    DimIndustry {
        int IndustryKey PK
        string NACECode
        string Branche
    }
    DimProduct {
        int ProductKey PK
        string Produkt
        string Produktkategorie
        string Produktunterkategorie
        string SegmentKey FK
    }
    DimAccount {
        int AccountKey PK
        string Kontocode
        string Kontobezeichnung
        string Kontokategorie
        string Elternkonto
        int Ebene
    }
    DimBranch {
        int BranchKey PK
        string Filiale
        string Stadt
        string Region
        decimal Latitude
        decimal Longitude
        date Eröffnet
    }
    DimEmployee {
        int EmployeeKey PK
        string Mitarbeiter
        string Rolle
        int BranchKey FK
        date Eintrittsdatum
    }

    FactGL {
        date SnapshotDate FK
        int AccountKey FK
        decimal Betrag
    }
    FactTransactions {
        int TransactionKey PK
        date Datum FK
        int CustomerKey FK
        int ProductKey FK
        int BranchKey FK
        int AccountKey
        decimal Betrag
        string Transaktionstyp
        string Kanal
        string Vorzeichen
    }
    FactLoanPortfolio {
        int LoanKey PK
        date SnapshotDate FK
        int CustomerKey FK
        int ProductKey FK
        string SegmentKey
        decimal Ursprungsbetrag
        decimal Restschuld
        decimal Zinssatz
        date Endfälligkeit
        string Rating
        bool IstNPL
        string NPLKennzeichen
    }
    FactAuM {
        date SnapshotDate FK
        int CustomerKey FK
        int EmployeeKey FK
        decimal AuM
        string Anlageklasse
        decimal NettoZufluss
    }
    FactRiskMetrics {
        date SnapshotDate FK
        decimal CET1Quote
        decimal LCR
        decimal NSFR
        decimal RWA
    }

    DimDate ||--o{ FactGL : "SnapshotDate"
    DimDate ||--o{ FactTransactions : "Datum"
    DimDate ||--o{ FactLoanPortfolio : "SnapshotDate"
    DimDate ||--o{ FactAuM : "SnapshotDate"
    DimDate ||--o{ FactRiskMetrics : "SnapshotDate"

    DimAccount ||--o{ FactGL : "AccountKey"

    DimCustomer ||--o{ FactTransactions : "CustomerKey"
    DimCustomer ||--o{ FactLoanPortfolio : "CustomerKey"
    DimCustomer ||--o{ FactAuM : "CustomerKey"

    DimProduct ||--o{ FactTransactions : "ProductKey"
    DimProduct ||--o{ FactLoanPortfolio : "ProductKey"

    DimBranch ||--o{ FactTransactions : "BranchKey"

    DimEmployee ||--o{ FactAuM : "EmployeeKey"

    DimSegment ||--o{ DimCustomer : "SegmentKey"
    DimIndustry ||--o{ DimCustomer : "IndustryKey"
    DimBranch ||--o{ DimCustomer : "BranchKey"
    DimBranch ||--o{ DimEmployee : "BranchKey"
```

---

## Tabellen-Referenz

### Dimensionstabellen

#### DimDate

Generierte Datumstabelle, 2019-01-01 bis 2027-12-31. Dient als zentrale Zeitdimension für alle fünf Fakttabellen.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| Date | date | Primärschlüssel (Datum) |
| Jahr | int | Kalenderjahr |
| Quartal | string | Quartal als Text (z.B. "Q3") |
| Monat | int | Monatsnummer 1–12 |
| Monatsname | string | Vollständiger Monatsname (Deutsch) |
| MonatKurz | string | Dreistellige Abkürzung (Deutsch) |
| Tag | int | Tag im Monat |
| Wochentag | int | Wochentagnummer (1=Mo, 7=So) |
| WochentagKurz | string | Zweistellige Abkürzung (Deutsch) |
| IstWochenende | bool | true für Samstag und Sonntag |
| JahrMonat | string | ISO-Format "yyyy-MM" für Sortierung |

#### DimCustomer

| Spalte (TMDL) | Typ | Quelle Excel | Beschreibung |
|---------------|-----|--------------|--------------|
| CustomerKey | int | CustomerKey | Primärschlüssel (verborgen) |
| Kunde | string | CustomerName | Vollständiger Name |
| SegmentKey | string | SegmentKey | FK → DimSegment (verborgen) |
| IndustryKey | int | IndustryKey | FK → DimIndustry (verborgen) |
| BranchKey | int | BranchKey | FK → DimBranch (verborgen) |
| Altersgruppe | string | AgeBand | Altersband (z.B. "30–39") |
| Beitrittsdatum | date | JoinDate | Datum der Kontoeröffnung |
| Region | string | Region | Bundesland/Region |
| AktivStatus | string | IsActive | "Aktiv" oder "Inaktiv" (Silver-Ableitung) |

#### DimSegment

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| SegmentKey | string | PK: "RET", "COR", "WEA" |
| Segment | string | Segment-Bezeichnung |

Segmente: Retail (RET), Corporate (COR), Wealth (WEA).

#### DimIndustry

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| IndustryKey | int | Primärschlüssel |
| NACECode | string | EU-Branchenklassifikation (NACE Rev. 2) |
| Branche | string | Branchenbezeichnung |

#### DimProduct

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| ProductKey | int | Primärschlüssel |
| Produkt | string | Produktbezeichnung |
| Produktkategorie | string | Hauptkategorie (z.B. "Kredit") |
| Produktunterkategorie | string | Unterkategorie |
| SegmentKey | string | Zugeordnetes Segment |

#### DimAccount

Kontenplan für die GuV und Bilanz.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| AccountKey | int | Primärschlüssel |
| Kontocode | string | Vierstelliger Kontonummern-Code |
| Kontobezeichnung | string | Beschreibung des Kontos |
| Kontokategorie | string | Kategorie (z.B. "Interest Income", "OpEx") |
| Elternkonto | string | Übergeordnetes Konto (null = Hauptkonto) |
| Ebene | int | Kontohierarchie: 1 = Hauptkonto, 2 = Unterkonto |

Wichtige Kontocodes:
- `1000` = Bilanzsumme (Aktivseite gesamt)
- `2100` = Kundeneinlagen
- `3000` = Eigenkapital

#### DimBranch

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| BranchKey | int | Primärschlüssel |
| Filiale | string | Filialname |
| Stadt | string | Stadt (GeoKategorie: City) |
| Region | string | Bundesland (GeoKategorie: StateOrProvince) |
| Latitude | decimal | Geografische Breite |
| Longitude | decimal | Geografische Länge |
| Eröffnet | date | Eröffnungsdatum der Filiale |

#### DimEmployee

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| EmployeeKey | int | Primärschlüssel |
| Mitarbeiter | string | Vollständiger Name |
| Rolle | string | Berufsbezeichnung/Rolle |
| BranchKey | int | FK → DimBranch |
| Eintrittsdatum | date | Datum der Einstellung |

---

### Fakttabellen

#### FactGL (Hauptbuch)

Monatliche Hauptbuch-Buchungen (General Ledger). Granularität: ein Datensatz je Konto und Snapshot-Datum.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| SnapshotDate | date | FK → DimDate |
| AccountKey | int | FK → DimAccount |
| Betrag | decimal | Buchungsbetrag in EUR |

Quelle: `bronze_GeneralLedger` → `silver_GeneralLedger` (pass-through)

#### FactTransactions

Einzeltransaktionen (Zahlungsverkehr, Überweisungen). Granularität: eine Zeile pro Transaktion.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| TransactionKey | int | Surrogatschlüssel |
| Datum | date | FK → DimDate |
| CustomerKey | int | FK → DimCustomer |
| ProductKey | int | FK → DimProduct |
| BranchKey | int | FK → DimBranch |
| AccountKey | int | Referenz auf Konto |
| Betrag | decimal | Transaktionsbetrag in EUR |
| Transaktionstyp | string | Typ (z.B. "Überweisung", "Lastschrift") |
| Kanal | string | Kanal (z.B. "Online", "Filiale") |
| Vorzeichen | string | "Zufluss" oder "Abfluss" (Silver-Ableitung) |

#### FactLoanPortfolio

Monatliche Kreditbuch-Snapshots. Granularität: ein Datensatz je Kredit und Snapshot-Datum.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| LoanKey | int | Surrogatschlüssel |
| SnapshotDate | date | FK → DimDate |
| CustomerKey | int | FK → DimCustomer |
| ProductKey | int | FK → DimProduct |
| SegmentKey | string | Direkte Segment-Referenz (RET/COR/WEA) |
| Ursprungsbetrag | decimal | Ausgezahlter Kreditbetrag in EUR |
| Restschuld | decimal | Aktuell ausstehender Betrag in EUR |
| Zinssatz | decimal | Nominalzinssatz in % |
| Endfälligkeit | date | Laufzeitende |
| Rating | string | Kreditrating (z.B. "AAA", "BB") |
| IstNPL | bool | true = Non-Performing Loan |
| NPLKennzeichen | string | "NPL" oder "Performing" (Silver-Ableitung) |

#### FactAuM (Assets under Management)

Monatliche AuM-Snapshots je Wealth-Kunde und Berater.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| SnapshotDate | date | FK → DimDate |
| CustomerKey | int | FK → DimCustomer |
| EmployeeKey | int | FK → DimEmployee (Berater) |
| AuM | decimal | Verwaltetes Vermögen in EUR |
| Anlageklasse | string | Asset-Klasse (z.B. "Aktien", "Anleihen") |
| NettoZufluss | decimal | Netto-Mittelzufluss im Monat in EUR |

#### FactRiskMetrics

Monatliche regulatorische Kennzahlen auf Bankebene.

| Spalte (TMDL) | Typ | Beschreibung |
|---------------|-----|--------------|
| SnapshotDate | date | FK → DimDate |
| CET1Quote | decimal | Common Equity Tier 1 Ratio (%) |
| LCR | decimal | Liquidity Coverage Ratio (%) |
| NSFR | decimal | Net Stable Funding Ratio (%) |
| RWA | decimal | Risikogewichtete Aktiva in EUR |

---

## Beziehungen

Alle 16 Beziehungen sind n:1 (viele Zeilen in der Fakttabelle zu einem Datensatz in der Dimensionstabelle) mit Einzelrichtung, sofern nicht anders angegeben.

| Beziehung (TMDL-Name) | Von | Zu | Kardinalität |
|-----------------------|-----|----|--------------|
| FactGL_DimDate | FactGL.SnapshotDate | DimDate.Date | n:1 |
| FactGL_DimAccount | FactGL.AccountKey | DimAccount.AccountKey | n:1 |
| FactTx_DimDate | FactTransactions.Datum | DimDate.Date | n:1 |
| FactTx_DimCustomer | FactTransactions.CustomerKey | DimCustomer.CustomerKey | n:1 |
| FactTx_DimProduct | FactTransactions.ProductKey | DimProduct.ProductKey | n:1 |
| FactTx_DimBranch | FactTransactions.BranchKey | DimBranch.BranchKey | n:1 |
| FactLoan_DimDate | FactLoanPortfolio.SnapshotDate | DimDate.Date | n:1 |
| FactLoan_DimCustomer | FactLoanPortfolio.CustomerKey | DimCustomer.CustomerKey | n:1 |
| FactLoan_DimProduct | FactLoanPortfolio.ProductKey | DimProduct.ProductKey | n:1 |
| FactAuM_DimDate | FactAuM.SnapshotDate | DimDate.Date | n:1 |
| FactAuM_DimCustomer | FactAuM.CustomerKey | DimCustomer.CustomerKey | n:1 |
| FactAuM_DimEmployee | FactAuM.EmployeeKey | DimEmployee.EmployeeKey | n:1 |
| FactRisk_DimDate | FactRiskMetrics.SnapshotDate | DimDate.Date | n:1 |
| DimCustomer_DimSegment | DimCustomer.SegmentKey | DimSegment.SegmentKey | n:1 |
| DimCustomer_DimIndustry | DimCustomer.IndustryKey | DimIndustry.IndustryKey | n:1 |
| DimCustomer_DimBranch | DimCustomer.BranchKey | DimBranch.BranchKey | n:1 |
| DimEmployee_DimBranch | DimEmployee.BranchKey | DimBranch.BranchKey | n:1 |

**Hinweis zu Dim-to-Dim-Beziehungen:** Die drei Beziehungen von DimCustomer zu DimSegment, DimIndustry und DimBranch ermöglichen das direkte Filtern von Kunden nach Segment, Branche oder Filiale ohne JOIN über eine Fakttabelle.

---

## Medallion-Ausdrücke: Vollständige Übersicht

### Hilfsfunktion

| Ausdruck | Beschreibung |
|----------|--------------|
| `SourcePath` | M-Parameter: relativer Pfad zur Excel-Datei |
| `fnLoadSheet(sheetName)` | Lädt ein Excel-Sheet und erhebt die erste Zeile als Header |

### Bronze-Ausdrücke (13 Stück)

Alle Bronze-Ausdrücke sind reine Aufrufe von `fnLoadSheet`. Keine Transformation.

`bronze_Segments`, `bronze_Industries`, `bronze_Products`, `bronze_GLAccounts`, `bronze_Branches`, `bronze_Employees`, `bronze_Customers`, `bronze_Accounts`, `bronze_Transactions`, `bronze_LoanPortfolio`, `bronze_AuMSnapshots`, `bronze_GeneralLedger`, `bronze_RiskMetrics`

### Silver-Ausdrücke (13 Stück)

| Ausdruck | Transformation |
|----------|----------------|
| `silver_Segments` | `Text.Trim` auf SegmentName |
| `silver_Industries` | `Text.Trim` auf IndustryName |
| `silver_Products` | `Text.Trim` auf ProductName |
| `silver_GLAccounts` | Fügt `AccountLevel` (1/2) aus `AccountParent IS NULL` hinzu |
| `silver_Branches` | `Text.Trim` auf City und Region |
| `silver_Employees` | `Text.Trim` auf EmployeeName |
| `silver_Customers` | `Text.Trim` auf CustomerName; fügt `AktivStatus` aus `IsActive` hinzu |
| `silver_Accounts` | Filtert Zeilen mit `InitialBalance = null` heraus |
| `silver_Transactions` | Fügt `Vorzeichen` ("Zufluss"/"Abfluss") aus Betragvorzeichen hinzu |
| `silver_LoanPortfolio` | Fügt `NPLKennzeichen` ("NPL"/"Performing") aus `IsNonPerforming` hinzu |
| `silver_AuMSnapshots` | Pass-through (keine Transformation) |
| `silver_GeneralLedger` | Pass-through (keine Transformation) |
| `silver_RiskMetrics` | Pass-through (keine Transformation) |
