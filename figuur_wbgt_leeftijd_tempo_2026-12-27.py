# [2026-12-27] WBGT x age x pace -> EHS/EHE probability, with intervals.
# Shows: 6 panels, WBGT across, probability per 1000 up (log), three pace bands
# coloured, three age bands as columns, EHS on top and heat exhaustion below.
# Bands are bootstrap 95 % intervals over the simulated runners in each cell.
import glob as _glob, os, pathlib, sys
import numpy as np, pickle
sys.path.insert(0, '/home/claude/thermopoulos')
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
    exec(pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found").read_text(encoding="utf-8"))
except OSError:
    print("figure helpers not loaded")
    apply_figure_style = lambda **k: None
    set_frame = panel_letter = goodness_arrow = check_figure = lambda *a, **k: None
    panel_crops = lambda *a, **k: {}
    render_check = lambda *a, **k: dict.fromkeys(("overlaps", "outside", "cut", "small", "on_data"), ())

import matplotlib.pyplot as plt
import hestia_model as hm

cel = pickle.load(open('wbgt_leeftijd_tempo_2026-12-27.pkl', 'rb'))
E = hm.COLLAPSE_ENDPOINTS
sig = lambda x: 1.0 / (1.0 + np.exp(-x))
L0, T0 = cel[0]['leeftijd'], cel[0]['tempo']
LG = np.percentile(L0, [33.3, 66.7])
TG = np.percentile(T0, [33.3, 66.7])
LEEFT = [(-np.inf, LG[0], 'tot %.0f jaar' % LG[0]),
         (LG[0], LG[1], '%.0f tot %.0f jaar' % (LG[0], LG[1])),
         (LG[1], np.inf, '%.0f jaar en ouder' % LG[1])]
TEMPO = [(-np.inf, TG[0], 'sneller dan %.2f min/km' % TG[0]),
         (TG[0], TG[1], '%.2f tot %.2f min/km' % (TG[0], TG[1])),
         (TG[1], np.inf, 'langzamer dan %.2f min/km' % TG[1])]
KLEUR = ['#B2182B', '#4D4D4D', '#2166AC']
MARK = ['o', 's', '^']
STREEP = ['-', '--', ':']
RNG = np.random.default_rng(20261227)


def cijfers(ep):
    a, g = E[ep]['intercept_kal'], E[ep].get('gain_kal', hm.Z_GAIN)
    uit = {}
    for li, (lo, hi, _) in enumerate(LEEFT):
        for ti, (tlo, thi, _) in enumerate(TEMPO):
            x, y, lo95, hi95, nn = [], [], [], [], []
            for c in cel:
                m = ((c['leeftijd'] >= lo) & (c['leeftijd'] < hi) &
                     (c['tempo'] >= tlo) & (c['tempo'] < thi))
                z = c['Z'][m]
                if z.size == 0:
                    continue
                p = 1000.0 * sig(a + g * z)
                bs = np.array([RNG.choice(p, size=p.size, replace=True).mean()
                               for _ in range(2000)])
                x.append(c['wbgt']); y.append(p.mean()); nn.append(p.size)
                lo95.append(np.percentile(bs, 2.5)); hi95.append(np.percentile(bs, 97.5))
            uit[(li, ti)] = (np.array(x), np.array(y), np.array(lo95), np.array(hi95), nn)
    return uit


band = np.array([hm.bandverdeling(c['T'])['gevalideerd'] for c in cel], float)
wb = np.array([c['wbgt'] for c in cel], float)
grens = float(np.interp(50.0, band[::-1], wb[::-1]))

apply_figure_style(sizes=(12, 11, 10))
fig, axen = plt.subplots(2, 3, figsize=(9.9, 6.9), sharex=True, sharey='row',
                         layout='constrained')
for ri, (ep, naam) in enumerate((('ehs', 'Hitteberoerte (EHS)'),
                                 ('ehe', 'Hitte-uitputting (EHE)'))):
    d = cijfers(ep)
    for li in range(3):
        ax = axen[ri, li]
        ax.axvspan(grens, wb.max() + 0.6, color='#C8C8C8', alpha=0.35, lw=0, zorder=0)
        for ti in range(3):
            x, y, lo, hi, nn = d[(li, ti)]
            ax.fill_between(x, lo, hi, color=KLEUR[ti], alpha=0.18, lw=0, zorder=1)
            ax.plot(x, y, STREEP[ti], color=KLEUR[ti], marker=MARK[ti], ms=4.5,
                    lw=1.6, zorder=2,
                    label=TEMPO[ti][2] if (ri == 0 and li == 0) else None)
        ax.set_yscale('log')
        ax.set_yticks([0.5, 1, 2, 5, 10, 20])
        ax.set_yticklabels(['0,5', '1', '2', '5', '10', '20'])
        ax.set_xticks(list(wb))
        ax.set_xticklabels(['%.1f' % v for v in wb])
        ax.margins(x=0.04)
        if ri == 0:
            ax.set_title(LEEFT[li][2])
        if li == 0:
            ax.set_ylabel('%s\nper 1000 lopers' % naam)
        if ri == 1 and li == 1:
            ax.set_xlabel('WBGT tijdens het startvenster (°C)')
        ax.text(0.03, 0.95, 'n = %d' % d[(li, 0)][4][0] if False else
                'n = %d, %d, %d' % tuple(d[(li, t)][4][0] for t in range(3)),
                transform=ax.transAxes, va='top', ha='left', fontsize=10, color='#6B6B6B')

h, lab = axen[0, 0].get_legend_handles_labels()
h.append(plt.Rectangle((0, 0), 1, 1, color='#C8C8C8', alpha=0.35))
lab.append('model buiten zijn gevalideerde band (minder dan de helft\nvan het veld onder 40,5 °C)')
# The bands are narrow and would otherwise read as precision. They are the
# sampling interval over the simulated runners and nothing else; the
# calibration uncertainty is far larger and is not drawn (README 37, 39). It
# goes in the legend's title so the layout keeps room for it.
leg = fig.legend(h, lab, loc='outside lower center', ncols=2, frameon=False,
                 title='Banden: 95 % bootstrap-interval over de gesimuleerde lopers in die cel — '
                       'ALLEEN steekproefspreiding.\nDe onzekerheid in de kalibratie zelf is veel '
                       'groter en staat hier niet in.')
leg.get_title().set_color('#6B6B6B')
leg.get_title().set_fontsize(10)
leg.get_title().set_ha('left')
fig.suptitle('Dam tot Damloop 2024, 16,1 km, 14:00 — tempo weegt zwaar, leeftijd nauwelijks',
             ha='left', x=0.01)
fig.savefig('figuur_wbgt_leeftijd_tempo_2026-12-27.png')
check_figure(fig, 'figuur_wbgt_leeftijd_tempo_2026-12-27.png',
             final_width_in=9.9, min_pt=10)
print('gevalideerde band per WBGT:', dict(zip(['%.1f' % v for v in wb], band.round(1))))
print('grens waar de helft van het veld buiten de band valt: WBGT %.2f' % grens)
