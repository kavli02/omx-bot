# OMXS30-bot

Letar samband mellan OMXS30 och ~37 andra marknader (Asien, Europa, Norden, USA,
råvaror, valutor) och gör en daglig upp/ned-prognos.

## Kom igång
    pip install -r requirements.txt
    python -c "from data import download; download()"   # hämtar ~20 års historik
    python analyze.py                                    # hitta samband + historiskt test
    python daily.py morgon    # ~08:45: prognos för idag (öppning -> stängning)
    python daily.py kväll     # ~17:25: prognos för imorgon (stängning -> stängning)

Prognoserna sparas i `data/prognoser.csv`, och facit fylls i automatiskt dagen efter.

## Filer
- `markets.py`  – vilka marknader som följs och när de stänger (svensk tid)
- `features.py` – bygger variabler utan att använda framtida information
- `analyze.py`  – korrelationer + walk-forward-test år för år
- `daily.py`    – den dagliga boten
- `.github/workflows/daily.yml` – kör boten automatiskt på GitHub varje vardag

## Viktigt
Detta är ett analysverktyg, inte investeringsråd. Se `data/analys.txt` för resultaten.
