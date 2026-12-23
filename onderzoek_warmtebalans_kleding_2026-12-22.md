# Decomposing the clothing paradox: which term produces it, and whether that term is credible

**Date:** 2026-12-22 · **Prompted by:** the author, not convinced that the
suite misrepresents reality, asking for the decomposition before any
compensation or range limit is built.

## 1. The question

The clothing sweep showed that at 10.5 degC air, going from 0.30 to 0.15 clo
RAISES the core. The author was right that I had asserted this was an artefact
without taking the heat balance apart. This does that, open-loop: JOS-3 driven
directly at a fixed 10.6 MET, so the suite's pacing feedback is out of the way
and only the thermal terms remain.

## 2. The balance

One reference body (1.75 m, 73 kg, 45 y, 20 % fat, male), 10.5 degC, 87 % RH,
1.5 m/s, 90 minutes, averaged over the last 30:

| | clo 0.15 | clo 0.30 | difference |
|---|---|---|---|
| heat production | 867.0 W | 862.5 W | -4.5 |
| **dry loss from skin** | **404.8 W** | **394.9 W** | **-9.9** |
| **evaporative loss from skin** | **361.0 W** | **389.1 W** | **+28.1** |
| respiratory loss | 100.0 W | 99.5 W | -0.5 |
| sweat drive | 342.5 W | 372.7 W | +30.3 |
| evaporative capacity (e_max) | 651.1 W | 645.8 W | -5.3 |
| **skin blood flow** | **45.1 L/h** | **143.7 L/h** | **+98.7** |
| mean skin temperature | 29.08 degC | 33.24 degC | +4.16 |
| core temperature | **39.23 degC** | **38.53 degC** | -0.70 |

Total skin loss is 765.8 W at 0.15 against 784.0 W at 0.30. **The thinner
clothing sheds LESS heat**, and the balance says exactly why: halving the
clothing buys 9.9 W of extra dry loss and costs 28.1 W of evaporation.

The evaporative loss is not blocked by the clothing -- `e_max` is 651 W against
an actual 361 W, so there is ample capacity. The body is not producing the
sweat, because the skin is 4.2 degC colder and the skin blood flow is a third of
what it is at 0.30 clo.

So the chain is: thinner clothing, colder skin, cutaneous shutdown, evaporation
collapses by more than the dry gain, core rises. That is a coherent mechanism,
and it is the multiplicative skin gate on skin blood flow -- `2**(err_sk/6)` in
`bf_skin`, which sits OUTSIDE the fraction carrying the core drive and therefore
cannot be overridden by it.

## 3. Wind does not remove it

My first run used 1.5 m/s, well below what a runner meets, so this had to be
checked before anything was concluded.

| wind | dry, 0.15 | latent, 0.15 | skin flow, 0.15 | dry, 0.30 | latent, 0.30 | skin flow, 0.30 | core difference |
|---|---|---|---|---|---|---|---|
| 1.5 m/s | 405.2 | 361.8 | 45.3 L/h | 393.2 | 374.7 | 137.4 L/h | +0.81 degC |
| 2.8 m/s | 438.0 | 328.8 | 31.6 L/h | 391.8 | 376.0 | 59.4 L/h | +0.25 degC |
| 4.0 m/s | 456.5 | 310.3 | 26.3 L/h | 402.9 | 364.5 | 48.8 L/h | +0.21 degC |
| 6.0 m/s | 476.5 | 290.8 | 21.7 L/h | 418.0 | 348.9 | 40.9 L/h | +0.22 degC |
| 9.0 m/s | 492.2 | 275.4 | 18.1 L/h | 433.1 | 334.0 | 35.3 L/h | +0.28 degC |

Wind shrinks the paradox from 0.81 to about 0.25 degC but never removes it. At
higher wind the thin clothing gains more dry loss (+59 W at 9 m/s against +12 at
1.5) and loses almost exactly as much evaporation (-59 W), so the two nearly
cancel and a small residual remains.

## 4. Is the term credible? One number decides, and it is measurable

Everything above is internal consistency. The question the author put is whether
the suite misrepresents reality, and the decomposition turns that into a single
measurable quantity: **the skin blood flow of a hyperthermic exercising person
in cool air.**

The suite computes **18.1 L/h = 0.30 L/min at clo 0.15 and 9 m/s, with the core
at 39.2 degC**. As a share of its own cardiac output that is 4.5 %.

The published benchmarks, from reviews of human cutaneous thermoregulation
(doi 10.4065/78.5.603, not read in full, and a 2023 review of thermoregulation
and exercise, not read in full): resting skin blood flow in a thermoneutral
environment is about 250 to 300 mL/min, in a cold environment it can fall to
about 100 mL/min, and during exercise or hyperthermia it rises to 6 to 8 L/min,
up to about 60 % of cardiac output. Exercise does blunt the response -- the
vasodilation threshold shifts to a higher core temperature and the slope changes
-- but it does not abolish it.

So the suite puts a runner with a core of 39.2 degC at the skin blood flow of a
person resting in comfort. Not at the cold-exposure floor of 100 mL/min, which
would at least be a defensible reading of "cold skin wins", but at the ordinary
resting value, roughly twenty times below what this degree of hyperthermia
produces and an eighth of its own cardiac-output share.

**That is the finding.** The paradox is not a numerical quirk and it is not
nonsense: it follows exactly from the balance. But it rests on a cutaneous
shutdown that the measured physiology does not support at this core temperature,
and the structural reason is visible in the equation -- a multiplicative skin
term that the core drive cannot override, however large the core error becomes.

## 5. What this licenses, and what it does not

It licenses the specific repair rather than the general one. The fault is not
"the model is wrong in the cold"; it is that `bf_skin`'s skin gate has no floor
tied to the core error. A bound of the right shape -- the gate not permitted to
reduce skin blood flow below what the core drive alone would give -- would act
at every condition rather than at the one that was measured, which is what the
author's compensation idea needs in order to transfer.

It does not license output compensation fitted to this curve. The curve was
measured at one condition and its sign flips between 10.5 and 17.6 degC, and the
observation that would calibrate it is matched on both branches.

And it does not settle how much of the cool-end error the repair would remove.
That has to be measured, not inferred from the mechanism -- which is the error I
made six times today.

## Sources

Abstract and review text only, and marked at each citation: Charkoudian,
"Skin Blood Flow in Adult Human Thermoregulation: How It Works, When It Does
Not, and Why", Mayo Clinic Proceedings 2003 (doi 10.4065/78.5.603, verified,
not retracted, no notice), and a 2023 review of thermoregulation and exercise
reached by web search, for which no DOI has been checked here -- the 100 mL/min
cold-exposure figure comes from that one and should be traced to its primary
source before it is quoted outside this repository.

The JOS-3 terms are read from `dict_results()` of the installed
`pythermalcomfort` package; the control laws from
`jos3_functions/thermoregulation.py`.

---

## Correction, 2026-12-23: this decomposition ran at the wrong workload

Found while checking an external reviewer's numbers rather than by taking them on
trust. The reviewer reproduced this document's open-loop figures closely (38.390 /
39.156 against 38.53 / 39.23 at clo 0.30 / 0.15) and built a term partition on top of
them. Reproducing it a third time showed why both agreed: **both set JOS-3's `par`
to 10.6 directly.** For this body `hestia_model.jos3_par()` turns MET 10.6 into
**par 14.31**, because JOS-3's basal rate is not 1 MET. The probe therefore ran at
about three quarters of a 15 km runner's metabolic rate.

Driven at the workload the suite actually uses, at the same 1.5 m/s:

| par | clo 0.30 | clo 0.15 | inversion |
|---|---|---|---|
| 10.6 (this document, and the reviewer) | 38.442 | 39.245 | **+0.803** |
| 14.31 (MET 10.6, what the suite uses) | 39.459 | 38.896 | **-0.563** |

**At the correct workload and this wind there is no inversion at all.** Thinner
clothing makes the runner cooler, as it should. Every watt figure in section 2 above
-- the 9.9 W of dry gain, the 28.1 W of lost evaporation, the 45.1 against
143.7 L/h of skin blood flow -- is a measurement of a body working at par 10.6 and
is not a description of what the suite does.

### What the inversion actually depends on: wind

Same body, correct workload, floor off, sign of (clo 0.15 - clo 0.30):

| air velocity | MRT 10.5 | MRT 20.1 |
|---|---|---|
| 1.5 m/s | -0.563 | -0.751 |
| 3.0 m/s | **+0.788** | -0.181 |
| 4.5 m/s | **+1.128** | **+0.932** |
| 6.8 m/s | **+1.337** | **+1.208** |

The inversion switches on between 1.5 and 3 m/s and grows with wind. The population
sweeps that found the U-curve are not wrong -- they used the correct `par` -- but
they ran at `wind_10m` 9.0, which `process_weather_data` turns into 6.77 m/s at
1.5 m, and the adult race path then adds the runner's own speed on top through
`compute_relative_wind()`. They were deep in the inverted regime, and the clothing
axis was reading out a wind effect.

So the clothing inversion is a **wind-by-clothing interaction**, not a property of
the clothing axis, and the mechanism account in section 2 has to be redone at the
right workload before anything is concluded from it. The gate floor's measured
effects on the population and on both calibration arms are unaffected: those were
all run closed-loop through the suite, which uses the correct `par`.

Note for whoever redoes it: Veltmeijer reports 3.4 to 5.4 m/s, so the correct
ambient wind is lower than the 6.77 used -- but a runner adds roughly 3 m/s of their
own, so the relative air velocity stays above the threshold where the inversion
appears. Fixing the wind does not remove the problem.
