# The wind axis: the reviewer's residual inversion is a workload artefact, and the
# operating point was wrong in a way that matters

**Date:** 2026-12-23 · **Prompted by:** an external review of the cold arm, which
predicted that the gate floor leaves a residual inversion on the wind axis.

## 1. The prediction, and why it looked credible

The reviewer partitioned skin blood flow and concluded the floor bounds only about
37 % of what collapses it, the reflex `clds` terms inside the fraction carrying the
other 63 %. From that he predicted a residue, and measured one open loop: core
RISING with wind, 37.960 to 38.031 °C between 3.4 and 6.8 m/s. He named a
closed-loop wind sweep as the cheapest test of whether his partition or the
original attribution was right.

## 2. It does not survive at population level

N = 300, seed 42, Veltmeijer's conditions, clo 0.3316 (what the table actually
returns at 10.5 °C), floor on at 1.0 K — the shipped configuration.

| wind_10m | at 1.5 m | finish median | finish mean | sd | ≥ 40 °C |
|---|---|---|---|---|---|
| 2.7 | 2.03 | 38.881 | 39.048 | 0.636 | 10.7 % (32) |
| 4.0 | 3.01 | 38.842 | 38.995 | 0.628 | 9.3 % (28) |
| 5.3 | 3.99 | 38.785 | 38.929 | 0.599 | 7.3 % (22) |
| 6.7 | 5.04 | 38.732 | 38.874 | 0.551 | 5.7 % (17) |
| 9.0 | 6.77 | 38.669 | 38.818 | 0.486 | 4.3 % (13) |

**dT/dv = −0.046 °C per m/s on the median, −0.049 on the mean.** Negative, monotone,
across the whole range. More wind cools the runner, as it must. There is no residual
inversion at population level.

The reason the prediction failed is the same error that corrupted the original
decomposition: the reviewer's probe set JOS-3's `par` to 10.6, where MET 10.6 for
that body is par 14.31. At the correct workload the open-loop wind response is
already negative at this clo — −0.129 °C over 3.4 to 6.8 m/s with the floor off,
−0.174 with it on. The closed loop then adds the pacing feedback on top.

So the floor is not incomplete in the way the review suggested, and the 37/63
partition should not be relied on: it was measured on the same mis-driven body.

## 3. But the sweep found something else, and it is worth more

The suite's Veltmeijer scripts fix `wind_10m` at 9.0, which `process_weather_data`
turns into **6.77 m/s** at 1.5 m. Veltmeijer reports **3.4 to 5.4 m/s**. Every
cool-arm result so far was computed in the windiest row of the table above.

Taking the row nearest the reported wind, and the clo the table actually returns:

| | before (clo 0.30, 6.77 m/s) | corrected (clo 0.3316, 3.01 m/s) | observed |
|---|---|---|---|
| finish mean | 38.762 | **38.995** | 39.2 |
| level gap | 0.438 | **0.205** | — |
| ≥ 40 °C | 3.0 % (±1.0 pp) | **9.3 % (±1.8 pp)** | 15 % (±2.4 pp) |

**The level gap more than halves and the tail triples**, with no physics changed —
two mislabelled inputs, both found by checking a reviewer's corrections rather than
accepting them. The tail is now about 1.9 σ from the observation rather than a
factor of five from it.

The sd also moves, 0.486 to 0.628 at the correct clo and wind, which now *overshoots*
the 0.42 to 0.46 stable band derived from the two-race correlation. So the spread
deficit that the set-point work was meant to fill no longer exists at this operating
point — it has become a small excess. The 0.138 of set-point spread should not be
added on top.

## 4. What this leaves

- The clothing U-curve is a **wind-by-clothing interaction**, not a property of the
  clothing axis (`onderzoek_warmtebalans_kleding_2026-12-22.md`, correction of
  2026-12-23). At 1.5 m/s and the correct workload there is no inversion at all.
- The gate floor's measured effects on the population and on both calibration arms
  stand: those ran closed loop through the suite, at the correct `par`.
- The remaining level gap is about **0.21 °C**, not 0.58. What is in the budget for
  it — pace 0.03, non-shivering 0.033, warm-up 0.004 — is 0.067 °C, which is now a
  third of it rather than a ninth.
- Whether `KLEDING_PER_TEMPERATUUR` holds static or resultant insulation is still
  open and is still the highest-leverage unknown, because it decides whether 0.3316
  is the right operating point at all.
- Veltmeijer's reported wind height is not stated here and should be checked before
  3.01 m/s is treated as settled; if the 3.4 to 5.4 m/s is measured at 10 m, the
  right row is nearer 2.03 m/s at 1.5 m, and the tail goes to 10.7 %.

Data: `windsweep_2026-12-23.pkl`. Script: `windsweep_2026-12-23.py`.
