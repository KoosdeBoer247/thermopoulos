# One step in a lookup table carries most of the Boston over-prediction

**Date:** 2026-12-22 · **Prompted by:** noticing, while measuring the field's
spread, that Boston 2019 sits far outside its neighbours in the shipped arm.

## 1. What was found

`KLEDING_PER_TEMPERATUUR` steps from 0.30 to 0.20 clo at exactly 18.0 degC air.
Boston 2019 averages 17.58 degC over its race window and lands 0.42 degC below that
edge, so it is dressed in 0.30 while 2016 (18.8 degC) and 2017 (18.9 degC) get 0.20.

In the shipped arm the five Boston editions carry these EHS rates under the
suite's own criterion (T >= 40.5 degC and CO reserve <= 0.05 at the same step):

| year | air | clo | >= 40 degC | EHS criterion |
|---|---|---|---|---|
| 2015 | 6.6 | 0.40 | 3.6 % | 0.40 % |
| 2016 | 18.8 | 0.20 | 3.8 % | 0.20 % |
| 2017 | 18.9 | 0.20 | 1.2 % | **0.00 %** |
| 2018 | 5.7 | 0.40 | 3.2 % | 0.20 % |
| 2019 | 17.6 | 0.30 | 25.2 % | **6.00 %** |

2019 alone is thirty times the others and supplies **88 % of the whole Boston
arm's EHS signal** (its 6.00/5 = 1.20 of the arm mean of 1.36 %). Boston is the
arm the suite over-predicts by 56 %.

## 2. The smoothed table, and what it does

`kleding_zacht()` smooths only the four boundaries, over a half-width of 2.0 K
with a C1 smoothstep, and returns the table value unchanged away from a boundary.
At that width it changes 5 of the 13 calibration editions, all Boston, and leaves
all eight Falmouth editions at exactly 0.20; 2.2 K is the widest that does so,
since Falmouth 2018 sits at 20.2 degC. It cuts the 2019-against-2017 jump from
0.100 to 0.047 clo.

Boston 2019 re-run at the smoothed value, same weather cache, same seed, N = 500:

| | clo | >= 40 degC | EHS criterion | EHE criterion |
|---|---|---|---|---|
| table | 0.300 | 25.2 % | 6.00 % | 7.00 % |
| smoothed | 0.2654 | 15.8 % | **3.80 %** | 5.00 % |

A 0.035 clo change cuts that edition's EHS rate by 37 %. Holding the other four
editions at their current rates -- a lower bound, since all four move slightly
UPWARD under smoothing (2015 to 0.406, 2018 to 0.450, 2016 to 0.222, 2017 to
0.219) -- the Boston arm mean falls from 1.36 % to 0.92 %, a cut of 32 %. Applied
to a 56 % over-prediction that would leave about 6 %. The real figure needs all
five editions rebuilt and the intercepts refitted, and the other four rising will
offset part of it.

## 3. But the step is not the whole story, and the rest is yesterday's problem

Even at the smoothed value 2019 remains an outlier: 3.80 % against 0.00 to 0.40 %
for the other four. And the ordering is backwards. 2017 at 18.9 degC gives 0.00 %
while 2019 at 17.6 degC gives 3.80 % -- warmer air, fewer cases. The clothing the
table assigns as it gets colder is strong enough to reverse the temperature
ordering between two editions of the same race 1.3 degC apart.

That is the same cold-end inversion measured on 2026-12-21, where the core peaked
at 10 degC air rather than at the warm end, and where the clothing table's steps
were already identified as locating the spurious maximum. The two findings are one
mechanism seen from two sides: the suite's response to clothing dominates its
response to air temperature in the cool range, so a table that adds clothing as it
cools produces more heat strain in colder weather.

## 4. What this still is not

Every runner in a field still gets one clo. A real field at 15 degC holds both
T-shirts and long sleeves, and that spread is exactly the between-runner variance
that `onderzoek_spreiding_2026-12-22.md` found missing. A DISTRIBUTION of clo is
the fix this points at; a smoother mean is a partial one. Both rest on a quantity
nobody has counted -- what runners actually wear -- which remains the cheapest
unfixed item in this suite, and which would now pay twice over.

`KLEDING_GLAD` therefore defaults to False, pending the rebuild and refit, so the
shipped intercepts stay consistent with the shipped code.

## 5. A correction to this document's own first run

The earlier clothing sweep (`kledingstap_2026-12-22.py`) reported an EHS criterion
of 0.00 % at clo 0.20 and 0.25. **Those two figures were void, not measurements.**
The script collapsed each trace's cardiac reserve with an inline minimum that
filtered only `None` and not NaN, so a single non-finite step produced NaN for the
whole runner, and `NaN <= 0.05` is False, which prints as 0.00 % rather than
failing. The arm builder's own `_cormin()` filters with `np.isfinite` and is
correct; the run above uses it. The `>= 40 degC` figures from that sweep stand,
since they use the core temperature only: 4.6 % at clo 0.20 and 13.2 % at 0.25.
