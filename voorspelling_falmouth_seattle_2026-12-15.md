# Prediction before the run: Falmouth (HESTIA) and Seattle 2021 (PYROX)

Written 2026-12-15, before either case was simulated. The point of writing it
down is that a prediction made afterwards is worth nothing. Whatever the runs
give, this file is not edited; the outcome goes in a second file beside it.

## Why these two events

Both are independent of everything the suite is calibrated on (Boston Marathon
for heat stroke, Dam tot Damloop 2024 for hospital admissions and first aid,
Paris 2003 for PYROX's structure). They are therefore out-of-sample tests,
which the suite has never had.

## The two mechanisms the predictions rest on

HESTIA's collapse score (`hestia_model.py`):

    z = 1.0*max(0, T_rect-39.5) + 4.0*max(0, T_rect-40.5)
      + 0.8*max(0, 2 - CO_reserve) + 0.5*max(0, fluid_loss_pct - 3)

PYROX's daily load (`thermopoulos_loader.py`):

    load = max(0, (apparent_T_max - 22.0) * 0.10)

absolute, not relative to the local climate.

## HESTIA on the Falmouth Road Race

11.3 km, Massachusetts, August. Observed: 2.07 heat strokes per 1000
(2012-2019, doi:10.4085/1062-6050-0065.23) and 2.13 +/- 1.62 per 1000 over 18
years (doi:10.4085/1062-6050-49.3.26).

**P1 - Level: the model comes out too low. Predicted 0.5 to 1.5 per 1000.**
Confidence: moderate to high. Mechanism: Falmouth takes about an hour, in
which a runner loses 1.5-2% of body mass, below the 3% threshold, so the
fluid-loss channel contributes exactly zero. The intercept, however, was
calibrated on the Boston Marathon, where runners are out for three to four
hours and well past 3%, so that channel's contribution is baked into the
intercept and does not come back out for a short race. Partly offsetting:
Falmouth is run at a higher intensity, so cardiac reserve drops further and
the 0.8 term contributes more. I do not expect that to cancel the fluid term.

**P2 - Slope against WBGT: the model is steeper than observed.** Observed is a
factor of about 2.6 between cool and warm years (9.3 versus 24.2 cases,
doi:10.4085/1062-6050-49.3.26). Predicted: more than a factor 4 across the
same range. Confidence: moderate. Mechanism: the weight of 4.0 above 40.5 C
inside a logistic is strongly convex in exactly the range Falmouth sits in.
If this holds it matters more than P1: the report tells readers that comparing
scenarios is the reliable use, and a slope that is too steep makes precisely
that use biased.

**P3 - The raw/calibrated gap does not close.** The modelled share above
40.5 C will land in the same range as the Dam tot Damloop run (roughly
10-15%), against an observed clinical rate of 0.2%. Falmouth will therefore
not resolve the 10-20x gap between the raw criteria and the calibrated rate.

**Caveat that cuts the other way.** Falmouth takes rectal temperature as a
matter of routine in its medical tent; many races do not. Part of the factor
4.7 between Falmouth (2.1 per 1000) and Boston (0.45 per 1000) may be case
ascertainment rather than physiology, in which case "the model is too low" is
partly "the Boston reference is too low".

## PYROX on the Pacific Northwest heat dome, Seattle, June 2021

Three consecutive days at 39, 40 and 42 C, with the impact most pronounced on
day 3: 21.7 extra ED visits and 9.9 extra unplanned admissions per day, 67
heat-stroke cases against none in the reference period
(doi:10.1002/emp2.13098).

**P4 - Shape: PYROX puts the peak on day 3, with strain rising across all
three days.** Confidence: high. Mechanism: daily loads of 1.7, 1.8 and 2.0 by
the formula above, with warm nights blunting the recovery term. This is a
prediction about dynamics rather than level, which makes it the stronger test
of the two events.

**P5 - Thresholds: PYROX may stay below its danger band.** Seattle lasted
three days; Paris 2003, on which PYROX's cumulative strain was shaped, ran
about ten. If PYROX calls no more than "warning" for an event that produced a
242% rise in heat-illness ED visits and 67 heat strokes against zero, the
bands are too lenient for short, violent events.

**P6 - Acclimatisation is a usage trap, not a model error.** The load is
absolute, so 42 C in Seattle counts the same as 42 C in Paris, although
Seattle's normal June maximum is about 21 C. PYROX can still capture the shock,
but only if `pre_heatwave_heat_load` is set from the real preceding days
(1-25 June 2021 ran 13-32 C). Left at a default, the model starts too
acclimatised and under-calls.

## What would make me wrong

- Falmouth at 2.0 +/- 0.3 per 1000: the fluid-loss argument is wrong and the
  model transfers better than I think.
- A modelled WBGT slope near 2.6: the logistic is less convex in practice than
  expected, which would be good news for scenario comparison.
- PYROX peaking on day 1 or 2: the nocturnal recovery term is mis-scaled.
