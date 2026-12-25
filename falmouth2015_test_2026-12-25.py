# [2026-12-25] Falmouth 2015, fully reconstructed and tested against everything
# built on 24 December. The edition that supplies 114 of the 272 EHS cases --
# 42 % of the whole calibration -- and whose 89.8 % above 40.5 degC is the single
# largest warm-side anomaly in the suite (README 27).
#
# Same path as kalibratie_armen.bouw(): cached weather, the coastal flag from
# its JSON, the restored coastal cache, 500 runners, seed 42, profile 1,
# 11.26 km, 10:00 start, clothing from the table at the window mean.
#
# External anchor: DeMartini et al. 2014 (J Athl Train 49(4):478-485), 18 years
# of medical-tent records at this very race, EHS per 1000 finishers
# = 0.004 * exp(0.250 * Tamb). That is a real epidemiological fit on this course,
# not a general curve, so it is the strongest external check the suite has.
import os, sys, json, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
os.chdir('/home/claude/thermopoulos')
import kalibratie_armen as ka
import hestia_model as hm, hestia_bridge as hb
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de

JAAR, NAAM = 2015, 'falmouth'
cfg = ka.EVENEMENTEN[NAAM]
TZ = ka.TZ


def draai(label):
    ka._kustcache_terugzetten()
    datum = cfg['datums'][JAAR]
    df = pd.read_csv('weercache/%s_%s.csv' % (NAAM, JAAR), index_col=0, parse_dates=True)
    kust = bool(json.load(open('weercache/%s_%s.json' % (NAAM, JAAR)))['coastal_active'])
    proc = de.process_weather_data(df, {"population": 0}, cfg['lat'], cfg['lon'], TZ,
                                   coastal_active=kust, roughness_z0=0.03)
    proc.index = (proc.index.tz_localize(TZ) if proc.index.tz is None
                  else proc.index.tz_convert(TZ))
    uu = int(cfg['start'].split(':')[0])
    vn = slice(uu, uu + cfg['venster_u'])
    t_lucht = (float(np.nanmean(proc['T_air'].iloc[vn].values)) if 'T_air' in proc.columns
               else float(np.nanmean(proc.iloc[vn, 0].values)))
    clo = float(hm.kleding_bij_temperatuur(t_lucht)[0])
    wbgt = float(np.nanmean(proc['WBGT'].iloc[vn].values)) if 'WBGT' in proc.columns else float('nan')
    rv = float(np.nanmean(proc['RH_urban'].iloc[vn].values)) if 'RH_urban' in proc.columns else float('nan')
    wind = float(np.nanmean(proc['wind_10m'].iloc[vn].values)) if 'wind_10m' in proc.columns else float('nan')
    print('%s | weer: T_lucht %.2f C, WBGT %.2f, RV %.1f %%, wind10 %.2f m/s, clo %.4f, kust %s'
          % (label, t_lucht, wbgt, rv, wind, clo, kust), flush=True)

    weer = lui.Weer(df=proc, city={'name': NAAM, 'population': 0}, lat=cfg['lat'],
                    lon=cfg['lon'], tz=TZ, label='%s %d' % (NAAM, JAAR), aqi=1)
    inv = u.PopInvoer(evenement=NAAM, populatie='lopers', afstand_km=cfg['afstand_km'],
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo,
                      profiel=ka.PROFIEL, eindpunt='ehs', datum=datum, starttijd=cfg['start'])
    taak = u.bereid_voor(0, inv, weer, ka.N_PER_EDITIE, ka.SEED, True)
    sp = [u._pop_lid(a)[2] for a in u.taak_argumenten(taak, plafond=True)]

    T = np.array([max(x.get('t_rect', -99) for x in s) for s in sp], float)
    T = np.array([max(T[i], float(sp[i][-1].get('t_rect_piek_postfinish') or -99))
                  for i in range(len(sp))], float)
    R = np.array([ka._cormin(s) for s in sp], float)
    kand = np.array([bool(s[-1].get('cv_stopkandidaat_ooit', False)) for s in sp], bool)
    conj = np.array([bool(s[-1].get('conjunctie_ooit_bereikt', False)) for s in sp], bool)
    dr = np.array([float(s[-1].get('cv_dreiging_stijgend_min', 0.0)) for s in sp], float)
    stijg = np.array([float(s[-1].get('cv_max_stijging_uitgeput', np.nan)) for s in sp], float)
    gestopt = np.array([any(bool(x.get('stopped', False)) for x in s) for s in sp], bool)
    reden = [s[-1].get('uitval_reden') for s in sp]
    kern_eerste = []
    for s in sp:
        for k in range(1, len(s)):
            if s[k].get('cv_stopkandidaat'):
                kern_eerste.append(float(s[k].get('t_rect', np.nan))); break
    return dict(label=label, T=T, R=R, kand=kand, conj=conj, dr=dr, stijg=stijg,
                gestopt=gestopt, reden=reden, kern_eerste=np.array(kern_eerste, float),
                t_lucht=t_lucht, wbgt=wbgt, clo=clo)


def rapport(c):
    T, R = c['T'], c['R']
    m = np.isfinite(T) & np.isfinite(R)
    n = int(m.sum())
    ehs = (T >= 40.5) & (R <= hm.CO_RESERVE_CEILING_TOL) & m
    ehe = (T > 39.5) & (R <= hm.CO_RESERVE_CEILING_TOL) & m
    b = hm.bandverdeling(T)
    print('\n--- %s: %d geldige lopers van %d ---' % (c['label'], n, len(T)))
    print('  piekkern   mediaan %.3f   P90 %.3f   max %.3f' %
          (np.nanmedian(T), np.nanpercentile(T[m], 90), np.nanmax(T)))
    print('  boven 40,5 %.1f %%   boven 42,0 %.1f %%   boven 43,0 %.1f %%' %
          (100.0*np.mean(T[m] >= 40.5), 100.0*np.mean(T[m] > 42.0), 100.0*np.mean(T[m] > 43.0)))
    print('  banden     gevalideerd %.1f %%  verhoogde onzekerheid %.1f %%  geen fysiologie %.1f %%'
          % (b['gevalideerd'], b['verhoogde_onzekerheid'], b['geen_fysiologie']))
    print('  EHS %d (%.2f %%)   EHE %d (%.2f %%)' %
          (ehs.sum(), 100.0*ehs.sum()/n, ehe.sum(), 100.0*ehe.sum()/n))
    print('  EHS per 1000 lopers, HESTIA  : %.1f' % (1000.0*ehs.sum()/n))
    print('  EHS per 1000, DeMartini 2014 : %.1f   (18 jaar tentgegevens, deze race)'
          % hb.falmouth_ehs_per_1000(c['t_lucht']))
    print('  stopkandidaat %.1f %%   daarvan nooit in de conjunctie %d   mediane kern bij eerste %.2f C'
          % (100.0*c['kand'].mean(), int((c['kand'] & ~c['conj']).sum()),
             float(np.nanmedian(c['kern_eerste'])) if len(c['kern_eerste']) else float('nan')))
    if c['kand'].any():
        print('  stijgt tijdens uitputting %.1f %% van de kandidaten, steilste %.4f C/min'
              % (100.0*np.mean(c['dr'][c['kand']] > 0), float(np.nanmax(c['stijg'][c['kand']]))))
    ni = sum(1 for x in c['reden'] if x == 'instorting')
    ne = sum(1 for x in c['reden'] if x == 'omgeving')
    print('  gestopt %.1f %%  (instorting %d, omgeving %d)' % (100.0*c['gestopt'].mean(), ni, ne))
    return dict(n=n, ehs=int(ehs.sum()), ehe=int(ehe.sum()), band=b)


if __name__ == '__main__':
    print(__doc__)
    basis = draai('BASIS (verscheept, uitvalmodel uit)')
    rb = rapport(basis)
    with open('falmouth2015_test_2026-12-25.pkl', 'wb') as f:
        pickle.dump({'basis': basis}, f)
    print('\nopgeslagen')
