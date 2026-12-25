# Falmouth 2015 reconstructed: the level is fine, the SLOPE is 1.7x too steep

2026-12-25. `falmouth2015_test_2026-12-25.py`. The edition that supplies 114 of
the 272 EHS cases -- 42 % of the whole calibration -- reconstructed along exactly
the arm builder's path: cached weather, the coastal flag from its JSON, the
restored coastal cache, 500 runners, seed 42, profile 1, 11.26 km, 10:00 start.

## 1. The reconstruction reproduces the record exactly

Weather at the window: air 26.03 degC, WBGT 29.45, RH 75.4 %, wind10 1.25 m/s,
clo 0.2000, coastal correction active (48 hours corrected).

Median peak core **41.250**, P90 **42.080**, max 43.129; **89.8 %** above
40.5 degC, 12.6 % above 42, 0.2 % above 43; bands 10.2 / 77.2 / 12.6 %;
**114 EHS**, 116 EHE. Every figure matches what README issue 27 recorded, so the
cached-weather path is deterministic and sound.

## 2. The number that looks like a scandal, and is not

HESTIA's raw criterion gives **228.0 EHS per 1000** here. DeMartini et al. 2014
([doi](https://doi.org/10.4085/1062-6050-49.3.26)), 18 years of medical-tent
records at this very race, gives **2.7 per 1000** at this temperature. A factor
84.

**The suite does not ship the raw criterion.** The logistic intercept
(-8.720346) is precisely the device that maps the physiological score onto
observed incidence, and it is fitted against the real per-1000 record, not
against HESTIA's own conjunction. What the suite reports for 2015 is **5.58 per
1000** against an observed **3.93**. An over-prediction of 42 %, not 8400 %.

The gap between 228 and 2.7 is largely the author's own category distinction of
2026-12-24 in another guise: the raw criterion counts physiological stop
candidates with a thermal threat (categories 1 and 2), while DeMartini and the
calibration target count treated casualties (category 3). They were never the
same quantity.

## 3. What the test actually found: the response slope

| year | air degC | predicted /1000 | observed /1000 | ratio | raw criterion % |
|---|---|---|---|---|---|
| 2018 | 20.23 | 0.48 | 0.90 | 0.54 | 0.4 |
| 2013 | 22.22 | 0.95 | 1.43 | 0.66 | 1.4 |
| 2014 | 22.37 | 0.98 | 1.81 | 0.54 | 1.6 |
| 2012 | 22.93 | 0.93 | 1.60 | 0.58 | 1.4 |
| 2016 | 23.43 | 1.37 | 1.64 | 0.84 | 3.4 |
| 2019 | 24.66 | 3.22 | 2.69 | 1.20 | 10.6 |
| 2017 | 24.71 | 1.90 | 2.57 | 0.74 | 6.4 |
| 2015 | 26.03 | 5.58 | 3.93 | 1.42 | 22.8 |

Log-linear slope against air temperature:

- HESTIA, predicted: **0.415 per degC**
- the eight observed editions: **0.243 per degC**
- DeMartini's independent 18-year regression: **0.250 per degC**

The observed record and DeMartini agree almost exactly (0.243 against 0.250),
which is a strong mutual confirmation that the target is right. **HESTIA's
response to heat is 1.7 times too steep.**

The consequence is systematic and has a sign: the four coolest editions are
UNDER-predicted by a mean factor 0.58, the four warmest OVER-predicted by 1.05
(2015 at 1.42, 2019 at 1.20). The suite under-warns in cool conditions and
over-warns in hot ones -- and since it exists to warn about a warming climate,
too steep a slope means every projection overstates the increase.

## 4. The good news, which is real and should be said plainly

The ranking is excellent. Correlation between predicted and observed across the
eight editions is **0.957**, with a mean absolute deviation of **0.69 per
1000** -- comparable to DeMartini's own fit, whose published mean absolute
deviation is about 0.64 per 1000 with R^2 = 0.653. On level accuracy HESTIA is
about as good as the epidemiological regression it is being checked against.

And the collapse score survives the 89.8 % saturation that looked fatal. Within
2015 the predicted probability still spans P10 1.035 to P90 11.029 per 1000, a
ratio of 10.7, so it ranks runners inside the edition. The reason is the score's
design: the T1 term measures excess over 39.5, not 40.5, and contributes 56.8 %;
the CO-reserve term contributes 40.6 %. The T2 term above 40.5 -- the one that
IS saturated -- contributes only 2.6 %, because its weight is 0.1. The structure
is robust to exactly the over-prediction that worried us.

**So the diagnosis is: fix the gain, not the structure.** That is a much smaller
and better-posed problem than it looked on 24 December.

## 5. A fourth finding, incidental but worth acting on

The dehydration term contributes **0.0 %** to the score at Falmouth 2015: water
loss never passes the 3 % the term needs. One of the four calibrated terms is
doing nothing here. That bears directly on the standing open item to reduce the
collapse score from four weighted terms to two.

## 6. How this sits with everything else

Four independent routes now point at the same thing, and this one puts a number
on it:

1. The validated band is left at about 28 degC air (README 31).
2. The collapse diagnostic overshoots El Helou five-fold at 30 degC (README 34).
3. The core rises for the whole exhausted period, at up to 0.1752 degC/min here
   (README 35; 100 % of this edition's 116 stop candidates, 19 of them invisible
   to the old conjunction, their reserve going at a median core of 40.64 degC).
4. **The response slope to heat is 1.7 times the observed slope** -- the first
   figure that says how much, measured against 18 years of records on this
   course.

The thing to fix is the heat balance's gain in the warm band. The structure, the
ranking and the calibration machinery are sound.
