"""Static pools of realistic German names, cities, industries used by generators."""

FIRST_NAMES_M = [
    "Alexander", "Andreas", "Benjamin", "Christian", "Daniel", "David", "Dennis",
    "Erik", "Fabian", "Felix", "Florian", "Frank", "Hans", "Jan", "Jens", "Johannes",
    "Jonas", "Julian", "Kai", "Klaus", "Lars", "Lukas", "Marc", "Marco", "Markus",
    "Martin", "Matthias", "Maximilian", "Michael", "Moritz", "Nico", "Oliver",
    "Patrick", "Paul", "Peter", "Philipp", "Rainer", "Robert", "Sebastian", "Simon",
    "Stefan", "Sven", "Thomas", "Tim", "Timo", "Tobias", "Ulrich", "Wolfgang",
]

FIRST_NAMES_F = [
    "Andrea", "Angelika", "Anja", "Anke", "Anna", "Annette", "Barbara", "Beate",
    "Birgit", "Bettina", "Carolin", "Christina", "Claudia", "Daniela", "Dorothea",
    "Elena", "Elisabeth", "Eva", "Franziska", "Gabriele", "Hannah", "Heike", "Helena",
    "Ines", "Iris", "Jana", "Julia", "Karin", "Katharina", "Kerstin", "Kristina",
    "Laura", "Lena", "Lisa", "Manuela", "Maria", "Marion", "Martina", "Melanie",
    "Michaela", "Monika", "Nadine", "Nina", "Petra", "Sabine", "Sandra", "Silke",
    "Simone", "Sophie", "Stefanie", "Susanne", "Tanja", "Ulrike", "Ursula",
]

LAST_NAMES = [
    "Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner",
    "Becker", "Schulz", "Hoffmann", "Schäfer", "Koch", "Bauer", "Richter", "Klein",
    "Wolf", "Schröder", "Neumann", "Schwarz", "Zimmermann", "Braun", "Krüger",
    "Hofmann", "Hartmann", "Lange", "Schmitt", "Werner", "Schmitz", "Krause",
    "Meier", "Lehmann", "Schmid", "Schulze", "Maier", "Köhler", "Herrmann", "König",
    "Walter", "Mayer", "Huber", "Kaiser", "Fuchs", "Peters", "Lang", "Scholz",
    "Möller", "Weiß", "Jung", "Hahn", "Schubert", "Vogel", "Friedrich", "Keller",
    "Günther", "Frank", "Berger", "Winkler", "Roth", "Beck", "Lorenz", "Baumann",
]

COMPANY_ROOTS = [
    "Bavaria", "Rheinland", "Hanseatic", "Alpen", "Saar", "Meridian", "Nordwest",
    "Deutschland", "Europa", "Global", "Prime", "Vertex", "Concord", "Sirius",
    "Atlas", "Zenith", "Meridian", "Continental", "Frankfurt", "München",
]

COMPANY_SUFFIXES = [
    "Industries", "Technologies", "Solutions", "Holdings", "Systems", "Logistics",
    "Automotive", "Chemie", "Bau", "Handel", "Immobilien", "Consulting",
]

COMPANY_LEGAL_FORMS = ["GmbH", "AG", "GmbH & Co. KG", "SE", "KGaA"]

CITIES = [
    ("Berlin",       "Berlin",              52.5200, 13.4050),
    ("Hamburg",      "Hamburg",             53.5511,  9.9937),
    ("München",      "Bayern",              48.1351, 11.5820),
    ("Köln",         "Nordrhein-Westfalen", 50.9375,  6.9603),
    ("Frankfurt",    "Hessen",              50.1109,  8.6821),
    ("Stuttgart",    "Baden-Württemberg",   48.7758,  9.1829),
    ("Düsseldorf",   "Nordrhein-Westfalen", 51.2277,  6.7735),
    ("Leipzig",      "Sachsen",             51.3397, 12.3731),
    ("Dortmund",     "Nordrhein-Westfalen", 51.5136,  7.4653),
    ("Essen",        "Nordrhein-Westfalen", 51.4556,  7.0116),
    ("Bremen",       "Bremen",              53.0793,  8.8017),
    ("Dresden",      "Sachsen",             51.0504, 13.7373),
    ("Hannover",     "Niedersachsen",       52.3759,  9.7320),
    ("Nürnberg",     "Bayern",              49.4521, 11.0767),
    ("Duisburg",     "Nordrhein-Westfalen", 51.4344,  6.7623),
    ("Bochum",       "Nordrhein-Westfalen", 51.4818,  7.2162),
    ("Wuppertal",    "Nordrhein-Westfalen", 51.2562,  7.1508),
    ("Bielefeld",    "Nordrhein-Westfalen", 52.0302,  8.5325),
    ("Bonn",         "Nordrhein-Westfalen", 50.7374,  7.0982),
    ("Münster",      "Nordrhein-Westfalen", 51.9607,  7.6261),
    ("Karlsruhe",    "Baden-Württemberg",   49.0069,  8.4037),
    ("Mannheim",     "Baden-Württemberg",   49.4875,  8.4660),
    ("Augsburg",     "Bayern",              48.3705, 10.8978),
    ("Wiesbaden",    "Hessen",              50.0782,  8.2398),
    ("Kiel",         "Schleswig-Holstein",  54.3233, 10.1228),
]

INDUSTRIES = [
    ("A01", "Landwirtschaft"),
    ("B05", "Bergbau & Rohstoffe"),
    ("C10", "Nahrungsmittel"),
    ("C13", "Textil & Bekleidung"),
    ("C20", "Chemische Industrie"),
    ("C21", "Pharmazeutische Erzeugnisse"),
    ("C26", "Elektronik & Optik"),
    ("C28", "Maschinenbau"),
    ("C29", "Automobilbau"),
    ("D35", "Energieversorgung"),
    ("F41", "Bauwesen"),
    ("G46", "Großhandel"),
    ("G47", "Einzelhandel"),
    ("H49", "Verkehr & Logistik"),
    ("I55", "Hotellerie & Gastronomie"),
    ("J62", "Informationstechnologie"),
    ("K64", "Finanzdienstleistungen"),
    ("L68", "Immobilien"),
    ("M70", "Unternehmensberatung"),
    ("Q86", "Gesundheitswesen"),
]

PRODUCTS = [
    # (ProductKey, ProductName, ProductCategory, ProductSubCategory, SegmentKey)
    (1,  "Aurum Girokonto",          "Konto",    "Girokonto",         "RET"),
    (2,  "Aurum Premium Girokonto",  "Konto",    "Girokonto",         "RET"),
    (3,  "Tagesgeld Basis",          "Sparen",   "Tagesgeld",         "RET"),
    (4,  "Tagesgeld Plus",           "Sparen",   "Tagesgeld",         "RET"),
    (5,  "Sparbrief 3J",             "Sparen",   "Sparbrief",         "RET"),
    (6,  "Sparbrief 5J",             "Sparen",   "Sparbrief",         "RET"),
    (7,  "Ratenkredit",              "Kredit",   "Konsumentenkredit", "RET"),
    (8,  "Dispositionskredit",       "Kredit",   "Dispokredit",       "RET"),
    (9,  "Baufinanzierung Fest",     "Kredit",   "Baufinanzierung",   "RET"),
    (10, "Baufinanzierung Variabel", "Kredit",   "Baufinanzierung",   "RET"),
    (11, "Aurum Kreditkarte Gold",   "Karte",    "Kreditkarte",       "RET"),
    (12, "Aurum Kreditkarte Platin", "Karte",    "Kreditkarte",       "RET"),
    (13, "Firmen-Girokonto",         "Konto",    "Firmenkonto",       "COR"),
    (14, "Firmen-Tagesgeld",         "Sparen",   "Firmensparen",      "COR"),
    (15, "Betriebsmittelkredit",     "Kredit",   "Firmenkredit",      "COR"),
    (16, "Investitionskredit",       "Kredit",   "Firmenkredit",      "COR"),
    (17, "Konsortialkredit",         "Kredit",   "Konsortial",        "COR"),
    (18, "Trade Finance",            "Kredit",   "Handelsfinanz.",    "COR"),
    (19, "Zins-Swap",                "Derivat",  "Zinsderivat",       "COR"),
    (20, "FX-Termingeschäft",        "Derivat",  "FX-Derivat",        "COR"),
    (21, "Depot Standard",           "Depot",    "Wertpapierdepot",   "WEA"),
    (22, "Depot Managed",            "Depot",    "Verwaltetes Depot", "WEA"),
    (23, "Aurum Fonds Konservativ",  "Fonds",    "Mischfonds",        "WEA"),
    (24, "Aurum Fonds Ausgewogen",   "Fonds",    "Mischfonds",        "WEA"),
    (25, "Aurum Fonds Wachstum",     "Fonds",    "Aktienfonds",       "WEA"),
    (26, "Aurum Fonds Nachhaltig",   "Fonds",    "ESG-Fonds",         "WEA"),
    (27, "Vermögensverwaltung",      "Beratung", "Vermögensverw.",    "WEA"),
    (28, "Family Office Service",    "Beratung", "Family Office",     "WEA"),
]

# Simplified GL account tree
GL_ACCOUNTS = [
    # (AccountKey, AccountCode, AccountName, AccountCategory, AccountParent)
    (100, "1000", "Bilanzsumme",              "BS_Total",   None),
    (110, "1100", "Forderungen an Kunden",    "BS_Assets",  "1000"),
    (111, "1110", "Retail-Kredite",           "BS_Assets",  "1100"),
    (112, "1120", "Firmenkredite",            "BS_Assets",  "1100"),
    (113, "1130", "Baufinanzierungen",        "BS_Assets",  "1100"),
    (120, "1200", "Wertpapierbestand",        "BS_Assets",  "1000"),
    (130, "1300", "Barreserve",               "BS_Assets",  "1000"),
    (200, "2000", "Verbindlichkeiten Kunden", "BS_Liab",    "1000"),
    (210, "2100", "Kundeneinlagen",           "BS_Liab",    "2000"),
    (220, "2200", "Termingelder",             "BS_Liab",    "2000"),
    (300, "3000", "Eigenkapital",             "BS_Equity",  "1000"),
    (400, "4000", "Zinserträge",              "Interest Income", None),
    (401, "4100", "Zinsaufwendungen",         "Interest Expense", None),
    (500, "5000", "Provisionserträge",        "Commission Income", None),
    (501, "5100", "Provisionsaufwendungen",   "Commission Expense", None),
    (600, "6000", "Verwaltungsaufwand",       "OpEx",       None),
    (601, "6100", "Personalaufwand",          "OpEx",       "6000"),
    (602, "6200", "Sachaufwand",              "OpEx",       "6000"),
    (603, "6300", "IT-Aufwand",               "OpEx",       "6000"),
    (700, "7000", "Risikovorsorge",           "Risk",       None),
]
