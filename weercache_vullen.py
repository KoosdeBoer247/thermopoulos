"""Fill weercache/ with the thirteen race days the calibration arms need.

Run this on a machine with its own internet connection:

    python weercache_vullen.py

It writes weercache/<event>_<year>.csv and .json, thirteen pairs, about 13 API
calls in total. kalibratie_armen.py then reads the cache and makes no network
request at all.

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
if mislukt:
    print("Opnieuw draaien vult alleen de ontbrekende aan.")
else:
    print("Compleet. Zip de map weercache en stuur hem mee; daarna draait de bouw "
          "zonder netwerk.")
