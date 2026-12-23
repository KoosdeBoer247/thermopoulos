"""Fill weercache/ with the thirteen race days the calibration arms need.

Run this on a machine with its own internet connection:

    python weercache_vullen.py

It writes weercache/<event>_<year>.csv and .json, thirteen pairs, about 13 API
calls in total, AND, since 2026-12-23, weercache/kust/, the inputs of the ERA5
land-sea correction: the land cells per site and the land-cell temperatures and
site wind direction per race period, about 15 calls more. kalibratie_armen.py
then reads both and makes no network request at all.

Why the second part was added: until 2026-12-23 the correction's period fetch had
no cache of any kind and went to Open-Meteo on every run. With the quota spent the
correction silently fell away, and three of the eight Falmouth editions then came
out 0.57 to 0.62 degC cooler than the shipped arm -- an unrecorded difference in
the weather, folded into whatever else that rebuild was meant to measure. The arms
were not reproducible without a live connection, which is the very thing
kalibratie_armen.py exists to fix.

Why it exists: Open-Meteo's archive API allows 10,000 requests a day per address,
and in Anthropic's sandbox that address is shared, so the quota was exhausted on
both 19 and 20 December 2026 while this job needs thirteen calls. A cache that can
travel between machines removes the dependency. CSV rather than pickle on purpose,
so a different pandas version cannot break it.
"""
import os, sys, json, warnings
warnings.simplefilter('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datetime as dt
import Thermopoulos_Data_Engine as de
from kalibratie_armen import EVENEMENTEN, TZ

os.makedirs('weercache', exist_ok=True)
klaar, overgeslagen, mislukt = 0, 0, []
for naam, cfg in EVENEMENTEN.items():
    for jaar in sorted(cfg['datums']):
        csv = os.path.join('weercache', '%s_%s.csv' % (naam, jaar))
        mta = os.path.join('weercache', '%s_%s.json' % (naam, jaar))
        if os.path.exists(csv) and os.path.exists(mta):
            overgeslagen += 1
            continue
        datum = cfg['datums'][jaar]
        volgende = (dt.date.fromisoformat(datum) + dt.timedelta(days=1)).isoformat()
        try:
            df, kust = de.fetch_historical_data(cfg['lat'], cfg['lon'], TZ, datum, volgende)
        except Exception as e:
            mislukt.append((naam, jaar, str(e)[:80]))
            print("MISLUKT %s %d: %s" % (naam, jaar, str(e)[:80]), flush=True)
            continue
        df.to_csv(csv)
        json.dump({'coastal_active': bool(kust), 'lat': cfg['lat'], 'lon': cfg['lon'],
                   'tz': TZ, 'van': datum, 'tot': volgende}, open(mta, 'w'), indent=1)
        klaar += 1
        print("%s %d: %d uur weggeschreven, kustcorrectie %s"
              % (naam, jaar, len(df), kust), flush=True)

print("\n%d opgehaald, %d stonden er al, %d mislukt" % (klaar, overgeslagen, len(mislukt)))

# ---- deel 2: de invoer van de kustcorrectie -------------------------------
# [2026-12-23] land_cellen() en haal_periode() cachen allebei naar cache_map();
# hier worden ze aangeroepen en wordt de uitkomst naar weercache/kust gekopieerd,
# zodat de hele cache als een map meereist.
import shutil, pandas as pd
import era5_kustcorrectie as ek

reis = os.path.join('weercache', 'kust')
os.makedirs(reis, exist_ok=True)
k_klaar, k_mislukt = 0, []
for naam, cfg in EVENEMENTEN.items():
    for jaar in sorted(cfg['datums']):
        datum = cfg['datums'][jaar]
        volgende = (dt.date.fromisoformat(datum) + dt.timedelta(days=1)).isoformat()
        # Hetzelfde UTC-bereik als process_weather_data uiteindelijk aanbiedt.
        u0 = pd.Timestamp(datum, tz=TZ).tz_convert('UTC').date()
        u1 = pd.Timestamp(volgende, tz=TZ).tz_convert('UTC').date()
        try:
            L = ek.land_cellen(cfg['lat'], cfg['lon'])
            ek.haal_periode(cfg['lat'], cfg['lon'], L['land'], u0, u1)
            k_klaar += 1
            print("kust %s %d: in de cache" % (naam, jaar), flush=True)
        except Exception as e:
            k_mislukt.append((naam, jaar, str(e)[:80]))
            print("MISLUKT kust %s %d: %s" % (naam, jaar, str(e)[:80]), flush=True)

for f in sorted(ek.cache_map().glob('*.json')):
    if f.name.startswith(('landcellen_', 'periode_')):
        shutil.copy2(f, os.path.join(reis, f.name))
print("%d kustperiodes gereed, %d mislukt; %d bestanden in %s"
      % (k_klaar, len(k_mislukt), len(os.listdir(reis)), reis))

if mislukt or k_mislukt:
    print("Opnieuw draaien vult alleen de ontbrekende aan.")
else:
    print("Compleet. Zip de map weercache (inclusief kust/) en stuur hem mee; "
          "daarna draait de bouw zonder netwerk, kustcorrectie en al.")
