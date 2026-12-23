# A floor under the skin gate: the artefact goes, and takes the suite's one cool-weather agreement with it

**Date:** 2026-12-22 · **Prompted by:** the author asking for the best possible
estimate of the floor, and for what it does to the clothing U-curve.

## 1. The estimate, and the single number in it

`bf_skin = bfb * (1 + a*sig_dilat)/(1 + b*sig_stric) * 2**(err_sk/6)`. The core
drive is inside the fraction; the last factor is a local skin-temperature gate
that multiplies the result and has no lower bound.

The gate is not wrong in itself -- local cooling really does reduce vessel
responsiveness. What is wrong is that a large CENTRAL drive cannot override it,
while the reflex vasodilator system carries 80 to 90 % of cutaneous control under
heat stress. So the floor rises with the core error and reaches 1 -- no local
suppression at all -- when the core is `BF_GATE_FLOOR_ERR_CR` above set point,
interpolating linearly below that so nothing changes for a thermoneutral or cold
person.

**The estimate is 1.0 K**, on the reasoning that a person a full degree above set
point is unambiguously heat-stressed and a local cold signal should no longer be
able to divide the result down. That is an estimate with a rationale, not a
fitted or measured value, and the author should feel free to reject it; what
follows from it is measured below.

Cold still constricts through `sig_stric` inside the fraction, which is the
reflex pathway and belongs there. Only the local multiplicative term is bounded.
That is the difference from `COLD_SKIN_LIMIT_K`, which clamps `err_sk` at the
function boundary and so damps the reflex signals as well.

On one reference body at 10.5 degC, clo 0.15, 9 m/s: skin blood flow 18.1 to
33.0 L/h (0.30 to 0.55 L/min), mean skin 24.51 to 27.01 degC, core 39.61 to
38.65 degC. Note that 0.55 L/min is still far below the 6 to 8 L/min of
hyperthermia: the repair is deliberately minimal.

## 2. What it does to the U-curve

Same conditions, N = 300, seed 42, cold-skin limit off.

| clo | median, shipped | median, floor | change | SD, floor | >= 40 degC, shipped | >= 40 degC, floor |
|---|---|---|---|---|---|---|
| 0.15 | 39.771 | 38.804 | **-0.967** | 0.157 | **41.7 %** | **0.0 %** |
| 0.20 | 39.530 | 38.716 | -0.814 | 0.196 | 7.3 % | **0.0 %** |
| 0.25 | 39.303 | 38.650 | -0.653 | 0.275 | 1.0 % | 0.3 % |
| 0.30 (near the table's 0.3316) | 39.133 | **38.624** | -0.509 | 0.399 | 3.3 % | 3.0 % |
| 0.40 | 38.977 | 38.829 | -0.148 | 0.703 | 13.0 % | 12.3 % |
| 0.50 | 39.425 | 39.408 | -0.017 | 0.992 | 35.3 % | 34.0 % |
| observed | 39.2 | | | 0.70 total, 0.42 to 0.46 stable | 15 % | |

**The left arm is gone.** In the tail it is flattened to zero: 41.7 % to 0.0 % at
0.15 clo, 7.3 % to 0.0 % at 0.20. In the median the inversion shrinks from
0.64 degC of rise between 0.30 and 0.15 to 0.18 degC.

**The right arm is untouched**, which is what a surgical repair should look like:
35.3 to 34.0 % at 0.50, 13.0 to 12.3 % at 0.40, and the median moves 0.017 degC
at 0.50. The floor only acts where the gate was suppressing, and with heavy
clothing in cool air the skin is warm enough that it never engaged.

So the estimate does what the decomposition said it would, and nothing else.

## 3. And it takes the suite's one cool-weather agreement with it

At 0.30, near the table's 0.3316, the median falls from 39.133 to 38.624, against an observed
39.2. **The agreement I have been treating all day as the suite's one solid
cool-weather anchor was produced by the artefact.** Remove the artefact and the
suite is 0.58 degC too cold at the condition where it had appeared to be right.

The tail at 0.30 does not move: 3.3 % to 3.0 %, against 15 % observed. The factor
of five was never the artefact's doing and is still unexplained.

The spread does improve, 0.328 to 0.399 at 0.30 clo, against a stable target of
0.42 to 0.46.

**This makes the cool-end problem bigger than it looked, not smaller.** A correct
repair that worsens the headline comparison is the useful kind, because the
previous agreement was two errors cancelling. What has to be filled is now about
0.6 degC of core and a factor five in the tail, and the mechanisms measured today
do not come close: the pace path is 0.03 degC, non-shivering thermogenesis 0.033,
an individual set point 0.138, the warm-up zero. Together about 0.20 degC of the
0.58.

## 4. Status

`BF_GATE_FLOOR_ERR_CR` defaults to 0.0, which is JOS-3 unchanged.
`HESTIA_BF_GATE_FLOOR_ERR_CR` sets it. Nothing shipped moves, and nothing is
renumbered. Switching it on is the author's decision, and it should not be taken
on this evidence alone: it is right in mechanism, it rests on an estimated
threshold, and it makes the suite's agreement with the one cool-weather field
study worse rather than better.

![Clothing sweep with and without the gate floor](kledingsweep_vloer.png)

Median finish core (a) and the share reaching 40 degC (b) against clothing, at
15 km in 10.5 degC air. Dashed grey is the suite as shipped, solid red with the
floor at 1.0 K. Dotted grey is the as-worn table's value here; green is the
observation. N = 300 per point, seed 42; near the minima that is nought to ten
cases, so the small tail values carry about a percentage point of Poisson
uncertainty.

## Sources

The 80 to 90 % figure for the reflex vasodilator system's share of cutaneous
control, and the 6 to 8 L/min hyperthermia range, are from Charkoudian, Mayo
Clinic Proceedings 2003 (doi 10.4065/78.5.603, verified, not retracted, abstract
and review text only).


> **Correction, 2026-12-23 (external review).** This document says the as-worn
> table assigns clo 0.30 at 10.5 degC. It does not: with `KLEDING_GLAD` on, the
> default since 2026-12-22, `kleding_bij_temperatuur(10.5)` returns **0.3316**,
> because 10.5 degC sits inside the smoothed band around the 10 degC boundary.
> 0.30 is what the raw lookup `_kleding_tabel()` returns. On a curve whose tail
> moves by a factor of thirteen per 0.2 clo, a 0.032 clo mislabelling of the
> operating point is not cosmetic. The sweep rows themselves are correct -- they
> were run at the clo values named -- but the row marked `(table)` is not the
> point the suite actually runs at.

> **Correction, 2026-12-23 (external review), to the size of the gap and to the
> budget in section 3.** Two errors, one arithmetic and one of kind.
>
> The gap of 0.58 degC compared the suite's MEDIAN with Veltmeijer's MEAN, on a
> distribution this repair has made strongly right-skewed (skew 1.78 at clo 0.30).
> Like for like the gap is **0.438 degC**: mean 38.762 against the observed mean
> 39.2. The two differ by exactly 0.138 degC.
>
> The budget then adds "an individual set point 0.138" to a level gap. That is the
> wrong kind of quantity: a set-point SPREAD does not move the median at all, it
> widens the distribution. The level budget is pace 0.03 + non-shivering 0.033 +
> warm-up 0.004 = **0.067 degC**, not 0.20. The 0.138 belongs in the spread budget,
> and there it closes it: 0.399 (+) 0.138 = **0.421**, inside the 0.42 to 0.46
> stable band derived from the two-race correlation.
>
> Which means the "factor five in the tail" is not a second, separate failure.
> Correcting the level and applying the spread the suite is already known to be
> missing gives about **10.3 %** against the observed 15 % -- roughly 1.6 sigma
> apart on 300 and 227 samples. One problem, in the level, not two.
