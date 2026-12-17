# Core temperature runs the wrong way below about 14 degC -- but only in summer clothing

**Correction, same day, 14:40.** Sections 4 to 6 below concluded that the cold-end
inversion is a property of JOS-3 itself and not of the suite. That conclusion is
wrong. Section 7, added after the fact, shows the inversion is conditional on the
clothing value: with clothing that varies with temperature it largely disappears.
The sections are left as written so the error stays visible; read section 7 first.

17 December 2026. Nothing was changed. Investigation of why the coldest Boston
edition produces the highest modelled core temperatures.

## 1. What was seen

Boston as the suite hindcasts it:

| Year | WBGT | Air temp | Core P50 | Thermal dose | Ceiling rate /1000 |
| --- | --- | --- | --- | --- | --- |
| 2015 | 11.3 | 11.4 | 39.11 | 25.3 | 44.0 |
| 2016 | 14.9 | 14.6 | 38.89 | 11.2 | 23.0 |
| 2017 | 15.1 | 16.2 | 39.10 | 16.4 | 9.0 |
| **2018** | **5.5** | **5.7** | **39.72** | **125.1** | **2.0** |
| 2019 | 12.5 | 12.7 | 38.89 | 8.3 | 17.0 |

The coldest edition gives the highest core temperature and five times the
thermal dose of any other. The 2018 race was the cold, wet, head-wind edition
that produced hypothermia, not hyperthermia.

## 2. It is not the pacing

A controlled sweep over air temperature with the same participants, fixed
clothing (clo 0.2) and **fixed pace** (`eigen_tempo=False`, 11 MET, marathon
distance, n = 200, seed 42, synthetic weather otherwise identical):

| Air temp | 2 | 6 | 10 | 14 | 18 | 22 |
| --- | --- | --- | --- | --- | --- | --- |
| Core P50, fixed pace | 39.95 | 39.76 | 39.47 | **38.95** | 39.13 | 39.66 |
| Core P50, free pace | 39.95 | 39.67 | 39.36 | 39.17 | 39.11 | 39.65 |

U-shaped, with a minimum at 14 to 18 degC and the cold end as high as the warm
end. Median MET stays 9.5 to 9.7 and the distance is identical across the
sweep, so running faster in the cold is not the cause.

## 3. The mechanism, in one runner

Same participant, fixed MET, from the per-step output:

| Air temp | Core, end | Sweat (ml) | Heart rate | Cardiac reserve |
| --- | --- | --- | --- | --- |
| 2 degC | 39.78 | 801 | 145 | 6.39 |
| 14 degC | 38.85 | 1440 | 155 | 4.59 |
| 22 degC | 38.82 | 1901 | 162 | 3.32 |

Sweat output in the cold is 44 % lower, heart rate lower and cardiac reserve
higher, so skin blood flow is lower as well. The cardiovascular side responds
to ambient heat in the right direction throughout; only the thermal side runs
backwards below about 14 degC.

## 4. It is upstream, in JOS-3 itself

Bare `pythermalcomfort` 4.6.2 JOS3, no suite code, no age or acclimatization
patches, clo 0.2, 2.5 m/s, RH 70 %, 240 minutes, with the full heat balance
read out and summed over all 17 segments (W):

**At par = 9.0, marathon intensity:**

| Air temp | Core | Skin | Production | Dry loss | Evaporation | Respiration | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 39.35 | 23.12 | 763.8 | 482.1 | 176.3 | 105.3 | 0.0 |
| 6 | 39.21 | 25.32 | 763.8 | 442.1 | 222.8 | 98.9 | 0.0 |
| 10 | 39.02 | 27.75 | 763.8 | 407.3 | 264.5 | 91.9 | 0.0 |
| 14 | 38.91 | 29.79 | 763.8 | 362.6 | 316.9 | 84.2 | 0.0 |
| 18 | 38.67 | 31.99 | 762.3 | 320.8 | 366.0 | 75.4 | 0.0 |
| 22 | 38.37 | 34.08 | 756.5 | 276.2 | 415.0 | 65.3 | 0.0 |
| 26 | 38.54 | 34.98 | 754.6 | 205.2 | 495.1 | 54.4 | 0.0 |

**At par = 6.0, the same sweep:**

| Air temp | 2 | 6 | 10 | 14 | 18 | 22 | 26 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Core | 37.32 | 38.20 | 38.39 | 38.33 | 38.23 | 38.13 | 37.95 |

Three things follow.

**The inversion is JOS-3's, not the suite's.** At par 9 the bare model already
puts the core at 39.35 degC in 2 degC air and 38.37 degC in 22 degC air. The suite
amplifies it and adds a correct rise at the warm end, which is why the suite's
curve is U-shaped where the bare model's only falls.

**It is not a missing heat-loss term.** The residual is 0.0 W at every
temperature: production is fully dissipated in all cases, and total loss is
763.7 W throughout. Dry loss rises from 205 to 482 W as it gets colder, exactly
as it should.

**It is the core-to-skin pathway.** Mean skin temperature is 23.1 degC in 2 degC
air against 34.1 degC in 22 degC air. To drive the same 764 W out through a
vasoconstricted periphery, the core must sit higher above the skin. JOS-3's
vasomotor control gives cold-induced vasoconstriction more weight than the
vasodilatory drive of a 39 degC core during hard exercise.

**And it only appears at high metabolic rate.** At par 6 the bare model behaves
correctly in the cold: 37.32 degC at 2 degC, rising to 38.39 degC at 10 degC. The
inversion sets in somewhere between par 6 and par 9. JOS-3 was developed for
thermal comfort at rest and moderate activity; par 9 to 11, which the suite uses
routinely, is far outside that envelope.

## 5. What I could not settle

Whether a mean skin temperature of 23 degC during hard running in 2 degC air is
realistic. A search of PubMed for measured mean skin temperature during running
in cold air returned only heat-exposure studies, so the figure could not be
checked against a measurement series. Mean skin temperature is the quantity to
verify; until it is, the inversion is a strong suspicion and not a proven error.

One check is available from data already in hand: the model predicts a **lower**
heart rate in the cold at identical pace (145 against 155 bpm). FIT files from
runs across a range of temperatures would test that directly. Reduced cardiac
drift in the cold is well established, so the direction is plausible, and the
test is about the magnitude.

## 6. What it means for the suite

- The suite's validated range for core temperature effectively stops at about
  14 degC. Below that the response to ambient temperature runs backwards.
- Boston 2018 at 5.7 degC sits inside that region, and so does the lower part of
  the 2015 and 2019 editions. Every Boston figure in this repository is affected:
  the intercept calibration of issue 18, the two-event test of
  `onderzoek_helling_2026-12-16.md`, and the transfer test of
  `voorstel_drielagen_2026-12-17.md` section 9.
- The `boston` reference block of `intercept_estimation.py` sits at 18 to 22 degC,
  just above the turn of the curve, where the gradient is steepest.
- Falmouth, at 20 to 29 degC, is above the affected range, so the Falmouth work
  stands.

No fix is proposed here. A vasodilation floor during exercise is the obvious
candidate, but it would be a modification to an upstream published model on the
strength of one unverified skin temperature, which is how W_T2 came to be.


---

## 7. Correction: it is the clothing, not the control law

Everything in sections 2 to 6 was computed at `clo = 0.2`, shorts and a T-shirt,
at every air temperature. Repeating the bare JOS-3 sweep at par 9 across
clothing values:

| Air temp | clo 0.2 | clo 0.4 | clo 0.6 | clo 0.8 |
| --- | --- | --- | --- | --- |
| 2 | **39.35** | 39.08 | 38.89 | **38.25** |
| 6 | 39.21 | 38.97 | 38.65 | 38.34 |
| 10 | 39.02 | 38.85 | 38.31 | 38.49 |
| 14 | 38.91 | 38.28 | 38.43 | 38.74 |
| 18 | 38.67 | 38.39 | 38.64 | 39.52 |
| 22 | 38.37 | 38.57 | 39.08 | **40.78** |
| 26 | 38.54 | 38.91 | 40.33 | **42.40** |

With clothing chosen per temperature as a runner would dress (0.8 at 2 degC down
to 0.2 above 18 degC):

| Air temp | clo | Core | Chest skin | Skin blood flow |
| --- | --- | --- | --- | --- |
| 2 | 0.8 | 38.25 | 32.68 | 127.1 |
| 6 | 0.6 | 38.65 | 27.97 | 69.6 |
| 10 | 0.4 | 38.85 | 24.85 | 49.9 |
| 14 | 0.3 | 38.81 | 26.02 | 58.0 |
| 18 | 0.2 | 38.67 | 28.34 | 73.9 |
| 22 | 0.2 | 38.37 | 32.97 | 151.7 |
| 26 | 0.2 | 38.54 | 34.55 | 198.9 |

The core is now **lowest** at 2 degC, chest skin is 32.68 degC instead of 18.05
degC, and skin blood flow is 127 instead of 10. The gross inversion is gone; a
small hump at 10 to 14 degC remains.

JOS-3's vasomotor control responds to cold **skin**. At `clo = 0.2` in 2 degC air
the skin genuinely does get cold, and the law then vasoconstricts correctly. The
law is sound in the other direction too: 26 degC at clo 0.8 gives a core of 42.40
degC, a correct response to over-dressing in heat. The fault was the input.

### What this means for the suite

`CLO_OPTIONS_ADULT` offers 0.1 to 1.0 clo, which is an adequate range. The
interface defaults to option 1, "Shorts and T-shirt (summer)", 0.2 clo, and
nothing adapts it to the event temperature or warns when the event is cold. Every
Boston run in this repository used 0.2 clo at air temperatures of 5.7 to 16.2
degC.

That is defensible for a marathon at 10 to 16 degC, where racers do run in a
singlet. It is not defensible for Boston 2018 at 2 to 4 degC with rain and a
head wind -- which is precisely the edition that stood out.

### What has to be redone

The Boston runs of 16 December, on which the two-event test of
`onderzoek_helling_2026-12-16.md` and the derivation of W_T2 = 0.1 rest, used the
same 0.2 clo. At 10 degC the difference between clo 0.2 and clo 0.6 is about
0.7 degC of core temperature, which moves the intercept Boston demands. Section 8
of that document records the result of the rerun.

### Standing conclusions from this investigation

- The U-shape is real but conditional on clothing, not a defect of JOS-3.
- The suite's default clothing is summer clothing and nothing adapts or warns.
  That is the defect, and it is in the suite.
- Mean chest skin temperature is the quantity that exposes it: 18.05 degC at 2
  degC air in summer clothing against 32.68 degC in winter clothing.
