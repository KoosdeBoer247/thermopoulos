# [2026-12-24] The author's three categories, measured. Reporting only.
#
# 1 PHYSIOLOGICAL STOP CANDIDATE: computed cardiovascular reserve exhausted.
# 2 ELEVATED THERMAL THREAT: on top of 1, the core is still rising, or past 40.5.
# 3 ACTUAL DROPOUT: observed, or modelled separately (issue 34, off by default).
#
# The question this answers: how many runners the existing 'point of no return'
# conjunction (T_rect > 40.5 AND reserve gone) could not see, because their
# reserve went while they were still below the clinical threshold.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import Thermopoulos_Data_Engine as de

LAT, LON, TZ = 51.84, 5.86, 'Europe/Amsterdam'
DATUM, START, KM, N, SEED = '2012-07-15', '12:00', 15.0, 200, 42


def cel(t_air, rh=50.0, wind10=4.0):
    idx = pd.date_range(DATUM + ' 00:00', periods=48, freq='1h')
    hr = np.asarray(idx.hour, float)
    sw = np.where((hr >= 6) & (hr <= 20), np.clip(700*np.sin(np.pi*(hr-6)/14.0), 0, None), 0.0)
    raw = pd.DataFrame({'T_air_rural': t_air, 'RH': rh, 'pressure': 1015.0,
                        'wind_10m': wind10, 'solar_radiation': sw, 'cloud_cover': 20.0}, index=idx)
    proc = de.process_weather_data(raw, {"population": 0}, LAT, LON, TZ,
                                   coastal_active=False, roughness_z0=0.03)
    proc.index = proc.index.tz_localize(TZ)
    clo = float(hm.kleding_bij_temperatuur(t_air)[0])
    weer = lui.Weer(df=proc, city={'name': 'test', 'population': 0}, lat=LAT, lon=LON, tz=TZ,
                    label='%.0fC' % t_air, aqi=1)
    inv = u.PopInvoer(evenement='stopkandidaat', populatie='lopers', afstand_km=KM,
                      eigen_tempo=True, activiteit=1, duur_h=None, clo=clo, profiel=1,
                      eindpunt='ehs', datum=DATUM, starttijd=START)
    t = u.bereid_voor(0, inv, weer, N, SEED, True)
    res = [u._pop_lid(a)[2] for a in u.taak_argumenten(t, plafond=True)]

    Tpk = np.array([max(x.get('t_rect', -99) for x in r) for r in res], float)
    Tpk = np.array([max(Tpk[i], float(res[i][-1].get('t_rect_piek_postfinish') or -99))
                    for i in range(len(res))], float)
    R = np.array([min([float(x.get('co_reserve', np.inf)) for x in r
                       if np.isfinite(float(x.get('co_reserve', np.nan)))] or [np.nan]) for r in res], float)
    kand = np.array([bool(r[-1].get('cv_stopkandidaat_ooit', False)) for r in res], bool)
    kand_min = np.array([float(r[-1].get('cv_stopkandidaat_min', 0.0)) for r in res], float)
    dr_stijg = np.array([float(r[-1].get('cv_dreiging_stijgend_min', 0.0)) for r in res], float)
    dr_grens = np.array([float(r[-1].get('cv_dreiging_grens_min', 0.0)) for r in res], float)
    conj = np.array([bool(r[-1].get('conjunctie_ooit_bereikt', False)) for r in res], bool)
    stijg = np.array([float(r[-1].get('cv_max_stijging_uitgeput', np.nan)) for r in res], float)
    # the runners the existing conjunction could not see: candidate, never conjunction
    onzichtbaar = kand & ~conj
    # and the core at the moment they first became a candidate, below 40.5?
    onder = []
    for r in res:
        eerste = r[-1].get('cv_stopkandidaat_eerste_min')
        if eerste is None:
            continue
        el = 0.0
        for k in range(1, len(r)):
            if r[k].get('cv_stopkandidaat'):
                onder.append(float(r[k].get('t_rect', np.nan)))
                break
    onder = np.array(onder, float)
    m = np.isfinite(Tpk) & np.isfinite(R)
    ehs = (Tpk >= 40.5) & (R <= 0.05) & m
    return dict(t_air=t_air, Tpk=Tpk, R=R, kand=kand, kand_min=kand_min,
                dr_stijg=dr_stijg, dr_grens=dr_grens, conj=conj, onzichtbaar=onzichtbaar,
                t_bij_eerste=onder, stijg=stijg, ehs=ehs, geldig=m,
                wbgt=float(np.nanmean(proc['WBGT'].iloc[12:14].values)))


if __name__ == '__main__':
    print(__doc__)
    print('%5s %6s | %9s %9s %9s %10s | %8s %7s' % (
        'T', 'WBGT', 'candidate', 'rising', 'past 40.5', 'conjunction',
        'med peak', 'EHS %'))
    rijen = []
    for ta in (10, 20, 30, 40):
        c = cel(float(ta)); n = int(c['geldig'].sum())
        print('%5.0f %6.2f | %8.1f%% %8.1f%% %8.1f%% %9.1f%% | %8.3f %6.1f%%' % (
            ta, c['wbgt'], 100.0*c['kand'].mean(),
            100.0*np.mean(c['dr_stijg'] > 0), 100.0*np.mean(c['dr_grens'] > 0),
            100.0*c['conj'].mean(), float(np.nanmedian(c['Tpk'])),
            100.0*c['ehs'].sum()/max(n, 1)))
        rijen.append(c)
    print()
    print('WHAT THE EXISTING CONJUNCTION COULD NOT SEE')
    print('%5s | %12s %14s | %22s' % ('T', 'candidates', 'never conj.', 'core when first candidate'))
    for c in rijen:
        tb = c['t_bij_eerste']
        print('%5.0f | %11d %13d | %10s  (min %s, max %s)' % (
            c['t_air'], int(c['kand'].sum()), int(c['onzichtbaar'].sum()),
            ('%.2f' % np.nanmedian(tb)) if len(tb) else '-',
            ('%.2f' % np.nanmin(tb)) if len(tb) else '-',
            ('%.2f' % np.nanmax(tb)) if len(tb) else '-'))
    print()
    print('TIME AS A CANDIDATE, AND WHETHER SLOWING CONTAINED THE HEAT')
    print('%5s | %14s %16s %22s' % ('T', 'median min', 'median rising min', 'max rise while exhausted'))
    for c in rijen:
        k = c['kand']
        if not k.any():
            print('%5.0f | %14s %16s %22s' % (c['t_air'], '-', '-', '-')); continue
        print('%5.0f | %14.1f %16.1f %18.4f C/min' % (
            c['t_air'], float(np.nanmedian(c['kand_min'][k])),
            float(np.nanmedian(c['dr_stijg'][k])), float(np.nanmax(c['stijg'][k]))))
    with open('stopkandidaat_sweep_2026-12-24.pkl', 'wb') as f:
        pickle.dump(rijen, f)
