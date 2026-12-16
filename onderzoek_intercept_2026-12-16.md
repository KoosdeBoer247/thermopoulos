# Why the calibrated EHS intercept is a factor of three low on both real events

16 December 2026. Follow-up to `onderzoek_helling_2026-12-16.md` section 8.
Nothing in the suite was changed on the strength of this; it is a measurement
and a question for the author.

## 1. The observation

Under the shipped `ehs` intercept of -9.397447 (W_T2 = 0.1), both events the
suite has been tested against come out a factor of three too low:

| Event | Modelled per 1000 | Observed per 1000 | Source of the observation |
| --- | --- | --- | --- |
| Boston Marathon 2015-2019 | 0.150 | 0.45 | Breslow 2021, doi:10.1249/MSS.0000000000002652 |
| Falmouth Road Race 2012-2019 | 0.693 | 2.07 | Stearns 2024, doi:10.4085/1062-6050-0065.23 |

The intercept each event demands by itself is -8.299 for Boston and -8.299 for
Falmouth. That the two agree to three decimals is the two-event result of
section 5 of the earlier document. The shipped value sits 1.098 log-odds below
both, a factor of 3.0.

## 2. Where the gap comes from

The intercept is not fitted on race-day weather. It is fitted on
`REF_CONDITIONS_BOSTON` in `intercept_estimation.py`: a synthetic day with dry
bulb rising 18 -> 22 degC, RH 55 %, wind 2.5 m/s, over four hours, with a field
at training factor 0.30 and acclimatization factor 0.35. The 4.5 / 10,000 target
it is fitted to, however, was observed on the actual Boston editions.

To separate the two differences, the real Boston race days were rerun with the
reference block's own field (0.30 / 0.35 instead of 0.50 / 0.60; n = 1000, seed
42, 10:00 start, `boston_refpop_2026-12-16.json`):

| Step | Intercept that gives 0.45 per 1000 | Shift |
| --- | --- | --- |
| Real race days, field 0.50 / 0.60 | -8.299 | - |
| Real race days, field 0.30 / 0.35 | -8.378 | -0.078 |
| Reference scenario, field 0.30 / 0.35 (shipped) | -9.397 | -1.020 |

So the field assumption accounts for 0.078 log-odds, about 7 per cent of the
gap. The remaining 1.020 log-odds, a factor of 2.8, comes from the weather in
the reference scenario.

## 3. Why the reference scenario is warmer

The block's own comment says it represents "Boston 2017 (one of the Breslow 2021
editions): moderate WBGT ~18degC". The suite's own hindcast of that day does not
agree:

| Boston edition | WBGT, race hours 10-13 | Dry bulb, race hours |
| --- | --- | --- |
| 2015 | 11.5 | 11.6 |
| 2016 | 14.9 | 14.9 |
| 2017 | 15.2 | 16.5 |
| 2018 | 6.0 | 6.2 |
| 2019 | 13.1 | 13.5 |

The real 2017 race hours ran at a dry bulb of 16.5 degC and a WBGT of 15.2. The
reference block assumes 18 rising to 22 degC, a mean of about 20 degC: roughly
3.5 degC warmer than the day it names, and warmer than every one of the five
editions over which the 4.5 / 10,000 was counted. A warmer reference day
produces higher scores, so hitting the same target rate forces the intercept
down. That is the whole mechanism.

Two of the five editions reach a fluid-loss P95 above the 3 % threshold where
W_D starts to contribute (2015: 4.1 %, 2016: 3.8 %), which the Falmouth
editions never do; this is a difference in how the score is reached between the
two events, not a cause of the gap.

## 4. What this does and does not mean

It does not affect `hospitalisation` or `first_aid`. Those are fitted on the
`dtd` block, which replays the real hourly weather of Dam tot Damloop 2024 from
a file rather than a synthetic ramp, so the mismatch cannot arise there.

It does not mean the model is a factor of three wrong in any physiological
sense. The physiology is untouched; what is wrong is the conditions under which
a rate observed on five real race days was reproduced.

It does mean that absolute rates from `ehs` are currently about a factor of
three low, consistently, on both events the suite has been tested against.

## 5. The open question for the author

Calibrating `ehs` on the real Boston editions instead of the synthetic block
would give -8.299, and the same number fits Falmouth independently. That is a
stronger anchor than one synthetic day: two events, two observed series, one
intercept.

Against it: the Breslow 2021 rate is a pooled figure over editions whose field
size and medical-tent practice varied, the suite's hindcast of those days has
not been checked against station measurements, and 2018 in particular (WBGT 6.0,
a cold wet edition) is a day on which the model finds almost no one above 40.5
degC, so the pooled target leans on the warmer editions. Replacing a synthetic
reference with a hindcast also moves the calibration onto ERA5, with the coastal
question of section 8 attached.

No change was made. The decision is the author's.
