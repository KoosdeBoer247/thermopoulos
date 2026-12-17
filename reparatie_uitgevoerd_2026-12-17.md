# The clothing repair, carried out

17 December 2026, evening. This records what was changed, what it did, and what
it did not do. Plan: `voorstel_reparatie_2026-12-17.md`.

## What changed in the code

**Step 1. Clothing shortwave absorptivity.** `hestia_model.py` gained
`GLOBE_ABSORPTIVITEIT = 0.95`, `KLEDING_ABSORPTIE = 0.70`, an option list from
0.35 white to 0.90 black, and `mrt_lichaam(mrt, t_air, ghi, absorptie)`. That
function is applied at the four places where `jos3_model.tr` was set: the adult
runner path, the child path, the post-finish window (whose `weather_steps`
tuples gained `ghi`, with 4-tuples still accepted) and
`run_single_simulation_for_temp`. `MRT` itself is untouched, so WBGT is
unchanged. Night-time radiative cooling and sunless hours pass through
unmodified; only the positive shortwave excess is scaled.

**Step 5. As-worn clothing and a warning.** `KLEDING_PER_TEMPERATUUR` and
`kleding_bij_temperatuur()` give what a runner typically wears, from 0.80 clo
below 0 degC to 0.20 above 18 degC. The population interface now warns when the
chosen clothing sits more than 0.15 clo from that, naming the factor involved.
This is an as-worn table, deliberately not the clothing that minimises core
temperature: a simulation of a real event needs what people wore.

**Steps 2 and 3. Recalibration.** New intercepts at N = 5000, seed 42, with
absorptivity 0.70:

| Endpoint | Was | Now | Shift |
| --- | --- | --- | --- |
| ehs | -9.397447 | **-9.099201** | +0.298 |
| hospitalisation | -8.172071 | **-7.918707** | +0.253 |
| first_aid | -7.065558 | **-6.812565** | +0.253 |

The first-aid sensitivity table was regenerated with them. All three move up by
about 0.25 to 0.30 log-odds, a factor of 1.3 to 1.35, which is the compensation
expected for the reduced radiant load and matches the factor of 1.4 measured
beforehand at Falmouth 2015.

## Step 2: the ridge, measured

Eight Falmouth editions at five clothing values, n = 500, seed 42, with
absorptivity 0.70, scanning W_T2 analytically from the per-runner data
(`kleding_rug_2026-12-17.pkl`). The intercept was refitted to the observed level
at every point, so the slope comparison is clean.

The observed slope over these editions is **1.217 per degC** of WBGT.

| clo | W_T2 | Slope | r2 | Distance from observed |
| --- | --- | --- | --- | --- |
| 0.15 | 0.80 | 1.216 | 0.856 | 0.000 |
| 0.20 | 0.00 | 1.230 | 0.874 | 0.013 |
| 0.20 | 0.05 | 1.235 | 0.874 | 0.019 |
| **0.20** | **0.10** | **1.241** | **0.875** | **0.025** |
| 0.15 | 0.40 | 1.190 | 0.856 | 0.027 |
| 0.10 | any | 1.10-1.11 | 0.80 | 0.12 |
| 0.30 | 0.00 | 1.261 | 0.869 | 0.044 |

The ridge is real and was found exactly where it was predicted: clo 0.15 with
W_T2 0.80 and clo 0.20 with W_T2 0.00 fit the observed slope equally well, with
a continuum between them. One observable cannot separate them.

**The point chosen is clo 0.20 with W_T2 = 0.10, and it was chosen, not
determined.** Two reasons, both stated so a later reader can disagree:

- The r2 against the observed series is 0.874 to 0.876 along the clo 0.20 line
  and 0.855 to 0.856 along clo 0.15. The slope is matched by both; the *shape*
  is matched better by clo 0.20. That is a second piece of information from the
  same data, not an independent one, but it is not nothing.
- W_T2 = 0.80 means a heavy extra penalty above 40.5 degC, which the evidence
  that put W_T2 at 0.1 in the first place argues against: 15 % of recreational
  runners finished a 15 km race at or above 40 degC with no illness and no
  difference in race time ([Veltmeijer et al. 2015](https://doi.org/10.1016/j.jsams.2014.04.007),
  not read in full).

W_T2 was **not** changed from 0.10. The best slope match on the clo 0.20 line is
W_T2 = 0.00 at a distance of 0.013 against 0.025 for 0.10. Moving it one day
after changing it from 4.0 to 0.1, on a slope difference of 0.011 that eight
editions cannot resolve, would be chasing noise. It stays where it is and the
whole ridge is recorded here.

## Step 4: verification

Falmouth, eight editions, clo 0.20, absorptivity 0.70, intercept -9.099201,
W_T2 0.10:

| | Before the repair | After | Observed |
| --- | --- | --- | --- |
| Level, per 1000 | 0.693 | 0.758 | 2.071 |
| Slope, per degC | 1.271 | **1.242** | 1.217 |
| r2 against observed, log scale | 0.919 | 0.915 | - |

This is what was predicted this afternoon and it held: the slope moves slightly
closer, the fit quality is unchanged within noise, and **the level stays a factor
of 2.7 low**. That last is issue 18, the reference scenario being warmer than the
editions its target was counted on, and this repair does not touch it.

The golden reference was regenerated: 623 of 14749 fields changed, across
`engine_df`, `engine_trace0`, `engine_stats`, `loper_per_run` and the runner
bands. Unlike the W_T2 change of 16 December, which moved 48 fields and only the
collapse probability, this one moves the physiology itself, which is what a
change to the radiant load should do.

`run_all_tests.py`: ALL TESTS PASSED. `test_plausibility_2026_10_14.py` was
updated for the new intercepts and gained three checks on the repair itself.

## What this repair is, and is not

It is not an improvement in accuracy and was not sold as one. The level is still
fitted, the slope is still what clothing and W_T2 were fitted to, and r2 is
unchanged. What changed is that an instrument constant is no longer being used as
a body property: `tr` now receives a radiant temperature for clothing of
absorptivity 0.70 instead of for a 0.15 m black globe. That is a correction of
kind, and it stands whether or not any output moved.

What it does not settle:

- Clothing, absorptivity and W_T2 still sit on one curve. The ridge above is now
  documented rather than hidden, but it is still a ridge.
- The cold side of the clothing table has no empirical support. Only the 0.20 clo
  entry above 18 degC does, through the slope.
- Issue 18 is untouched: the absolute level remains a factor of 2.7 below both
  tested events.
- The field count of what runners actually wear would constrain clothing
  independently of the slope and is still the cheapest way to turn the ridge into
  a point.
