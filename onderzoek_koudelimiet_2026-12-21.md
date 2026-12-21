# Does the cold-skin limit explain the Boston over-prediction?

**Date:** 2026-12-21 · **Tests:** README issue 9, as the first of the three candidates
left standing by the arm rebuild of the same day (issue 24).

## The question

After both calibration arms were rebuilt with recorded provenance and refitted with
case weighting, the per-event split came out at Falmouth -12 % and Boston +56 %: not a
symmetric offset but a marathon over-predicted by half. Three candidates remained, all
in the Boston arm itself. The cheapest to test was issue 9: in cool weather the model
skin ends up about 9 K below its set point, which in JOS-3 (Stolwijk) suppresses skin
blood flow and sweating, and the core then runs 0.6 to 1.3 degC too high. All five
Boston editions sit at WBGT <= 18.7, and `COLD_SKIN_LIMIT_K`, the mitigation, is off by
default pending a clinical reference measurement.

Switching it on is a test, not a change of default. The default stays off: that is the
author's standing decision and this run does not touch it.

## Method

`HESTIA_COLD_SKIN_LIMIT_K=2.0`, the documented diagnostic value, which is not fitted.
The Boston arm rebuilt in full under the limit, everything else identical: same cached
weather, same clothing from the as-worn table, profile 1, own pace, n = 500, seed 42.
Written to a separate file so the shipped arm was not overwritten.

**Control.** The limit must not bind in the warm range, or the Falmouth arm would have
to be rebuilt too and the comparison would not be clean. Falmouth 2015 (WBGT 28.83) and
2018 (WBGT 20.22) were rerun under the limit and came back identical to the shipped
arm to two decimals: median peak core 41.07 and 39.21, minimum cardiac-output reserve
0.16 and 1.11. So the Falmouth arm stands and only the Boston arm changes.

## Result

| Boston edition | WBGT | median peak core, limit off | limit on | change |
|---|---|---|---|---|
| 2015 | 6.45 | 39.19 | 38.62 | **-0.57** |
| 2016 | 18.70 | 39.11 | 39.11 | -0.00 |
| 2017 | 16.88 | 38.95 | 38.95 | -0.00 |
| 2018 | 5.88 | 39.44 | 38.67 | **-0.77** |
| 2019 | 17.55 | 39.22 | 39.22 | -0.00 |

Refitted on both events:

| | ehs intercept | Falmouth | Boston |
|---|---|---|---|
| limit off | -8.637430 | 1.821 vs 2.071 (-12 %) | 0.577 vs 0.370 (**+56 %**) |
| limit on | -8.635347 | 1.825 vs 2.071 (-12 %) | 0.573 vs 0.370 (**+55 %**) |

The intercept moves 0.002 log-odds, a factor 1.002 on every figure. The answer is no.

## Why it answers no, which is the part worth keeping

The limit does exactly what it is documented to do, and it does it only where the skin
is genuinely cold: 0.57 and 0.77 degC off the median core at WBGT 6.45 and 5.88, and
nothing at all from 16.88 upward. The threshold sits between 6 and 17 degC WBGT, well
below the three editions that carry the calibration.

And those two cold editions are exactly the ones that produce almost no cases either
way. Lowering a core that was never going to cross 40.5 degC changes no outcome, so the
pooled Boston rate barely moves. The mechanism is real and the editions it reaches are
the ones that do not matter for this fit.

That is worth stating in both directions. Issue 9 is **not** the explanation of the
Boston over-prediction, and this eliminates it cleanly. But issue 9 is not thereby
dismissed: a core that runs 0.6 to 1.3 degC too high in cool weather still matters for
cool-weather events, which is most of the Dutch calendar, and for the cooler decades of
every Klimatos projection. It just does not matter here.

## What is left

Two candidates, and the literature already points at one of them. Breslow 2021 reports
that EHS at Boston is concentrated among runners younger than 30 and in the first two
start waves -- that is, the young and the fast. Boston is a qualifying race and its
field is fitter than the open field the suite generates with profile 1, which
`kalibratie_armen.py` records as a deliberate limitation rather than patching one
event's population by hand. The test is to rebuild the Boston arm from a population
matched to a qualifying field and refit. It needs no new data either.

The third candidate, the marathon pace, was already addressed in part by
`riegel_exponent()` on 2026-12-18, which lowered the marathon rate 18.7 %. What remains
of it would show up as a residual after the field-composition test.

## Files

`arm_boston_2026-12-19_koudelimiet.pkl` holds the limited arm. The shipped arms are
untouched and `COLD_SKIN_LIMIT_K` remains `None`.
