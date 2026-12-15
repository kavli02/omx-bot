"""Vilka marknader boten följer, och NÄR på dygnet de stänger (svensk tid).

Tidpunkten är avgörande: en marknad får bara användas som förklaring om dess
stängningskurs är känd INNAN man hade kunnat handla OMXS30. Annars fuskar
modellen med framtida information (look-ahead bias).

  closes  = ungefärlig stängning i svensk tid (timmar, 0-24)
"""

TARGET = "^OMX"  # OMXS30

MARKETS = {
    # --- Asien (stänger före Stockholm öppnar 09:00) ---
    "^N225":     ("Nikkei 225 (Japan)",       "asien",    7.5),
    "^KS11":     ("KOSPI (Sydkorea)",         "asien",    7.5),
    "^AXJO":     ("ASX 200 (Australien)",     "asien",    7.0),
    "000001.SS": ("Shanghai Composite",       "asien",    8.0),
    "^TWII":     ("Taiwan Weighted",          "asien",    6.5),
    "^HSI":      ("Hang Seng (Hongkong)",     "asien",    9.1),
    "^NSEI":     ("Nifty 50 (Indien)",        "asien",   11.0),
    # --- Europa ---
    "^GDAXI":    ("DAX (Tyskland)",           "europa",  17.5),
    "^FTSE":     ("FTSE 100 (UK)",            "europa",  17.5),
    "^FCHI":     ("CAC 40 (Frankrike)",       "europa",  17.5),
    "^STOXX50E": ("Euro Stoxx 50",            "europa",  17.5),
    # --- Norden ---
    "^OMXC25":   ("OMXC25 (Danmark)",         "norden",  17.0),
    "^OMXH25":   ("OMXH25 (Finland)",         "norden",  17.5),
    "OBX.OL":    ("OBX (Norge)",              "norden",  16.4),
    # --- USA (stänger 22:00, alltså EFTER Stockholm) ---
    "^GSPC":     ("S&P 500",                  "usa",     22.0),
    "^IXIC":     ("Nasdaq Composite",         "usa",     22.0),
    "^DJI":      ("Dow Jones",                "usa",     22.0),
    "^RUT":      ("Russell 2000",             "usa",     22.0),
    "^VIX":      ("VIX (rädsloindex)",        "usa",     22.0),
    "^TNX":      ("US 10-årsränta",           "usa",     22.0),
    "ES=F":      ("S&P 500-terminen",         "usa",     23.0),
    # --- Råvaror ---
    "CL=F":      ("Råolja WTI",               "ravara",  22.5),
    "BZ=F":      ("Råolja Brent",             "ravara",  22.5),
    "NG=F":      ("Naturgas",                 "ravara",  22.5),
    "GC=F":      ("Guld",                     "ravara",  22.5),
    "SI=F":      ("Silver",                   "ravara",  22.5),
    "HG=F":      ("Koppar",                   "ravara",  22.5),
    "ZW=F":      ("Vete",                     "ravara",  20.3),
    "ZC=F":      ("Majs",                     "ravara",  20.3),
    # --- Valutor (handlas dygnet runt, Yahoo-dagsvärdet sätts ~midnatt) ---
    "SEK=X":     ("USD/SEK",                  "valuta",  24.0),
    "EURSEK=X":  ("EUR/SEK",                  "valuta",  24.0),
    "EURUSD=X":  ("EUR/USD",                  "valuta",  24.0),
    "JPY=X":     ("USD/JPY",                  "valuta",  24.0),
    "CNY=X":     ("USD/CNY",                  "valuta",  24.0),
    "NOKSEK=X":  ("NOK/SEK",                  "valuta",  24.0),
    "BTC-USD":   ("Bitcoin",                  "valuta",  24.0),
}
