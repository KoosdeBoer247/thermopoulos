# Outcome: HESTIA on the Falmouth Road Race, 2012-2019

Run 2026-12-16, after `voorspelling_falmouth_seattle_2026-12-15.md` was written
and committed. That file is not edited. Per-year figures in
`falmouth_runs_2026-12-16.json`.

## Set-up

11.3 km, own pace per runner, clo 0.2, profile 2, endpoint ehs, 2000
participants per year, seed 42, start 09:00 local. Weather: Open-Meteo ERA5
archive for 41.5515 N, 70.6148 W on the eight race days (third Sunday in
August), fetched with the Data Engine's own parameters. The archive's race-hour
maxima average 24.0 +/- 2.0 C against the 23.3 +/- 2.5 C over 18 years reported
by DeMartini 2014 (doi:10.4085/1062-6050-49.3.26), so the weather path itself
checks out. Observed reference: 2.07 heat strokes per 1000 over 2012-2019
(doi:10.4085/1062-6050-0065.23).

## Result

| year | WBGT | T_air | RH | model EHS/1000 | sampling margin | share >40.5 C |
|---|---|---|---|---|---|---|
| 2018 | 21.5 | 22.6 | 73% | 0.06 | 0.05-0.07 | 2.4% |
| 2014 | 22.0 | 22.0 | 68% | 0.32 | 0.24-0.41 | 12.7% |
| 2013 | 23.3 | 22.9 | 66% | 0.21 | 0.17-0.26 | 11.1% |
| 2016 | 23.7 | 24.1 | 68% | 0.65 | 0.48-0.84 | 17.3% |
| 2012 | 25.5 | 25.4 | 77% | 0.50 | 0.34-0.69 | 11.8% |
| 2017 | 25.6 | 25.7 | 65% | 4.57 | 3.49-5.77 | 31.6% |
| 2019 | 27.0 | 25.9 | 82% | 16.65 | 13.87-19.50 | 53.6% |
| 2015 | 29.0 | 26.4 | 73% | 33.12 | 29.01-37.32 | 73.4% |

Mean 7.01, median 0.58, range 0.06 to 33.12 per 1000, against an observed 2.07.

## P1 - level: WRONG on direction for the mean, right for the typical year

Predicted 0.5-1.5 per 1000, i.e. too low. The median is 0.58, inside that band,
and six of the eight years land between 0.06 and 0.65, far below the observed
rate. But the mean is 7.01, which is 3.4x too HIGH, because two years (2015 and
2019) come out at 33 and 17 per 1000. The mean is therefore not a meaningful
summary of this model's behaviour here, and the level error is not a level error
at all: it is a consequence of P2.

The predicted mechanism did hold. Fluid loss at the 95th percentile is 1.8% in
every one of the eight years, against the score's threshold of 3%, so that
channel contributes exactly zero, as expected for a one-hour race.

## P2 - slope against WBGT: CONFIRMED, and far worse than predicted

Predicted "more than a factor 4" between cool and warm. Measured: the cool half
averages 0.31 and the warm half 13.71 per 1000, a factor of **44.6**. Fitted
log-linearly, the model multiplies the rate by 2.27 for every degree of WBGT.
The observed contrast is a factor 2.6 (9.3 versus 24.2 cases, DeMartini 2014),
and Stearns 2024 reports an essentially linear relation (r2 = 0.904) rather
than an exponential one.

How much too steep depends on what WBGT difference sits behind the observed
2.6, which the papers do not state: across our full 7.5 C spread it implies
about 1.13 per degree, and across a narrower 3.5 C split about 1.31. The model's
2.27 per degree is therefore somewhere between three and seven times too steep
in log terms. The direction and the order of magnitude are not in doubt.

**This is the finding that matters most.** The report tells readers that
comparing scenarios is the reliable use of the suite. At 2.27 per degree, moving
a start time to shave 2 C off the WBGT appears to cut the risk fivefold, where
the evidence suggests something closer to a third. The one use the suite
presents as trustworthy is the one this test undermines.

## The steepness starts upstream of the logistic

The share of runners above a core temperature of 40.5 C runs from 2.4% (2018)
to 73.4% (2015). Three-quarters of a recreational field above 40.5 C is not
credible: Falmouth at its hottest produced a few heat strokes per thousand. So
the thermal model itself, not only the logistic that sits on top of it, responds
far too strongly to WBGT. Known issue 9 records the opposite at the cool end
(too few very hot runners on cool days). Taken together, the modelled core
temperature is too flat in cool conditions and far too hot in warm ones.

## WBGT is not a sufficient statistic for this model

2012 (WBGT 25.5) gives 0.50 and 2017 (WBGT 25.6) gives 4.57 per 1000, a
ninefold difference at the same WBGT. 2012 was overcast with 20 km/h of wind,
2017 clear with 15 km/h. The share above 40.5 C differs correspondingly (11.8%
against 31.6%). Regressing this model against WBGT, as the papers do with their
observations, therefore discards information the model is actually using.

## Caveats

- Start time was taken as 09:00. Falmouth has historically started later, and a
  10:00 start would be warmer and would push the warm years higher still. Not
  run.
- Falmouth is coastal; the ERA5 land-sea correction decides per site and hour
  whether it changes anything, and its effect here was not isolated.
- Per-year observed case counts are in the two papers that could not be read in
  full, so the comparison is against the eight-year mean of 2.07 and against
  DeMartini's cool/warm contrast, not against a year-by-year series.
- 2000 participants per year: the sampling margins above are from the bootstrap
  and are narrow relative to the discrepancies discussed.
