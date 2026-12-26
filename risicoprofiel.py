"""Which PROFILE gets into trouble -- physiology only, no calibration.

[2026-12-26] Built at the author's request, for emergency responders.

Why this exists. Everything the suite reports as a rate per 1000 passes through
a fitted intercept and gain, and those cannot be validated across events: an
observed count depends on the medical density and the case definitions of the
event that produced it (README issues 36, 37, 39). What does NOT pass through
any fitted constant is the per-runner trajectory. The proof is in the record:
when the whole calibration was replaced on 2026-12-25, 48 of 14760 fields in the
golden reference moved, every one of them in the collapse-probability outputs and
not one in a trajectory.

So the question "who is carrying the heaviest load" is answerable from physiology
alone, and the answer does not move when the calibration does. That is a stronger
claim than any incidence figure in this suite.

Two honest limits, stated here because they decide what the output is FOR:

1. These are PROFILES, not persons. The population is sampled from
   distributions, so runner 147 is not at the start line. The output says which
   characteristics carry the load and what share of a field like this they are;
   it cannot produce bib numbers.

2. The ORDERING survives a level error, the THRESHOLD CROSSING does not. That a
   heavy runner with a low VO2max at this pace stores more heat than a light
   trained one is real physiology and holds even if every core temperature is
   half a degree too high. How MANY cross 40.5 degC moves with that half degree,
   and in the warm band README 27 and 31 say it does. So: rank with this, and do
   not count with it.

Everything the report names is something a responder can SEE or ASK within
seconds -- age, sex, build, pace, and whether painkillers were taken. VO2max,
body-fat percentage and sweat factor drive the physiology but are useless at a
first-aid post, so they are reported only as background.
"""
import numpy as np

# What a responder can establish at the roadside, and what only the model knows.
WAARNEEMBAAR = ('leeftijd', 'geslacht', 'BMI', 'tempo_min_per_km', 'nsaid')
ACHTERGROND = ('vo2max', 'vetpercentage', 'zweetfactor', 'pct_vo2max', 'gewicht')


def kenmerken(deelnemers):
    """Pull the per-runner characteristics into one array-of-dicts."""
    uit = []
    for p in deelnemers:
        g = float(getattr(p, 'weight', np.nan))
        h = float(getattr(p, 'height', np.nan))
        uit.append(dict(
            leeftijd=float(getattr(p, 'age', np.nan)),
            geslacht=str(getattr(p, 'gender', '?')),
            BMI=(g / (h * h) if np.isfinite(g) and np.isfinite(h) and h > 0 else np.nan),
            tempo_min_per_km=float(getattr(p, 'pace_min_per_km', np.nan)),
            nsaid=bool(getattr(p, 'nsaid_gebruik', False)),
            vo2max=float(getattr(p, 'vo2max', np.nan)),
            vetpercentage=float(getattr(p, 'body_fat_pct', np.nan)),
            zweetfactor=float(getattr(p, 'sweat_factor', np.nan)),
            pct_vo2max=float(getattr(p, 'pct_vo2max', np.nan)),
            gewicht=g))
    return uit


def belast(resultaten, maat='stopkandidaat', t_grens=40.5):
    """Who carries the load, by PHYSIOLOGY alone.

    'stopkandidaat' -- the computed cardiovascular reserve ran out at some point
        (README issue 35). The purest marker: no temperature threshold, no
        fitted constant, and it fires on the conjunction the literature
        supports rather than on core temperature alone.
    'kern'          -- peak core at or above t_grens. Depends on the level,
        which is why the docstring above says to rank and not to count.
    'beide'         -- either of the two.
    """
    k = np.array([bool(r[-1].get('cv_stopkandidaat_ooit', False)) for r in resultaten], bool)
    T = np.array([max([float(x.get('t_rect', -99)) for x in r] +
                      [float(r[-1].get('t_rect_piek_postfinish') or -99)]) for r in resultaten], float)
    t = T >= t_grens
    return dict(stopkandidaat=k, kern=t, beide=(k | t))[maat], T


def _scheiding(a, b):
    """Standardised difference between two groups: how far apart, in sd."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if len(a) < 2 or len(b) < 2:
        return float('nan')
    s = np.sqrt((np.var(a, ddof=1) + np.var(b, ddof=1)) / 2.0)
    return float((np.mean(a) - np.mean(b)) / s) if s > 0 else float('nan')


def zoek_regel(ken, lab, rng=None):
    """Find a rule on HALF the field and report it on the other half.

    [2026-12-26, corrected the same day] The first version searched and scored on
    the same runners, and it showed: the best rule came out as
    "age >= 37 AND pace <= 5.9" on DtD as it was, "pace <= 5.3" on the same run
    scored by core temperature, and "pace <= 6.2" at +6 degC. A rule whose
    variables change with the weather is a rule fitted to noise. Searching on one
    half and reporting on the other gives a number a responder can believe, and
    it is free -- no extra simulation.
    """
    rng = rng or np.random.default_rng(20261226)
    n = len(lab)
    idx = rng.permutation(n)
    zoek, toets = idx[:n // 2], idx[n // 2:]
    kandidaat = _zoek_regel_kaal([ken[i] for i in zoek], lab[zoek])
    if kandidaat is None:
        return None
    m = _pas_regel_toe(ken, kandidaat['regel'])
    mt, lt = m[toets], lab[toets]
    tp = int((mt & lt).sum())
    kandidaat.update(
        gemarkeerd=int(mt.sum()), tp=tp,
        raak=tp / max(int(mt.sum()), 1),
        gevangen=tp / max(int(lt.sum()), 1),
        basis=float(lt.mean()), n_toets=int(len(toets)), uitgehouden=True)
    return kandidaat


def _pas_regel_toe(ken, regel):
    m = np.ones(len(ken), bool)
    for naam, richting, d in regel:
        v = np.array([k[naam] for k in ken], float)
        m &= (v >= d) if richting == 'boven' else (v <= d)
    return m


def _zoek_regel_kaal(ken, lab):
    """The best one- and two-variable rule a human can actually apply.

    Deliberately a threshold rule over observable variables and nothing more:
    no fitted classifier, no weights to tune, nothing that needs a laptop at
    the finish. It is reported WITH its hit rate and its false flags so the
    reader can judge it, not trust it.
    """
    n = len(lab)
    kandidaten = []
    assen = [('leeftijd', 'boven'), ('BMI', 'boven'), ('tempo_min_per_km', 'onder'),
             ('tempo_min_per_km', 'boven')]
    drempels = {}
    for naam, _ in assen:
        v = np.array([k[naam] for k in ken], float)
        drempels[naam] = np.unique(np.nanpercentile(v, np.arange(10, 95, 5)))

    def masker(naam, richting, d):
        v = np.array([k[naam] for k in ken], float)
        return (v >= d) if richting == 'boven' else (v <= d)

    enkel = []
    for naam, richting in assen:
        for d in drempels[naam]:
            m = masker(naam, richting, d)
            if m.sum() < 0.05 * n or m.sum() > 0.80 * n:
                continue
            enkel.append((naam, richting, float(d), m))
    for naam, richting, d, m in enkel:
        tp = int((m & lab).sum())
        kandidaten.append(dict(regel=[(naam, richting, d)], m=m, tp=tp,
                               gevangen=tp / max(int(lab.sum()), 1),
                               raak=tp / max(int(m.sum()), 1), gemarkeerd=int(m.sum())))
    for i in range(len(enkel)):
        for j in range(i + 1, len(enkel)):
            if enkel[i][0] == enkel[j][0]:
                continue
            m = enkel[i][3] & enkel[j][3]
            if m.sum() < 0.05 * n:
                continue
            tp = int((m & lab).sum())
            kandidaten.append(dict(regel=[enkel[i][:3], enkel[j][:3]], m=m, tp=tp,
                                   gevangen=tp / max(int(lab.sum()), 1),
                                   raak=tp / max(int(m.sum()), 1), gemarkeerd=int(m.sum())))
    if not kandidaten:
        return None
    # balance catching the loaded group against not flagging everyone
    for c in kandidaten:
        c['score'] = (2 * c['gevangen'] * c['raak'] / (c['gevangen'] + c['raak'])
                      if (c['gevangen'] + c['raak']) > 0 else 0.0)
    return max(kandidaten, key=lambda c: c['score'])


def rapport(deelnemers, resultaten, label='', maat='stopkandidaat'):
    """A plain report of which profile carries the load. Returns the figures."""
    ken = kenmerken(deelnemers)
    lab, T = belast(resultaten, maat)
    n, nb = len(lab), int(lab.sum())
    regels = []
    pr = regels.append
    pr('RISICOPROFIEL%s' % (' -- ' + label if label else ''))
    pr('Uit de fysiologie alleen. Geen intercept, geen versterking, geen tarief.')
    pr('')
    pr('  veld %d lopers, waarvan %d (%.1f %%) %s' %
       (n, nb, 100.0 * nb / max(n, 1),
        {'stopkandidaat': 'de cardiovasculaire reserve opmaakt',
         'kern': 'boven de kerngrens komt',
         'beide': 'een van beide'}[maat]))
    pr('  piekkern mediaan %.2f C, P90 %.2f C' % (np.nanmedian(T), np.nanpercentile(T, 90)))
    if nb == 0 or nb == n:
        pr('')
        pr('  Geen scheiding te maken: de hele groep valt aan een kant.')
        return '\n'.join(regels), None
    pr('')
    pr('  WAARNEEMBAAR AAN DE KANT VAN DE WEG')
    pr('  %-20s %12s %12s %10s' % ('kenmerk', 'belast', 'rest', 'scheiding'))
    uit = {}
    for naam in ('leeftijd', 'BMI', 'tempo_min_per_km'):
        v = np.array([k[naam] for k in ken], float)
        d = _scheiding(v[lab], v[~lab])
        uit[naam] = d
        pr('  %-20s %12.1f %12.1f %9.2f sd' %
           (naam, np.nanmedian(v[lab]), np.nanmedian(v[~lab]), d))
    for naam in ('geslacht', 'nsaid'):
        v = np.array([(k[naam] == 'male') if naam == 'geslacht' else k[naam] for k in ken], bool)
        pr('  %-20s %11.0f %% %11.0f %%' %
           (naam + (' (man)' if naam == 'geslacht' else ' (ja)'),
            100.0 * v[lab].mean(), 100.0 * v[~lab].mean()))
    pr('')
    pr('  ACHTERGROND -- stuurt de fysiologie, maar niet te zien bij een post')
    pr('  %-20s %12s %12s %10s' % ('kenmerk', 'belast', 'rest', 'scheiding'))
    for naam in ('vo2max', 'vetpercentage', 'pct_vo2max', 'gewicht'):
        v = np.array([k[naam] for k in ken], float)
        pr('  %-20s %12.1f %12.1f %9.2f sd' %
           (naam, np.nanmedian(v[lab]), np.nanmedian(v[~lab]), _scheiding(v[lab], v[~lab])))
    r = zoek_regel(ken, lab)
    if r:
        tekst = ' EN '.join('%s %s %.1f' % (a, 'ten minste' if b == 'boven' else 'ten hoogste', c)
                            for a, b, c in r['regel'])
        pr('')
        pr('  EEN REGEL DIE IEMAND KAN TOEPASSEN')
        pr('    %s' % tekst)
        pr('    Gezocht op de ene helft van het veld, hieronder beoordeeld op de ANDERE helft')
        pr('    (%d lopers), zodat het getal niet de zoekactie zelf weerspiegelt:' % r['n_toets'])
        pr('      markeert %d van die %d; daarvan is %.0f %% belast,'
           % (r['gemarkeerd'], r['n_toets'], 100.0 * r['raak']))
        pr('      en dat is %.0f %% van alle belaste lopers in die helft.' % (100.0 * r['gevangen']))
        pr('      zonder regel zou een willekeurige loper %.0f %% kans hebben.' % (100.0 * r['basis']))
        pr('    De regel VERANDERT met de omstandigheden: draai hem voor de dag zelf,')
        pr('    neem hem niet mee van het ene evenement naar het andere.')
    pr('')
    pr('  Dit is een PROFIEL, geen persoon: de populatie is getrokken uit verdelingen.')
    pr('  Rangschik ermee, tel er niet mee (zie de kop van risicoprofiel.py).')
    return '\n'.join(regels), dict(n=n, belast=nb, scheiding=uit, regel=r, T=T)
