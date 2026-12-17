# A three-layer replacement for the risk function

17 December 2026. Nothing in the suite has been changed. This is a measurement
and a proposal for the author.

## Summary

The cardiovascular-ceiling event that the suite already computes predicts the
observed total heat illness at the Falmouth Road Race with r2 = 0.925 over eight
editions, using no weights and no intercept. The whole calibrated risk function,
four weights and a fitted intercept, reaches r2 = 0.898 on the same data. One
threshold does the work of five parameters.

The split between heat stroke and heat exhaustion is **not** condition
dependent. Heat stroke is a constant 0.446 +/- 0.073 of all heat illness across
the eight editions, with no relation to WBGT. An idea proposed earlier the same
day, that the split follows the core temperature at the moment the ceiling is
reached, is refuted below.

## 1. The observed data, matched to the simulated window

Per edition, from Table 2 of [Stearns et al. 2024](https://doi.org/10.4085/1062-6050-0065.23)
(not read in full; the table was read):

| Year | WBGT | EHS /1000 | HE /1000 | EHI /1000 | EHS share |
| --- | --- | --- | --- | --- | --- |
| 2012 | 24.0 | 1.60 | 1.70 | 3.30 | 0.485 |
| 2013 | 22.2 | 1.43 | 2.09 | 3.52 | 0.406 |
| 2014 | 24.1 | 1.81 | 1.45 | 3.26 | 0.555 |
| 2015 | 26.7 | 3.93 | 5.52 | 9.45 | 0.416 |
| 2016 | 24.8 | 1.64 | 3.37 | 5.01 | 0.327 |
| 2017 | 25.5 | 2.57 | 3.49 | 6.06 | 0.424 |
| 2018 | 19.8 | 0.90 | 0.81 | 1.71 | 0.526 |
| 2019 | 25.1 | 2.69 | 3.64 | 6.33 | 0.425 |

This window matches the eight editions the suite has been simulating. Earlier
work in this repository used only the pooled EHS figure of 2.07 from the same
paper; the per-edition numbers and the heat-exhaustion series were not in use.

Note the suite's own hindcast runs **+0.69 degC warmer** than the WBGT published
here, averaged over the eight editions. That bias is unexplained and is
separate from the coastal question of issue 17.

## 2. What the three layers are

Measured on all eight editions at n = 1000, seed 42, 09:00 start, keeping the
full trajectory of every runner (`falmouth_banen_2026-12-17.pkl`).

**Layer 1, cardiac reserve below 2 L/min.** Between 74 % and 90 % of the field
enters this band, at a core temperature of about 38.8 to 39.1 degC, and stays in
it for roughly 47 minutes. Essentially the entire core-temperature rise happens
inside it: +0.87 degC in the coolest edition tested, +1.72 degC in the hottest.
This is a physiological state, not an event. It is useless as a criterion and
belongs where it already is, inside the physiology.

**Layer 2, cardiac reserve at the ceiling.** Reached by 1.2 % to 14.9 % of the
field depending on conditions. Once there, the core temperature stops rising:
median +0.00 degC, P95 +0.45 degC. This is the point at which a runner can no
longer sustain the effort, which is what [Gonzalez-Alonso et al.
1999](https://doi.org/10.1152/jappl.1999.86.3.1032) measured directly: volitional
exhaustion at an identical cardiovascular limit, not illness. (Part of that
flatness is imposed by `CV_CEILING_FORCED`, which forces MET down at the
ceiling. The temperature at *entry* is not imposed.)

**Layer 3, the fraction that becomes a medical presentation.** Measured below.

## 3. Layer 2 predicts the observed heat illness

| Predictor | r2 vs observed EHI | r2 vs observed EHS |
| --- | --- | --- |
| Current risk function (4 weights + intercept) | 0.898 | 0.924 |
| Reserve ceiling reached (no fitted parameter) | 0.925 | 0.908 |

On the log scale, against EHI: 0.892 for the risk function, 0.939 for the bare
ceiling event. With eight points these differences are not significant. The
honest statement is that the risk function earns nothing over a single
threshold on this evidence.

## 4. The severity split is not condition dependent

The earlier proposal of 17 December was that the ceiling event splits into heat
exhaustion below 40.5 degC and heat stroke at or above it, so that the ratio
would vary with conditions. It does vary, by a factor of 20 to 30 across these
editions. The observation does not:

| | EHE/EHS ratio, coolest edition | hottest edition | r2 vs WBGT |
| --- | --- | --- | --- |
| Observed | 0.90 (2018) | 1.40 (2015) | 0.162, slope +0.073/degC |
| Exclusive-band proposal | 29.0 (2014) | 0.88 (2015) | strongly negative |
| Current nested criteria | 9.0 (2018) | 1.34 (2015) | negative |

The observed ratio is flat. Both the current criteria and the proposed
exclusive band make it fall steeply with heat. **The exclusive-band proposal is
refuted**, and the current nested criteria are wrong in the same direction,
less severely.

The EHS share of all heat illness is 0.446 +/- 0.073 across the eight editions,
range 0.33 to 0.56, with r2 = 0.197 against WBGT and a slope of -0.015 per degC.
That is as close to condition independent as eight points can show.

What follows is the opposite of the morning's reasoning: the severity split is
not set by the thermal state at the moment of the ceiling. It is set by
something that does not track the weather, which is what a per-person
susceptibility looks like, and what the dual-pathway account of
[Lim 2018](https://doi.org/10.3390/antiox7110149) (not read in full) implies, where
whether the inflammatory cascade fires is a separate matter from the heat.

## 5. The conversion factor

Dividing the modelled ceiling rate by the observed EHI rate gives a factor with
median 9.8 and range 6.1 to 16.6. Applying a fixed 9.8 to all eight editions:

| Year | observed EHI | predicted | error |
| --- | --- | --- | --- |
| 2012 | 3.30 | 2.07 | -37 % |
| 2013 | 3.52 | 3.62 | +3 % |
| 2014 | 3.26 | 3.10 | -5 % |
| 2015 | 9.45 | 15.18 | +61 % |
| 2016 | 5.01 | 4.86 | -3 % |
| 2017 | 6.06 | 6.41 | +6 % |
| 2018 | 1.71 | 1.24 | -27 % |
| 2019 | 6.33 | 10.75 | +70 % |

Median absolute error 17 %, largest 70 %. The factor itself rises with WBGT at
about +1.08 per degC (r2 = 0.381), so the model still over-responds to heat, by
roughly 11 % per degC. That is a bounded residual where the error before the
W_T2 work was a factor of 44.

## 6. The proposal

Replace the logistic score, its four weights and its intercept with:

1. **Physiology unchanged.** Reserve below 2 L/min keeps acting where it acts
   now, on heat dissipation. No output of its own.
2. **Report the ceiling event as what it is**: the number of participants who
   had to reduce effort. This is the predictive quantity. Its real-world
   counterpart is slowing and not finishing, which is recorded completely for
   every runner, unlike medical-tent diagnoses. [Roberts
   2010](https://doi.org/10.1249/MSS.0b013e3181b1cdcf) (not read in full) used exactly
   that construction, and reported 160 unsuccessful starters per 1000 finishers
   at Twin Cities at a start WBGT of 22, which is the same order as the modelled
   ceiling rates here.
3. **One conversion factor to medical presentations**, fitted on observed
   editions rather than on a synthetic reference day, and **one fixed severity
   split** of roughly 45 % heat stroke and 55 % heat exhaustion. Both are
   condition independent on this evidence, which is what makes a single number
   for each defensible, where the present intercept is not.

What this removes: four unfitted weights and an intercept fitted on a reference
scenario warmer than the editions behind its target (issue 18).
What it keeps: the physiology, untouched.
What it does not solve: the absolute level still rests on a fitted fraction. That
fraction now has a meaning, the share of ceiling events that become a medical
presentation, and it absorbs ascertainment as well as susceptibility.

## 7. What would refute it

- The same test on Boston and on the Vermont City Marathon, which has ten
  editions with published EHS incidence and its own WBGT slope. If the
  conversion factor there differs greatly from 9.8, it is event-specific and not
  a susceptibility.
- Did-not-finish counts per edition, which would test layer 2 directly instead
  of through the conversion factor.
- The Radboudumc data of January, which can say whether the ceiling event
  corresponds to anything measured in individuals.

## 8. Limits of this analysis

Eight editions of one event, with two high-leverage years (2015 and 2019).
n = 1000 per edition, one seed, so the ceiling rate carries sampling noise of
the order measured in the seed test of 15 December. The suite's hindcast WBGT
runs +0.69 degC warmer than the published values, which inflates the modelled
response. And the published series disagree with each other on the point this
rests on: [Hosokawa et al. 2018](https://doi.org/10.1007/s00484-018-1517-3) (not read
in full) reported that WBGT explained only 4 to 13 % of the variance in heat
exhaustion over 17 editions, where in this eight-edition window it explains
70 %. That disagreement is unresolved here.

---

## 9. The Boston test: the proposal is not confirmed

Section 7 named the test that would decide this. It has now been run on Boston
2015-2019 (n = 1000 per edition, 10:00 start, from `boston_perloper_2026-12-16.pkl`;
the ceiling rate reads directly off the minimum cardiac reserve, which matches
the trajectory measure at Falmouth to within 2.4 %, r = 0.9996).

### The conversion factor does not transfer

| Event | Modelled ceiling rate /1000 | Observed /1000 | Factor |
| --- | --- | --- | --- |
| Falmouth 2012-2019 | 57.9 | 4.83 (EHI) | 12.0 |
| Boston 2015-2019 | 19.0 | 0.37 (EHS), so 0.83 EHI at a 0.446 share | 22.9 |

Roughly a factor of two apart. A single conversion factor near 10 is therefore
**not** a susceptibility fraction; on this evidence it is event specific. That
was the stated refutation condition and it is met.

Observed Boston figure: 3.7 EHS per 10,000 starters over 136,161 starters
([Breslow et al. 2021](https://doi.org/10.1249/MSS.0000000000002652), not read in
full). Note this is 0.37 per 1000, where the calibration work in this repository
has been using 0.45; the difference may be starters against finishers and should
be checked.

### The ceiling event barely tracks the weather at Boston

| | Ceiling rate vs WBGT |
| --- | --- |
| Falmouth | r = +0.88 |
| Boston | r = +0.29 |

Per edition at Boston the ordering is wrong as well: 44.0 per 1000 in 2015 at a
modelled WBGT of 11.3, against 9.0 per 1000 in 2017 at 15.1. The fluid-loss P95
tracks it instead (4.3 % in 2015, 3.2 % in 2017). Over a four-hour marathon the
ceiling is reached through duration and dehydration rather than heat, so the
weather dependence that makes the quantity useful at Falmouth is absent.

### A larger problem surfaced underneath

The three available sources for Boston race-day WBGT do not agree:

| Source | Boston 2015-2019 WBGT |
| --- | --- |
| This suite's hindcast, race hours 10:00-13:00 | 5.5 to 15.1, mean 11.9 |
| [Brillhart et al. 2025](https://doi.org/10.1097/JSM.0000000000001367) (not read in full) | mean 14 |
| [Breslow et al. 2021](https://doi.org/10.1249/MSS.0000000000002652) (not read in full) | all EHS cases at races averaging 17 to 20 |

A spread of 3 to 8 degC between sources, with the suite at the cold end. The
published figures also disagree with each other, so this is not simply a suite
error, but until it is resolved no Boston comparison carries weight -- including
the intercept calibration of issue 18, which rests on Boston.

Breslow additionally reports that what correlated with EHS incidence was the
**rise** in WBGT from start to peak (R2 = 0.7688), not the level. The suite uses
no such driver.

### Where this leaves the proposal

The parameter economy of section 6 stands: one threshold does what five fitted
and unfitted parameters do, at Falmouth. The claim that the conversion factor is
a transferable susceptibility does not stand. What the Boston test shows is that
the ceiling event means different things at an 11 km race in August and a 42 km
race in April, which is a statement about the quantity, not about the fit.

A fair reading: this is a better structure for one event, not yet a better model.
Vermont City, ten editions at an intermediate distance and season, would say
which of the two it is. The WBGT discrepancy should be settled first.
