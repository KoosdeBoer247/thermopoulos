"""
test_plausibility_2026_10_14.py -- regression tests for the 2026-10-14 fixes
(review of the Amsterdam 2026-10-18 marathon run, n=5000, seed 42).

Run:  python test_plausibility_2026_10_14.py
Fast (no JOS-3 Monte Carlo); takes ~30 s for population sampling.

Covers:
  1. sustainable_vo2max_fraction(): Daniels & Gilbert (1979) values.
  2. generate_base_population(sample_pace=True): no participant above the
     duration-dependent ceiling; demographics kept at their targets.
  3. simulate_post_finish(): total metabolic after-glow equals
     PF_DELTA_T_NAGLOED (was 2x too large -- units error).
  4. Excel export / report: new columns and report sections present.
"""
import os
import tempfile
import atexit
import shutil
_TMP = tempfile.mkdtemp(prefix="hestia_plaus_")
atexit.register(shutil.rmtree, _TMP, True)
_REPORT_PATH = os.path.join(_TMP, "_test_report.md")
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import hestia_model as H

FAILS = []


def check(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
    if not cond:
        FAILS.append(name)


print("\n1. Daniels-Gilbert sustainable fraction")
f90, f180, f240, f300 = (H.sustainable_vo2max_fraction(t) for t in (90, 180, 240, 300))
check("~0.86 at 90 min", abs(f90 - 0.859) < 0.01, f"{f90:.3f}")
check("~0.82 at 3 h", abs(f180 - 0.819) < 0.01, f"{f180:.3f}")
check("~0.81 at 4 h", abs(f240 - 0.809) < 0.01, f"{f240:.3f}")
check("monotone decreasing", f90 > f180 > f240 > f300)
check("capped at 0.95 for short efforts", H.sustainable_vo2max_fraction(5) == 0.95)

print("\n2. Population sampling, marathon, sample_pace=True (n=3000, seed 42)")
pop = H.generate_base_population(3000, random_seed=42, sample_pace=True, event_dist_km=42.195)
pct = np.array([p.pct_vo2max for p in pop])
dur = np.array([p.duration_hours for p in pop])
ceil = np.array([H.sustainable_vo2max_fraction(d * 60) for d in dur])
male = np.mean([p.gender == "male" for p in pop])
age_med = np.median([p.age for p in pop])
check("nobody above own duration ceiling", np.all(pct <= ceil + 1e-9),
      f"max excess {np.max(pct - ceil):+.4f}")
check("median %VO2max in recreational range 0.68-0.78", 0.68 <= np.median(pct) <= 0.78,
      f"{np.median(pct):.3f}")
check("no pile-up at the ceiling (<5% within 0.005)", np.mean(ceil - pct < 0.005) < 0.05,
      f"{np.mean(ceil - pct < 0.005)*100:.1f}%")
check("male share kept near 58% target", abs(male - 0.58) < 0.03, f"{male*100:.1f}%")
check("median age kept near 40 target (>=38)", age_med >= 38, f"{age_med:.0f}")

print("\n   Pace follows absolute fitness (2026-10-16)")
ages = np.array([p.age for p in pop]); fin = np.array([p.duration_hours for p in pop])
check("older runners slower: corr(age, finish time) > 0.15", np.corrcoef(ages, fin)[0, 1] > 0.15,
      f"{np.corrcoef(ages, fin)[0, 1]:+.2f}")
check("60-65 y median finish later than 18-40 y", np.median(fin[ages >= 60]) > np.median(fin[ages < 40]) + 0.3,
      f"{np.median(fin[ages >= 60]):.2f} vs {np.median(fin[ages < 40]):.2f} h")

print("\n   Same with the ceiling switched off (previous behaviour)")
H.USE_DURATION_INTENSITY_CEILING = False
pop_old = H.generate_base_population(3000, random_seed=42, sample_pace=True, event_dist_km=42.195)
H.USE_DURATION_INTENSITY_CEILING = True
pct_old = np.array([p.pct_vo2max for p in pop_old])
check("old behaviour reproducible (>=25% at >=85% VO2max)", np.mean(pct_old >= 0.85) > 0.25,
      f"{np.mean(pct_old >= 0.85)*100:.1f}%")

print("\n   Fixed-marathon-pace path (Boston ehs calibration population)")
popb = H.generate_base_population(2000, training_factor=0.30, acclimatization_factor=0.35, random_seed=42)
pctb = np.array([p.pct_vo2max for p in popb])
check("calibration population below 4-h ceiling (max <= 0.82)", pctb.max() <= 0.82, f"max {pctb.max():.3f}")

print("\n   Integral pacing term on by default")
check("K_I_PACING_CV == 0.02", H.K_I_PACING_CV == 0.02)

print("\n   NSAID flag has no thermal effect (2026-10-16)")
check("K_P_NSAID_FACTOR == 1.0", H.K_P_NSAID_FACTOR == 1.0)
_ns = np.array([p.nsaid_gebruik for p in pop])
check("NSAID prevalence ~25% kept as export flag", abs(_ns.mean() - 0.25) < 0.03, f"{_ns.mean()*100:.1f}%")

print("\n   Worker reproducible regardless of global RNG state (2026-10-15)")
import run_hestia
from thermopoulos_loader import ThermopoulosData
_d = ThermopoulosData("Thermopoulos_SmokeTest.xlsx")
_it = run_hestia.build_interpolated_weather(_d, "2026-08-01 10:00", 1.5)
_p = pop_old[0]
_args = (_it, _d.latitude, _d.longitude, 9.8, 0.2, _p, 0.0, 0.0)
np.random.seed(1); _r1 = H.worker_monte_carlo_adult(_args)
np.random.seed(999); _r2 = H.worker_monte_carlo_adult(_args)
check("identical water loss for two different RNG states",
      _r1[-1]["water"] == _r2[-1]["water"], f"{_r1[-1]['water']:.1f} / {_r2[-1]['water']:.1f} g")

print("\n   Intercepts after recalibration (2026-12-17 evening, event-based for ehs/ehe)")
# [2026-12-23] Thermal confidence bands: reporting only, and built on constants that
# already existed. These checks exist so that a later change cannot quietly move an
# edge or make a band change behaviour.
check("band edges are exactly the two existing constants",
      H.THERMISCHE_BANDEN[0][0] == H.T_AUC_KLINISCH
      and H.THERMISCHE_BANDEN[1][0] == H.T_THERMAL_ONLY_CRITICAL)
check("40.5 counts as validated, 40.51 does not",
      H.thermische_band(40.5) == 'gevalideerd'
      and H.thermische_band(40.51) == 'verhoogde_onzekerheid')
check("42.0 is still the middle band, 42.01 is not",
      H.thermische_band(42.0) == 'verhoogde_onzekerheid'
      and H.thermische_band(42.01) == 'geen_fysiologie')
check("a non-finite peak gives no band rather than a default one",
      H.thermische_band(float('nan')) is None and H.thermische_band(None) is None)
check("bandverdeling counts non-finite values separately, not as a band",
      H.bandverdeling([38.0, 43.0, float('nan')])['niet_eindig'] == 1
      and H.bandverdeling([38.0, 43.0, float('nan')])['n'] == 2)
check("the bands change no model behaviour (buiten_geldig_bereik untouched)",
      H.buiten_geldig_bereik(0.0) == 'ok' and H.buiten_geldig_bereik(50.0) == 'onbruikbaar')

check("ehs intercept -7.296192 and gain 0.528760 (Falmouth as the base, fitted jointly, 2026-12-25)",
      abs(H.COLLAPSE_ENDPOINTS["ehs"]["intercept_kal"] - (-7.296192)) < 1e-6
      and abs(H.COLLAPSE_ENDPOINTS["ehs"]["gain_kal"] - 0.528760) < 1e-9)

# [2026-12-22] De verzachte kledingtabel staat standaard aan, en de Falmouth-arm is
# daarbij NIET herbouwd omdat al haar edities buiten de verzachte band liggen. Dat
# is alleen waar zolang KLEDING_OVERGANG_K smal genoeg blijft: bij 2,2 K raakt
# Falmouth 2018 (20,2 C) de band en wordt de arm stilzwijgend verouderd. Deze toets
# bewaakt dat, en faalt dus bewust als iemand de band verruimt zonder te herbouwen.
check("kledingtabel standaard verzacht", H.KLEDING_GLAD is True)
_FALMOUTH_LUCHT = (20.2, 22.2, 22.4, 22.6, 22.9, 23.4, 23.9, 24.7)
check("alle Falmouth-edities houden clo 0.20 bij de verscheepte overgangsbreedte",
      all(abs(H.kleding_bij_temperatuur(t)[0] - 0.20) < 1e-9 for t in _FALMOUTH_LUCHT))
check("de verzachting haalt de sprong bij 18 C weg (2019 tegen 2017)",
      abs(H.kleding_bij_temperatuur(17.58)[0] - H.kleding_bij_temperatuur(18.9)[0]) < 0.06)
check("HESTIA_KLEDING_TABEL kan de oude tabel terughalen",
      abs(H._kleding_tabel(17.58)[0] - 0.30) < 1e-9)
check("ehe is a calibrated endpoint of its own (2026-12-17)",
      "ehe" in H.COLLAPSE_ENDPOINTS
      and abs(H.COLLAPSE_ENDPOINTS["ehe"]["intercept_kal"] - (-7.212438)) < 1e-6
      and abs(H.COLLAPSE_ENDPOINTS["ehe"]["gain_kal"] - 0.613525) < 1e-9
      and abs(H.COLLAPSE_ENDPOINTS["ehe"]["p_obs"] - 2.76 / 1000) < 1e-9)
check("out-of-range guard on the critical thermal maximum (2026-12-20)",
      H.buiten_geldig_bereik(0.0) == "ok" and H.buiten_geldig_bereik(0.9) == "ok"
      and H.buiten_geldig_bereik(1.0) == "waarschuwing"
      and H.buiten_geldig_bereik(9.9) == "waarschuwing"
      and H.buiten_geldig_bereik(10.0) == "onbruikbaar"
      and H.buiten_geldig_bereik(None) == "ok"
      and H.T_THERMAL_ONLY_CRITICAL == 42.0,
      f"1 % -> {H.buiten_geldig_bereik(1.0)}, 10 % -> {H.buiten_geldig_bereik(10.0)}")
check("Riegel exponent is distance dependent (2026-12-18)",
      abs(H.riegel_exponent(10.0) - 1.06) < 1e-9
      and abs(H.riegel_exponent(21.0975) - 1.06) < 1e-9
      and abs(H.riegel_exponent(42.195) - 1.104) < 1e-9
      and 1.06 < H.riegel_exponent(30.0) < 1.104
      and abs(H.riegel_exponent(100.0) - 1.104) < 1e-9,
      f"10 km {H.riegel_exponent(10.0):.4f}, marathon {H.riegel_exponent(42.195):.4f}")
check("Z-weights are module constants (2026-12-16)", H.Z_WEIGHTS == (1.0, 0.1, 0.8, 0.5))
check("clothing absorptivity is a neutral 0.70, not the black globe's 0.95 (2026-12-17)",
      abs(H.KLEDING_ABSORPTIE - 0.70) < 1e-9 and abs(H.GLOBE_ABSORPTIVITEIT - 0.95) < 1e-9)
check("mrt_lichaam leaves night-time cooling and sunless hours alone (2026-12-17)",
      H.mrt_lichaam(10.0, 15.0, 0.0) == 10.0 and H.mrt_lichaam(70.0, 26.0, 0.0) == 70.0
      and abs(H.mrt_lichaam(70.0, 26.0, 800.0) - 58.42) < 0.01)
check("as-worn clothing table covers cold and warm (2026-12-17)",
      H.kleding_bij_temperatuur(2.0)[0] == 0.60 and H.kleding_bij_temperatuur(25.0)[0] == 0.20)
check("ehs target is the participant-weighted rate over both events (2026-12-17 evening)",
      abs(H.COLLAPSE_ENDPOINTS["ehs"]["p_obs"] - 1.689 / 1_000) < 1e-9)  # gevalsgewogen, 2026-12-20
check("ehs source is Breslow 2021 MSSE, not the non-existent AJSM reference",
      "1818-1825" in H.COLLAPSE_ENDPOINTS["ehs"]["source"] and "2696" not in H.COLLAPSE_ENDPOINTS["ehs"]["source"])
check("hospitalisation intercept -7.918707", abs(H.COLLAPSE_ENDPOINTS["hospitalisation"]["intercept_kal"] - (-7.918707)) < 1e-6)

print("\n3. Post-finish after-glow")
# WBGT 35 -> passive cooling term is exactly 0, so the rise is the after-glow alone.
pf = H.simulate_post_finish(t_rect_finish=39.0, co_reserve_finish=5.0,
                            auc_klinisch_race=0.0, wbgt_finish=35.0)
rise = pf["t_rect_piek_postfinish"] - 39.0
expected = H.PF_DELTA_T_NAGLOED * (1 - np.exp(-H.PF_DUUR_MIN / H.PF_TAU_NAGLOED))
check("total after-glow == PF_DELTA_T_NAGLOED (was ~0.9)", abs(rise - expected) < 0.01,
      f"rise {rise:.3f} vs {expected:.3f} degC")
pf_cool = H.simulate_post_finish(t_rect_finish=39.0, co_reserve_finish=5.0,
                                 auc_klinisch_race=0.0, wbgt_finish=10.0)
check("cool finish area: peak rise < 0.3 degC", pf_cool["t_rect_piek_postfinish"] - 39.0 < 0.3,
      f"{pf_cool['t_rect_piek_postfinish'] - 39.0:.3f}")

print("\n4. Report generator (synthetic inputs)")
import pandas as pd
import generate_event_report as R
rng = np.random.default_rng(1)
n = 200
df = pd.DataFrame({
    "participant_id": np.arange(1, n + 1), "gender": rng.choice(["male", "female"], n),
    "pct_vo2max": rng.uniform(.6, .8, n), "implied_met_initial": rng.uniform(8, 12, n),
    "finish_time_h": rng.uniform(3, 5.2, n), "max_t_rect": rng.normal(39.2, .4, n),
    "max_t_rect_incl_postfinish": rng.normal(39.3, .4, n), "max_rpe": rng.uniform(13, 19, n),
    "pacing_reductie_pct": rng.uniform(0, 5, n),
    "vulnerable_tail_top_2_5pct": (np.arange(n) < 5).astype(int),
})


class _D:
    def metadata(self):
        return {"city": "Test", "latitude": 52.0, "longitude": 4.9}


stats = {"percent_first_aid": np.r_[np.linspace(0, 60, 20), [np.nan] * 3],
         "percent_stopped": np.zeros(23), "vulnerable_tail_mean_t_rect": np.r_[np.ones(20) * 40, [np.nan] * 3],
         "vulnerable_tail_n": 5}
txt = R.generate_report("Test", _D(), stats, df, "2026-10-18 09:00", 4.4, "test", n,
                        _REPORT_PATH, sample_pace=True, event_dist_km=42.195)
check("distance shown", "| Afstand | 42,195 km |" in txt)   # [2026-11-26] decimal comma in the Dutch report
check("effective window shown (5.24 h x sweep 1.25 = 6.55 h)", "6,55 uur" in txt and "bezemwagen" in txt)
check("finish time row", "Gesimuleerde finishtijd" in txt)
check("section 3 uses peak values", "Hoogste kerntemperatuur tijdens de loop" in txt)   # [2026-12-14] gewone taal
tail_line = [l for l in txt.splitlines() if l.startswith("| Gemiddelde piek T_rect in deze groep")][0]
check("section 8 tail peak no longer n.b.", "n.b." not in tail_line, tail_line)
check("screening flag named correctly, no 'EHBO-contact' row",
      "Ruime screeningsvlag" in txt and "met EHBO-contact" not in txt)
check("finish time never shows ':60'", ":60" not in txt)
check("no 'Klinische drempel' label", "Klinische drempel" not in txt)
check("no stopped-share row (author 2026-12-15)", "Gestopt wegens" not in txt and "stopped (RPE" not in txt)
check("no NSAID share row for the tail group", "NSAID-gebruik in deze groep" not in txt)
check("no stale 'sectie 10' references to the criteria", "uit sectie 10" not in txt
      and "criterium in sectie 10" not in txt)

# [2026-12-14] new layout: calibrated endpoints as key figure, raw counts in appendix B1
stats2 = dict(stats)
stats2["endpoints_per_1000"] = {   # [2026-12-15] steek_* = bootstrap-steekproefmarge
    "ehs": {"per_1000": 2.0, "lo": 1.4, "hi": 2.9, "source": "Breslow 2021",
            "steek_lo": 1.1, "steek_hi": 3.2, "steek_sd": 0.6, "n_deelnemers": 1000},
    "ehe": {"per_1000": 3.4, "lo": 2.4, "hi": 4.8, "source": "Stearns 2024",
            "steek_lo": 2.1, "steek_hi": 4.9, "steek_sd": 0.9, "n_deelnemers": 1000},
    "hospitalisation": {"per_1000": 2.7, "lo": 1.9, "hi": 3.8, "source": "GHOR (Dam tot Damloop 2024)",
            "steek_lo": 1.6, "steek_hi": 4.1, "steek_sd": 0.8, "n_deelnemers": 1000},
    "first_aid": {"per_1000": 6.9, "lo": 5.0, "hi": 9.5, "source": "GHOR (Dam tot Damloop 2024)",
            "steek_lo": 4.6, "steek_hi": 9.8, "steek_sd": 1.6, "n_deelnemers": 1000}}
stats2["eac_per_1000"] = 1.4
txt2 = R.generate_report("Test", _D(), stats2, df, "2024-09-22 14:00", 2.5, "test", n,
                         _REPORT_PATH, sample_pace=True, event_dist_km=16.1)
check("key figure is the calibrated expectation", "## Kerncijfer: verwacht aantal per 1.000 deelnemers" in txt2
      and "| Hitteberoerte (EHS) | 2,0 (bandbreedte 1,4–2,9) |" in txt2)
check("key figure holds the calibrated outcomes (2026-12-18: first_aid out, it is an own estimate)",
      all(x in txt2 for x in ("| Hitte-uitputting (EHE) |", "| Ambulancevervoer |",
                              "| Flauwvallen na de finish (EAC) |"))
      and "| EHBO-contact |" not in txt2
      and "EHBO-contacten staan hier niet bij" in txt2)
check("same-year note names only endpoints calibrated on an event in this year (2026-12-18)",
      "Ambulancevervoer is afgesteld" in txt2 and "Hitte-uitputting (EHE) en Ambulancevervoer" not in txt2)
check("technical appendix with B1-B6", "## Technische bijlage" in txt2 and "### B1." in txt2 and "### B6." in txt2)
check("charts are section 6 of the main text", "## 6. Grafieken" in txt2)
check("no stale references to old section numbers 7-12",
      not any(f"sectie {k}" in txt2 for k in ("7", "8", "9", "10", "11", "12")))
check("appendix after the main text", txt2.index("## Technische bijlage") > txt2.index("## 6. Grafieken"))
check("sampling margin column in the key figure",
      "Steekproefmarge (90%)" in txt2 and "| 1,1–3,2 |" in txt2)
check("sampling margin explained apart from the range", "Hoeveel deelnemers?" in txt2
      and "staat los van de bandbreedte" in txt2)
check("warning below the minimum population (n=1000)",
      "**Let op:**" in txt2 and "is de steekproefmarge groot" in txt2)
check("no sampling margin column without the data", "Steekproefmarge (90%)" not in txt)
# [2026-12-15] sectie 5 moet zeggen waar de kans over gaat (auteursbesluit)
stats3 = dict(stats2); stats3["active_endpoint"] = "ehs"
txt3 = R.generate_report("Test", _D(), stats3, df, "2024-09-22 14:00", 2.5, "test", n,
                         _REPORT_PATH, sample_pace=True, event_dist_km=16.1)
check("section 5 names the outcome in its heading", "## 5. Berekende kans op hitteberoerte" in txt3)
check("section 5 names the outcome in its rows",
      "| Gemiddelde kans op een hitteberoerte |" in txt3
      and "Verwacht aantal gevallen van hitteberoerte per 1.000 deelnemers" in txt3)
check("section 5 explains what a probability means", "op 1.000 zulke deelnemers" in txt3)

print("\nBody size and VO2max (2026-12-15, TECHNICAL_REFERENCE 4.6.2a; DtD, n=3000, seed 11)")
_pop = H.generate_base_population(3000, 0.5, 0.6, random_seed=11, sample_pace=True, event_dist_km=16.1)
for _g, _lo, _hi, _med in (("male", -0.45, -0.18, (49.0, 54.0)), ("female", -0.60, -0.35, (42.5, 47.5))):
    _P = [q for q in _pop if q.gender == _g]
    _bmi = np.array([q.weight / q.height ** 2 for q in _P]); _v = np.array([q.vo2max for q in _P])
    _r = float(np.corrcoef(_bmi, _v)[0, 1])
    check(f"{_g}: r(BMI, VO2max per kg) negative ({_r:.2f})", _lo <= _r <= _hi, f"{_r:.2f}")
    check(f"{_g}: median VO2max unchanged ({np.median(_v):.1f})", _med[0] <= float(np.median(_v)) <= _med[1])
check("body-size factor is 1 for the reference body",
      abs(H.body_size_vo2_factor(23.0 * 1.78 ** 2, 1.78, 40, "male") - 1.0) < 1e-12)
check("heavier at the same height: lower VO2max per kg",
      H.body_size_vo2_factor(90.0, 1.78, 40, "male") < H.body_size_vo2_factor(70.0, 1.78, 40, "male"))

print()
if FAILS:
    print(f"FAILED: {len(FAILS)} check(s): {FAILS}")
    raise SystemExit(1)
print("ALL CHECKS PASSED")
