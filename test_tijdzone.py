"""[2026-12-07] Data Engine: Open-Meteo times in GMT, converted to local time.

Open-Meteo applies one fixed UTC offset (the one on the day of the request)
to a whole answer and ignores daylight-saving changes inside it. The Data
Engine therefore asks for GMT and converts itself. No network: requests.get
is replaced by a fake that, like Open-Meteo, answers in GMT and records the
parameters. Checked:
  1. every request (archive, forecast, gap fill) asks for timezone GMT;
  2. a hindcast across the end of summer time (27 Oct 2024, Amsterdam) has 25
     local hours on that day, each value at its true moment (the fake
     temperature is the UTC hour), and is trimmed to the local dates asked;
  3. a summer hindcast gives the same local hours whatever the request date
     (the old behaviour depended on it);
  4. a forecast across the change keeps every value at its true moment.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import requests
import Thermopoulos_Data_Engine as DE

fails = []


def check(naam, ok, info=""):
    print(("  ok    " if ok else "  FOUT  ") + naam + (f"  ({info})" if info else ""))
    if not ok:
        fails.append(naam)


VRAGEN = []


class _Resp:
    status_code = 200

    def __init__(self, j):
        self._j = j

    def json(self):
        return self._j

    def raise_for_status(self):
        pass


def nep_get(url, params=None, timeout=None, **kw):
    VRAGEN.append(dict(params or {}))
    p = params or {}
    if "start_date" in p:
        t = pd.date_range(p["start_date"], pd.Timestamp(p["end_date"]) + pd.Timedelta(hours=23), freq="h")
    else:
        t = pd.date_range("2024-10-26", periods=24 * int(p.get("forecast_days", 3)), freq="h")
    assert p.get("timezone") == "GMT", "request not in GMT"
    n = len(t)
    h = {"time": [x.strftime("%Y-%m-%dT%H:%M") for x in t],
         "temperature_2m": [float(x.hour) for x in t],          # value = UTC hour
         "relative_humidity_2m": [60.0] * n, "surface_pressure": [1013.0] * n,
         "wind_speed_10m": [3.0] * n, "shortwave_radiation": [0.0] * n, "cloud_cover": [50.0] * n}
    return _Resp({"hourly": h, "latitude": 52.1, "longitude": 5.2, "utc_offset_seconds": 0})


echt = requests.get
requests.get = nep_get
try:
    tz = "Europe/Amsterdam"
    df, _ = DE.fetch_historical_data(52.1, 5.2, tz, "2024-10-26", "2024-10-28")
    check("archive request in GMT, one extra UTC day on each side",
          VRAGEN[-1]["timezone"] == "GMT" and VRAGEN[-1]["start_date"] == "2024-10-25"
          and VRAGEN[-1]["end_date"] == "2024-10-29", (VRAGEN[-1]["start_date"], VRAGEN[-1]["end_date"]))
    dagen = df.index.normalize().tz_localize(None)
    check("trimmed to the local dates asked", dagen.min() == pd.Timestamp("2024-10-26")
          and dagen.max() == pd.Timestamp("2024-10-28"))
    n27 = int((dagen == pd.Timestamp("2024-10-27")).sum())
    check("27 Oct 2024 has 25 local hours (end of summer time)", n27 == 25, n27)
    utc_uur = df.index.tz_convert("UTC").hour.to_numpy()
    check("every value at its true moment", np.array_equal(df.T_air_rural.to_numpy(), utc_uur.astype(float)))
    juli, _ = DE.fetch_historical_data(52.1, 5.2, tz, "2024-07-15", "2024-07-15")
    middag = juli.loc[juli.index.hour == 14, "T_air_rural"]
    check("summer: 14 h local is 12 UTC (independent of the request date)",
          len(middag) == 1 and middag.iloc[0] == 12.0, middag.tolist())
    fc, _ = DE.fetch_hourly_forecast(52.1, 5.2, tz, days=3)
    check("forecast request in GMT", VRAGEN[-1]["timezone"] == "GMT")
    check("forecast values at their true moment across the change",
          np.array_equal(fc.T_air_rural.to_numpy(), fc.index.tz_convert("UTC").hour.to_numpy().astype(float)))
    # gap fill: an archive frame whose last hours are empty and recent
    nu = pd.Timestamp.now(tz=tz).floor("h")
    idx = pd.date_range(nu - pd.Timedelta(hours=30), nu, freq="h")
    gat = pd.DataFrame({"T_air_rural": np.r_[np.full(20, 5.0), np.full(11, np.nan)]}, index=idx)
    for k in ("RH", "pressure", "wind_10m", "solar_radiation", "cloud_cover"):
        gat[k] = 1.0
    VRAGEN.clear()
    try:
        DE.fill_recent_gap(gat, 52.1, 5.2, tz)
    except Exception:
        pass
    check("gap-fill request in GMT", bool(VRAGEN) and all(v.get("timezone") == "GMT" for v in VRAGEN))
finally:
    requests.get = echt

print()
if fails:
    print(f"FOUT: {len(fails)} controle(s) mislukt: {fails}")
    sys.exit(1)
print("Alle controles geslaagd.")
