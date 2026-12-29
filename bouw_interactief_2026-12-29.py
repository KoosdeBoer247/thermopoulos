# [2026-12-29] Builds the interactive page from the precomputed grid.
#
# The page is generated, never hand-edited, so it cannot drift from the suite:
# every number in it comes out of generiek_raster_2026-12-29.npy, and the
# calibration values and the commit hash go into its footer. After any
# recalibration, re-run the grid and then this, and the page is current again.
#
# What the page deliberately does NOT do (README issues 36, 37, 39, 40):
#   - no rate per 1000 as its headline; the headline is the field's state
#   - no value outside the computed grid, and no year or scenario control
#   - no interval without the line saying it is sampling spread only
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm

RNG = np.random.default_rng(20261229)
sig = lambda x: 1.0 / (1.0 + np.exp(-x))


def bouw():
    niveaus = list(np.load('generiek_raster_2026-12-29.npy', allow_pickle=True))
    T0, L0 = niveaus[0]['tempo'], niveaus[0]['leeftijd']
    TG = np.percentile(T0, [33.3, 66.7]); LG = np.percentile(L0, [33.3, 66.7])
    tempo_banden = [(-np.inf, TG[0]), (TG[0], TG[1]), (TG[1], np.inf)]
    leef_banden = [(-np.inf, LG[0]), (LG[0], LG[1]), (LG[1], np.inf)]

    data = []
    for nv in niveaus:
        rij = dict(wbgt=round(float(nv['wbgt']), 2), lucht=round(float(nv['t_lucht']), 2),
                   clo=round(float(nv['clo']), 4),
                   band=[round(float(nv['band'][k]), 1) for k in
                         ('gevalideerd', 'verhoogde_onzekerheid', 'geen_fysiologie')],
                   piek=round(float(np.nanmedian(nv['T'])), 2),
                   kand=round(100.0 * float(nv['kand'].mean()), 1),
                   kern=round(100.0 * float(nv['kern'].mean()), 1),
                   regel=nv['regel'], curven={}, profiel={})
        for ep in ('ehs', 'ehe'):
            a = hm.COLLAPSE_ENDPOINTS[ep]['intercept_kal']
            g = hm.COLLAPSE_ENDPOINTS[ep].get('gain_kal', hm.Z_GAIN)
            per = []
            for li, (llo, lhi) in enumerate(leef_banden):
                for ti, (tlo, thi) in enumerate(tempo_banden):
                    m = ((nv['leeftijd'] >= llo) & (nv['leeftijd'] < lhi) &
                         (nv['tempo'] >= tlo) & (nv['tempo'] < thi))
                    p = 1000.0 * sig(a + g * nv['Z'][m])
                    bs = np.array([RNG.choice(p, size=p.size, replace=True).mean()
                                   for _ in range(1500)]) if p.size else np.array([np.nan])
                    per.append(dict(l=li, t=ti, n=int(p.size),
                                    y=round(float(p.mean()), 4),
                                    lo=round(float(np.percentile(bs, 2.5)), 4),
                                    hi=round(float(np.percentile(bs, 97.5)), 4)))
            rij['curven'][ep] = per
        # profile: loaded against the rest, on what a responder can see
        for maat, lab in (('stopkandidaat', nv['kand']), ('kern', nv['kern'])):
            d = {}
            for naam, v in (('leeftijd', nv['leeftijd']), ('BMI', nv['BMI']),
                            ('tempo', nv['tempo'])):
                if 0 < lab.sum() < len(lab):
                    d[naam] = [round(float(np.nanmedian(v[lab])), 2),
                               round(float(np.nanmedian(v[~lab])), 2)]
            if 0 < lab.sum() < len(lab):
                d['man'] = [round(100.0 * float(nv['man'][lab].mean()), 0),
                            round(100.0 * float(nv['man'][~lab].mean()), 0)]
            rij['profiel'][maat] = d
        data.append(rij)
        print('  WBGT %.1f verwerkt' % rij['wbgt'], flush=True)

    commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'],
                            capture_output=True, text=True).stdout.strip()
    meta = dict(
        commit=commit, gemaakt='2026-12-29', afstand_km=16.0, start='14:00',
        n=int(len(niveaus[0]['T'])), rv=55.0, wind=3.0,
        tempo_grens=[round(float(TG[0]), 2), round(float(TG[1]), 2)],
        leef_grens=[round(float(LG[0]), 0), round(float(LG[1]), 0)],
        kal={k: dict(intercept=round(float(hm.COLLAPSE_ENDPOINTS[k]['intercept_kal']), 6),
                     gain=round(float(hm.COLLAPSE_ENDPOINTS[k].get('gain_kal', hm.Z_GAIN)), 6))
             for k in ('ehs', 'ehe')},
        gewichten=[float(x) for x in hm.Z_WEIGHTS], klinisch=float(hm.T_AUC_KLINISCH))

    # [2026-12-29] The cool end is NOT monotone, and the page must say so rather
    # than let a reader think it is a bug. At WBGT 18 the air is 16.7 degC and the
    # clothing table gives 0.29 clo; at WBGT 20 it is 19.1 degC and 0.21 clo. The
    # extra insulation outweighs the cooler air, so the load at 18 is HIGHER than
    # at 20 -- the cold-side inversion the suite has been working on (README 6).
    # Find the range where the stop-candidate share has not yet recovered to its
    # value at the lowest level, and hand it to the page.
    k = [r['kand'] for r in data]
    w = [r['wbgt'] for r in data]
    eind = None
    for q in range(1, len(k)):
        if k[q] >= k[0]:
            eind = (w[q - 1] + (k[0] - k[q - 1]) / (k[q] - k[q - 1]) * (w[q] - w[q - 1])
                    if k[q] != k[q - 1] else w[q])
            break
    meta['omkering'] = ([round(float(w[0]), 2), round(float(eind), 2)]
                        if eind is not None and eind > w[0] else None)
    meta['clo_bij'] = [[round(float(r['wbgt']), 2), round(float(r['clo']), 4)] for r in data]
    return data, meta


if __name__ == '__main__':
    from paginasjabloon_2026_12_29 import HTML
    d, m = bouw()
    payload = dict(data=d, meta=m)
    json.dump(payload, open('interactief_data.json', 'w'), indent=1)
    html = HTML.replace('__DATA__', json.dumps(payload, separators=(',', ':')))
    io_open = open('hittebelasting_16km.html', 'w', encoding='utf-8')
    io_open.write(html); io_open.close()
    print('geschreven: interactief_data.json en hittebelasting_16km.html '
          '(%d niveaus, commit %s, %.0f kB)' % (len(d), m['commit'], len(html) / 1024))
