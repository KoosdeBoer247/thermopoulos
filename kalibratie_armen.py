"""Build the calibration arms for both events from one recorded configuration.

Why this file exists
--------------------
Until 2026-12-19 the two arms lived in pickles whose provenance was not written
down anywhere. The Falmouth pickle turned out to reproduce from an ERA5 hindcast
to within 0.85 degC on its eight editions; the Boston one did not reproduce at all
(mean deviation 3.0 degC and a different ordering of the editions, against three
locations along the course and four averaging windows), and its values are not the
published ones either: Breslow 2021 reports every EHS case falling at an edition
averaging WBGT 17-20 degC, while all five stored values sat below 17. So the shipped
ehs intercept rested on an arm nobody could rebuild. README issue 24.

Everything that decides what comes out is therefore stated here, in code, with its
reason. Rerunning this file reproduces both arms.

Choices and why
---------------
LOCATION. The suite models one point, a race runs over a course. Falmouth is 11.26 km
and the start and finish are both on the same stretch of coast, so the start point is
the course. Boston is 42.195 km from inland Hopkinton to the coastal finish, and no
single point is right. Hopkinton is used, for two reasons: it is where the race begins
and where the first and hottest hours of exposure happen, and it is unambiguous. As a
sensitivity check, Framingham (about 10 km in) moves the race-window WBGT by less than
0.5 degC on every edition, so the choice is not load-bearing. The Boston finish is NOT
used: it is coastal and runs about 1.5 degC cooler on the warm editions, which would
put 2016 below the 17 degC that Breslow reports for every case-bearing edition.

WINDOW. The race window, from the start time to the start plus the slowest simulated
finish. The WBGT and MRT recorded per edition are means over that window, for the
record only; the simulation itself reads the hourly series, not these means.

CLOTHING. From hm.kleding_bij_temperatuur() on the edition's race-window air
temperature, not hand-set per edition. The previous arms used clo 0.20 throughout with
0.50 hand-set for the cold wet Boston 2018; the as-worn table added on 2026-12-17 does
that job from the temperature and removes a free parameter. On the Falmouth editions,
all warm, the table returns 0.20 and nothing changes.

POPULATION. The generic field, adaptation profile 1, for BOTH events. Boston is a
qualifying race and its field is fitter than an open 7-mile field, which the suite
does not represent; that is a known missing edge (see onderzoek_causaliteit_vervolg)
and it is left as a limitation rather than patched by hand-tuning one event's
population, which would hide the very difference the event offset is evidence of.

PACE. Own pace, so riegel_exponent() applies, which is 1.06 at Falmouth and 1.104 at
Boston (README issue 24).

n = 500 per edition and seed 42, as the arms of 2026-12-17 used.
"""
import os, sys, warnings, numpy as np, pandas as pd, pickle, datetime as dt
warnings.simplefilter('ignore')
sys.path.insert(0, '/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de
import hestia_populatie_ui as u
import hestia_loper_ui as lui
import hestia_model as hm

N_PER_EDITIE = 500
SEED         = 42
PROFIEL      = 1
TZ           = 'America/New_York'

EVENEMENTEN = {
    'falmouth': dict(
        lat=41.5515, lon=-70.6148, afstand_km=11.26, start='10:00',
        venster_u=2,                      # de traagste gesimuleerde finish ligt binnen 2 uur
        datums={2012: '2012-08-12', 2013: '2013-08-11', 2014: '2014-08-17',
                2015: '2015-08-16', 2016: '2016-08-21', 2017: '2017-08-20',
                2018: '2018-08-19', 2019: '2019-08-18'},
    ),
    'boston': dict(
        lat=42.2287, lon=-71.5226, afstand_km=42.195, start='10:00',
        venster_u=6,                      # wave 1 om 10:00, traagste gesimuleerde finish binnen 6 uur
        datums={2015: '2015-04-20', 2016: '2016-04-18', 2017: '2017-04-17',
                2018: '2018-04-16', 2019: '2019-04-15'},
    ),
}


def _cormin(spoor):
    v = [float(x['co_reserve']) for x in spoor
         if x.get('co_reserve') is not None and np.isfinite(float(x['co_reserve']))]
    pf = [float(y) for y in (spoor[-1].get('co_reserve_series_postfinish') or [])
          if np.isfinite(float(y))]
    return min(v + pf) if (v or pf) else np.nan


def _kustcache_terugzetten() -> int:
    """Copy weercache/kust into the ERA5 cache, so a travelling cache is used.

    [2026-12-23] The weather cache made the raw fetch reproducible, but the ERA5
    land-sea correction had a second, uncached fetch of its own (the land-cell
    temperatures and the site wind direction for the race period). With
    Open-Meteo's shared daily quota spent, that fetch failed, the correction fell
    away, and the arm came out of different weather without saying so: three of
    the eight Falmouth editions sat 0.57 to 0.62 degC below the shipped arm. Both
    halves of the cache now travel as one folder. README issue 29.
    """
    import shutil
    try:
        import era5_kustcorrectie as ek
        bron = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weercache', 'kust')
        if not os.path.isdir(bron):
            return 0
        doel = ek.cache_map(); doel.mkdir(parents=True, exist_ok=True)
        n = 0
        for nm in sorted(os.listdir(bron)):
            if nm.startswith(('landcellen_', 'periode_')) and nm.endswith('.json') \
                    and not (doel / nm).exists():
                shutil.copy2(os.path.join(bron, nm), doel / nm)
                n += 1
        if n:
            print('kustcache: %d bestand(en) teruggezet uit weercache/kust' % n, flush=True)
        return n
    except Exception as e:
        print('kustcache niet teruggezet: %s' % str(e)[:100], flush=True)
        return 0


def bouw(naam: str) -> dict:
    _kustcache_terugzetten()
    cfg = EVENEMENTEN[naam]
    uu = int(cfg['start'].split(':')[0])
    # [2026-12-22] Hervatbaar gemaakt. Vijf marathon-edities van 500 lopers kosten
    # samen bijna een uur, en de omgeving ruimt een achtergrondproces op zodra het
    # antwoord waarin het startte is afgelopen. Daarom: begin bij wat er al in de
    # pickle staat, sla een jaar dat er al in zit over, en laat ARM_JAREN een
    # selectie maken. Zo bouwt een reeks aanroepen dezelfde arm op als een gang.
    # ARM_HERBOUW=1 negeert wat er ligt en doet de geselecteerde jaren opnieuw.
    _sfx = os.environ.get('ARM_SUFFIX', '')
    _pad = '/home/claude/thermopoulos/arm_%s_2026-12-19%s.pkl' % (naam, _sfx)
    uit = {}
    if os.path.exists(_pad) and not os.environ.get('ARM_HERBOUW'):
        uit = pickle.load(open(_pad, 'rb'))
        print('hervat: %d editie(s) al aanwezig in %s' % (len(uit), os.path.basename(_pad)), flush=True)
    _sel = os.environ.get('ARM_JAREN')
    _sel = {int(x) for x in _sel.replace(',', ' ').split()} if _sel else None
    for jaar in sorted(cfg['datums']):
        if _sel is not None and jaar not in _sel:
            continue
        if jaar in uit and not os.environ.get('ARM_HERBOUW'):
            print('%s %d: al gebouwd, overgeslagen' % (naam, jaar), flush=True)
            continue
        datum = cfg['datums'][jaar]
        volgende = (dt.date.fromisoformat(datum) + dt.timedelta(days=1)).isoformat()
        # [2026-12-19] De ruwe fetch wordt gecached. Open-Meteo kent een dagquotum en
        # dit script doet 13 aanroepen; zonder cache kost elke herstart ze opnieuw en
        # loopt de bouw halverwege vast, wat op 19 december ook gebeurde.
        # [2026-12-19/20] De ruwe fetch wordt gecached, als CSV plus een klein JSON
        # voor de kustvlag en niet als pickle: de cache moet tussen machines kunnen
        # reizen. Open-Meteo hanteert een dagquotum van 10.000 aanroepen dat over het
        # IP van deze sandbox wordt gedeeld, en dat stond op 19 en 20 december op nul
        # terwijl dit script er maar dertien nodig heeft. Wie de cache vult met
        # weercache_vullen.py op een eigen verbinding, maakt de bouw onafhankelijk van
        # dat quotum; zonder cache haalt hij hem alsnog zelf op.
        import json as _json
        _csv = os.path.join('weercache', '%s_%s.csv' % (naam, jaar))
        _mta = os.path.join('weercache', '%s_%s.json' % (naam, jaar))
        if os.path.exists(_csv) and os.path.exists(_mta):
            df = pd.read_csv(_csv, index_col=0, parse_dates=True)
            kust = bool(_json.load(open(_mta))['coastal_active'])
            print("  %s %d: weer uit de cache" % (naam, jaar), flush=True)
        else:
            df, kust = de.fetch_historical_data(cfg['lat'], cfg['lon'], TZ, datum, volgende)
            os.makedirs('weercache', exist_ok=True)
            df.to_csv(_csv)
            _json.dump({'coastal_active': bool(kust), 'lat': cfg['lat'], 'lon': cfg['lon'],
                        'tz': TZ, 'van': datum, 'tot': volgende},
                       open(_mta, 'w'), indent=1)
        proc = de.process_weather_data(df, {"population": 0}, cfg['lat'], cfg['lon'], TZ,
                                       coastal_active=kust, roughness_z0=0.03)
        # [2026-12-21] Alleen lokaliseren als de index naïef is. Een live fetch geeft
        # een naïeve index, maar de CSV-cache bewaart de tijdzone, zodat tz_localize
        # daarop een TypeError gooit. Mijn kunstmatige cachetest van 20 december schreef
        # een naïeve CSV en liep daar dus netjes langsheen.
        if proc.index.tz is None:
            proc.index = proc.index.tz_localize(TZ)
        else:
            proc.index = proc.index.tz_convert(TZ)
        vn = slice(uu, uu + cfg['venster_u'])
        t_lucht = float(np.nanmean(proc['T_air'].iloc[vn].values)) if 'T_air' in proc.columns \
            else float(np.nanmean(proc.iloc[vn, 0].values))
        kl = hm.kleding_bij_temperatuur(t_lucht)
        clo = float(kl[0] if isinstance(kl, (tuple, list)) else kl)

        weer = lui.Weer(df=proc, city={'name': naam, 'population': 0},
                        lat=cfg['lat'], lon=cfg['lon'], tz=TZ,
                        label='%s %d' % (naam, jaar), aqi=1)
        inv = u.PopInvoer(evenement=naam, populatie='lopers', afstand_km=cfg['afstand_km'],
                          eigen_tempo=True, activiteit=1, duur_h=None, clo=clo,
                          profiel=PROFIEL, eindpunt='ehs', datum=datum, starttijd=cfg['start'])
        taak = u.bereid_voor(0, inv, weer, N_PER_EDITIE, SEED, True)
        sporen = [u._pop_lid(a)[2] for a in u.taak_argumenten(taak, plafond=True)]

        T = np.array([max(x.get('t_rect', -99) for x in s) for s in sporen], float)
        T = np.array([max(T[i], float(sporen[i][-1].get('t_rect_piek_postfinish') or -99))
                      for i in range(len(sporen))], float)
        R = np.array([_cormin(s) for s in sporen], float)
        Wg = np.array([max(x.get('water', 0) for x in s) for s in sporen], float)
        gew = np.array([getattr(p, 'weight', np.nan) for p in taak.populatie], float)

        # [2026-12-23] Record PER EDITION whether the coastal correction actually
        # applied, and by how much. Without this the arm cannot say which weather it
        # was built on, and the shipped Falmouth arm of 12-19 turned out to be a
        # MIXTURE -- 2013, 2014 and 2018 corrected, the other five not, because
        # Open-Meteo's quota failed intermittently during that build. Differences of
        # up to 1.33 degC between editions of one arm, invisible in the pickle.
        # README issue 29.
        _ku = int(proc['coastal_correction_applied'].sum()) \
            if 'coastal_correction_applied' in proc.columns else -1
        _kg = float(np.nanmean(proc['coastal_correction_degrees'].values)) \
            if 'coastal_correction_degrees' in proc.columns else float('nan')
        uit[jaar] = dict(T=T, R=R, W=100.0 * Wg / (gew * 1000.0), clo=clo,
                         kust_uren=_ku, kust_gem_graden=_kg,
                         WBGT=float(np.nanmean(proc['WBGT'].iloc[vn].values)),
                         MRT=float(np.nanmean(proc['MRT'].iloc[vn].values)),
                         T_lucht=t_lucht, kustcorrectie=bool(kust),
                         lat=cfg['lat'], lon=cfg['lon'], datum=datum, start=cfg['start'],
                         venster_u=cfg['venster_u'], n=N_PER_EDITIE, seed=SEED,
                         profiel=PROFIEL, afstand_km=cfg['afstand_km'],
                         riegel=float(hm.riegel_exponent(cfg['afstand_km'])))
        # [2026-12-21] Een achtervoegsel uit de omgeving, zodat een verkennende run
        # (bijvoorbeeld met de koudehuidlimiet aan, punt 9) naast de verscheepte armen
        # komt te staan in plaats van eroverheen.
        _sfx = os.environ.get('ARM_SUFFIX', '')
        pickle.dump(uit, open('/home/claude/thermopoulos/arm_%s_2026-12-19%s.pkl'
                              % (naam, _sfx), 'wb'))
        print("%s %d: WBGT %.2f  MRT %.1f  T_lucht %.1f  clo %.2f  kust %s  "
              "| T med %.2f  COr med %.2f  vocht med %.2f"
              % (naam, jaar, uit[jaar]['WBGT'], uit[jaar]['MRT'], t_lucht, clo, kust,
                 np.nanmedian(T), np.nanmedian(R), np.nanmedian(uit[jaar]['W'])), flush=True)
    return uit


if __name__ == '__main__':
    bouw(sys.argv[1] if len(sys.argv) > 1 else 'falmouth')
