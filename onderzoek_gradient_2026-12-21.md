# Where does the controller leave its operating range? The core-to-skin gradient

**Date:** 2026-12-21, late · **Prompted by:** the author's question whether the
cold-skin problem is a matter of the optimal operating area, and his objection that
low skin temperature reduces blood flow and therefore convection -- which is true, and
is the fault mechanism rather than an argument against it.

## Why this measurement

Vasoconstriction on cold skin is the correct control action at rest: it cuts internal
transport from core to skin, the skin cools into an insulating shell, and the core is
defended. During running the body must shed 10 to 15 times resting heat production, and
the same restriction blocks the disposal that is then needed. The controller is being
driven at an operating point where its gains were never identified: JOS-3's vasomotor
and sweating functions were validated at rest (Takahashi et al. 2020, as
`jos3_leeftijd.py` records), and at rest a large negative skin error never coincides
with a positive core error.

The quantity that would show over-constriction is the core-to-skin gradient. Until
today the trace carried no skin field, so it could not be measured; `t_skin_mean` from
JOS-3 is now recorded at every step.

## Measurement

16.1 km, own pace, clothing from the as-worn table, N = 80 per condition, seed 42,
cardiovascular ceiling on, a Dutch October day at 75 % RH and 12 km/h wind with thin
autumn sun. Core and skin are means over the second half of each runner's race; the
gradient is the median over the field. Run twice, with `COLD_SKIN_LIMIT_K` off and at
its documented diagnostic value of 2.0 K.

| air | WBGT | clo | core, limit off | skin | gradient | core, limit on | change |
|---|---|---|---|---|---|---|---|
| 2 | 2.1 | 0.60 | 39.02 | 34.47 | 4.41 | 38.74 | **-0.28** |
| 6 | 5.9 | 0.40 | 39.15 | 32.98 | 5.82 | 38.54 | **-0.61** |
| 10 | 9.6 | 0.30 | **39.20** | 32.17 | 6.80 | 38.55 | **-0.65** |
| 14 | 13.3 | 0.30 | 38.94 | 33.74 | 5.02 | 38.72 | -0.22 |
| 18 | 17.1 | 0.20 | 38.90 | 33.75 | 5.02 | 38.76 | -0.14 |
| 22 | 20.8 | 0.20 | 38.94 | 34.78 | 4.20 | 38.94 | 0.00 |

## What it shows

**The gradient is not the signature.** It runs from 4.2 to 6.8 K and never leaves the
range a running person plausibly shows in cool air. On this evidence the model does not
constrict absurdly hard, and the figure of about 16 K that I was about to quote from
the cold investigation of 17 December -- and could not find in that document -- would
have been wrong as a description of this configuration.

**The signature is the shape of the core against air temperature.** Without the limit
the modelled core is 39.02 at 2 degC, rises to 39.15 at 6 and 39.20 at 10, then FALLS
to 38.94 at 14 and 38.90 at 18. A runner is hottest at 10 degC and cooler at both 2 and
18. That is backwards, and it is the signature the author's framing predicts: inside
its operating range a controller's response has a consistent sign, and here it reverses.

With the limit on the curve flattens and turns the right way up: 38.74, 38.54, 38.55,
38.72, 38.76, 38.94, rising monotonically from 6 degC upward. The spurious maximum
disappears.

**So the answer to the original question is yes, with a place and a size.** The suite
does predict too high a core in cool events. The worst point is around 10 degC air,
WBGT 9.6, where the median core is about 0.65 degC too high and the median peak 0.74
too high. That is the middle of the Dutch autumn and winter calendar, not the fringe.

What this does NOT establish is that 2.0 K is the right correction. It is a diagnostic
value, not fitted, and its agreement here is evidence that the cold-skin term causes
the reversal -- not that clamping it at 2 K is the fix.

## The transfer functions, and where the authority sits

Read out of `pythermalcomfort/jos3_functions/thermoregulation.py` and measured on one
runner at the 10 degC point (JOS-3 after 60 minutes, 0.30 clo, 9.5 MET, set points 34.0
skin and 37.0 core):

```
sig_dilat = 100.5 * err_cr + 6.4  * (wrms - clds)     = 147.5
sig_stric = -10.8 * err_cr - 10.8 * (wrms - clds)     =  36.9
sig_sweat = 371.2 * err_cr + 33.64 * (wrms - clds)    = 492.6
bf_skin   = bfb * (1 + a*sig_dilat) / (1 + b*sig_stric) * 2**(err_sk/6)
e_sweat   = skin_sweat * sig_sweat * sd_sweat         * 2**(err_sk/10)
```

with err_cr = +1.80 K, wrms = 0.00, clds = 5.22, and err_sk running from -0.41 at the
neck to -11.82 at the hands (mean skin 29.91).

Two things follow, and together they are the whole of the fault.

**The cold signal creates the constriction branch out of nothing.** With no cold signal
sig_stric would be -10.8 x 1.80 = -19.4, clipped to zero, and the denominator would be
1. The cold signal makes it 36.9. A branch that should be inactive in a runner with a
core 1.8 K above set point is the dominant term in the denominator.

**And the gate sits outside the fraction.** `2**(err_sk/6)` multiplies the whole ratio:
0.668 averaged over segments and 0.255 in the hands. The core error enters ADDITIVELY
inside the fraction, the skin error MULTIPLICATIVELY outside it, so no amount of core
drive can override the gate. That is the authority problem stated exactly: it is not
that the core signal is too weak but that it is in the wrong place in the expression.

**The extremities command it.** `clds` is a receptor-weighted sum over segments, and at
this operating point the hands at 22.2 to 22.4 degC supply most of it. The segments that
shed the least heat are commanding the suppression of the segments that shed the most.

## Where the spurious maximum comes from

The as-worn clothing table locates it. At constant clothing the colder air gives the
hotter core, which is the loop working: at 0.30 clo the core is 39.20 at 10 degC air and
38.94 at 14. Below 10 degC the table steps the clothing up, to 0.40 at 6 and 0.60 at 2,
which keeps the skin warmer, weakens the cold signal and brings the core back down to
39.15 and 39.02. The maximum at 10 degC is therefore where "cold enough to chill the
skin" meets "clothing still thin enough to let it", and its position is set by the
table's steps rather than by any physiology.

That is a prediction, and a cheap one: held at one clo across the whole range, the core
should rise monotonically as the air gets colder, with no maximum at all. If it does,
the reversal is confirmed as a clothing-table artefact sitting on top of a real control
fault; if a maximum survives, the fault is deeper than the gate.

## The structural alternative

If the analysis is right, the two error signals should not act independently: with the
core above its set point, cold skin should not be suppressing heat loss at all. Gating
the cold-skin suppression on the core error needs no fitted constant, where the clamp
does. Whether that is the right surgery inside a Stolwijk-lineage model is a modelling
judgement this note cannot settle -- core and skin error combine in several places,
some multiplicatively -- but it is the hypothesis the reversal above points at, and the
one a clinical reference measurement could discriminate.

## Bearing on the rest

This has no bearing on the Boston over-prediction of README issue 24: that was tested
directly on 2026-12-21 and the limit moved it from +56 % to +55 %
(`onderzoek_koudelimiet_2026-12-21.md`). The two findings sit together without
contradiction. The cold-skin term distorts the core in the cool range, and in the
Boston arm the editions it reaches are the two that produce almost no cases, while in a
Dutch autumn event the same distortion sits exactly where the field is.
