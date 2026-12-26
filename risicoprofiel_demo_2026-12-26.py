# [2026-12-26] The risk profile on two real-shaped scenarios.
#
# DtD 2024 as it was (23.40 degC, WBGT 24.30) and the same race on a hot day
# (+6 degC), to see whether the profile the physiology picks out is STABLE --
# whether a responder briefed on a mild day would be looking for the same people
# on a severe one.
import sys, warnings, numpy as np, pandas as pd, pickle
warnings.simplefilter('ignore'); sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import hestia_populatie_ui as u, hestia_loper_ui as lui
import risicoprofiel as rp

TZ, KM, START, N, SEED = 'Europe/Amsterdam', 16.1, '14:00', 500, 42
LAT, LON = 52.3676, 4.9041


def proc_voor(dT):
    d = pd.read_excel('DtD2024_Amsterdam_hindcast.xlsx')
    d = d.set_index(pd.to_datetime(d['time'])).drop(columns=['time'])
    d.index = d.index.tz_localize(TZ)
    if dT:
        for k in ('T_air_rural', 'T_air_urban', 'T_globe', 'MRT', 'T_wetbulb', 'WBGT'):
            if k in d.columns:
                d[k] = d[k] + dT
    return d


def draai(dT, label):
    proc = proc_voor(dT)
    uu = int(START.split(':')[0]); vn = slice(uu, uu + 2)
    t_lucht = float(np.nanmean(proc['T_air_urban'].iloc[vn].values))
    clo = float(hm.kleding_bij_temperatuur(t_lucht)[0])
    w = lui.Weer(df=proc, city={'name': 'Amsterdam', 'population': 0}, lat=LAT, lon=LON,
                 tz=TZ, label=label, aqi=1)
    inv = u.PopInvoer(evenement='dtd', populatie='lopers', afstand_km=KM, eigen_tempo=True,
                      activiteit=1, duur_h=None, clo=clo, profiel=1, eindpunt='ehs',
                      datum='2024-09-22', starttijd=START)
    t = u.bereid_voor(0, inv, w, N, SEED, True)
    args = list(u.taak_argumenten(t, plafond=True))
    res = [u._pop_lid(a)[2] for a in args]
    deeln = list(t.populatie)
    print('%s | T_lucht %.2f C, WBGT %.2f, clo %.4f, %d deelnemers'
          % (label, t_lucht, float(np.nanmean(proc['WBGT'].iloc[vn].values)), clo, len(deeln)),
          flush=True)
    return deeln, res, t_lucht


if __name__ == '__main__':
    print(__doc__)
    bewaar = {}
    for dT, label in ((0.0, 'DtD 2024 zoals hij was'), (6.0, 'DtD bij +6 C')):
        deeln, res, t_lucht = draai(dT, label)
        if not deeln:
            print('   (geen deelnemersobjecten op de taak gevonden)'); continue
        for maat in ('stopkandidaat', 'kern'):
            tekst, cijfers = rp.rapport(deeln, res, '%s [%s]' % (label, maat), maat=maat)
            print(); print(tekst); print()
        bewaar[label] = dict(deeln=deeln, res=res, t_lucht=t_lucht)
    pickle.dump({k: dict(t_lucht=v['t_lucht']) for k, v in bewaar.items()},
                open('risicoprofiel_demo_2026-12-26.pkl', 'wb'))
