# [2026-12-22] De kledingtabel maakt bij 18,0 C een stap van clo 0,30 naar 0,20.
# Boston 2019 (lucht 17,6 C) valt net aan de warme kant van 18 en krijgt 0,30;
# 2017 (18,9 C) en 2016 (18,8 C) krijgen 0,20. Dat verschil van 1,3 C in lucht
# gaat in de verscheepte arm samen met sd 0,865 tegen 0,333 en 25,2 % tegen 1,2 %
# boven 40 C. Hier gemeten hoe sterk de uitkomst van die ene tabelstap afhangt.
import sys, os, json, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0,'/home/claude/thermopoulos')
import Thermopoulos_Data_Engine as de, hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui

TZ, N, SEED, PROFIEL = 'America/New_York', 500, 42, 1
CFG = dict(lat=42.2287, lon=-71.5226, afstand_km=42.195, start='10:00', venster_u=6)
JAREN = {2019: '2019-04-15', 2017: '2017-04-17'}

def laad(jaar, datum):
    csv = os.path.join('weercache', 'boston_%d.csv' % jaar)
    mta = os.path.join('weercache', 'boston_%d.json' % jaar)
    df = pd.read_csv(csv, index_col=0, parse_dates=True)
    kust = bool(json.load(open(mta))['coastal_active'])
    proc = de.process_weather_data(df, {"population":0}, CFG['lat'], CFG['lon'], TZ,
                                   coastal_active=kust, roughness_z0=0.03)
    proc.index = proc.index.tz_localize(TZ) if proc.index.tz is None else proc.index.tz_convert(TZ)
    return proc

uit = {}
for jaar, datum in JAREN.items():
    proc = laad(jaar, datum)
    uu = int(CFG['start'].split(':')[0]); vn = slice(uu, uu + CFG['venster_u'])
    t_lucht = float(np.nanmean(proc['T_air_urban'].iloc[vn].values))
    kl = hm.kleding_bij_temperatuur(t_lucht)
    clo_tabel = float(kl[0] if isinstance(kl,(tuple,list)) else kl)
    print('Boston %d: lucht %.2f C -> tabel geeft clo %.2f' % (jaar, t_lucht, clo_tabel), flush=True)
    weer = lui.Weer(df=proc, city={'name':'boston','population':0}, lat=CFG['lat'],
                    lon=CFG['lon'], tz=TZ, label='boston %d' % jaar, aqi=1)
    for clo in (0.20, 0.25, 0.30, 0.40):
        inv = u.PopInvoer(evenement='boston', populatie='lopers', afstand_km=CFG['afstand_km'],
                          eigen_tempo=True, activiteit=1, duur_h=None, clo=clo,
                          profiel=PROFIEL, eindpunt='ehs', datum=datum, starttijd=CFG['start'])
        taak = u.bereid_voor(0, inv, weer, N, SEED, True)
        sporen = [u._pop_lid(a)[2] for a in u.taak_argumenten(taak, plafond=True)]
        T = np.array([max(x.get('t_rect',-99) for x in s) for s in sporen], float)
        T = np.array([max(T[i], float(sporen[i][-1].get('t_rect_piek_postfinish') or -99))
                      for i in range(len(sporen))], float)
        R = np.array([min([x['co_reserve'] for x in s if x.get('co_reserve') is not None] or [np.nan])
                      for s in sporen], float)
        ehs = float(np.mean((T >= 40.5) & (R <= 0.05)))
        uit[(jaar, clo)] = dict(T=T, R=R, t_lucht=t_lucht, clo_tabel=clo_tabel)
        pickle.dump(uit, open('kledingstap_2026-12-22.pkl','wb'))
        print('  clo %.2f%s  med T %.2f  sd %.3f  >=40 C %5.1f %%  EHS-criterium %5.2f %%'
              % (clo, ' <- tabel' if abs(clo-clo_tabel)<1e-9 else '        ',
                 np.nanmedian(T), np.nanstd(T), 100*np.nanmean(T>=40.0), 100*ehs), flush=True)
