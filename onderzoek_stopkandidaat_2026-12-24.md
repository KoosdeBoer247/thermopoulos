# Stop candidacy: a physiological alarm, kept apart from a dropout prediction

2026-12-24, the author's formulation. `hestia_model.py` (reporting only),
`stopkandidaat_sweep_2026-12-24.py`, `test_stopkandidaat_2026_12_24.py`.

## 1. The distinction

CO_reserve = 0 is not a prediction that a runner stops. It is a physiological
alarm: the computed cardiovascular reserve is exhausted and the runner can no
longer support the demanded effort in the same way. The suite was conflating
that with dropout, in both directions -- it had no label for the alarm, and the
one mechanism that could stop anyone fired on something else entirely
(README 33). Three categories, deliberately apart:

1. **Physiological stop candidate** -- the computed reserve is exhausted.
2. **Elevated thermal threat** -- on top of 1, the core is STILL RISING, or is
   past the clinical threshold.
3. **Actual dropout** -- an observed event, or one modelled separately
   (README 34, off by default). Never inferred from 1 or 2.

The bands, as the author set them, in L/min: above 2.0 reserve remains; between
2.0 and 0 it is falling and the model is already slowing the runner; at or below
0 it is exhausted, and the runner becomes a stop candidate.

**No new constants.** The edges are the suite's existing
`CO_RESERVE_PACING_THRESHOLD` (2.0, where cardiovascular pacing begins) and
`CO_RESERVE_CEILING_TOL` (0.05, the suite's zero); the clinical threshold is
`T_AUC_KLINISCH`. "Still rising" is a strict positive rate with no tolerance, so
it adds no tunable either -- JOS-3 is deterministic here, so there is no noise
to threshold against.

**It stops nobody.** The pass runs after everything, over the official
`co_reserve` written back from the CVR link, so it cannot affect any computed
value or any calibration. Verified: the median peak core and the EHS share are
identical at every temperature to the runs before it existed (39.017, 39.250,
40.833, 43.880 and 0.5, 1.0, 23.5, 81.5 %).

## 2. Measured

N = 200, seed 42, 15 km, own pace, RH 50 %, wind 4 m/s.

| air | WBGT | stop candidate | still rising | past 40.5 | existing conjunction |
|---|---|---|---|---|---|
| 10 | 11.09 | 1.5 % | 1.5 % | 0.5 % | 0.5 % |
| 20 | 19.42 | 3.5 % | 3.5 % | 0.5 % | 0.5 % |
| 30 | 27.82 | 25.5 % | 25.5 % | 21.5 % | 21.5 % |
| 40 | 36.36 | 81.5 % | 81.5 % | 79.5 % | 79.5 % |

## 3. First finding: the existing conjunction is nearly blind in cool weather

The suite already had a 'point of no return' pass (2026-09-29) for the
conjunction `T_rect > 40.5 AND reserve gone`. It requires both. A runner whose
reserve goes at 39.8 degC was invisible to it.

| air | candidates | of those, never reached the conjunction | core when first a candidate (median, min, max) |
|---|---|---|---|
| 10 | 3 | **2** | 39.98 (39.75, 40.96) |
| 20 | 7 | **6** | 39.73 (39.28, 40.76) |
| 30 | 51 | 8 | 41.11 (39.86, 42.75) |
| 40 | 163 | 4 | 43.02 (39.51, 45.55) |

At 20 degC, **six of the seven stop candidates never appeared in the
conjunction**: seven times as many candidates as the suite could previously see.
Their reserve goes at a median core of 39.73 degC, the lowest at 39.28 -- not yet
clinically hot, and therefore not yet anything the suite reported.

This matters most where the suite's other problems do not bite. The cool
editions sit comfortably inside the validated band (Boston 92 % or more), the
gate-floor repair settled the cold arm, and the warm-side issues of README 27
and 31 are far away. So this is a risk signal the cool arm did not have, in a
range where the thermal model is on its firmest ground.

## 4. Second finding: slowing never contained the heat. Not once.

The author's point was that lowering the pace cuts heat production but does not
guarantee the balance turns negative. The measurement is stronger than that.

**"Still rising" equals "candidate" at every temperature** -- 1.5/1.5, 3.5/3.5,
25.5/25.5, 81.5/81.5 %. Every one of the 224 stop candidates across the four
cells has at least one step where the core is still rising while the reserve is
gone. And the median rising time equals the median candidate time exactly
(10.0/10.0, 10.0/10.0, 20.0/20.0, 40.0/40.0 min), so the core is rising for the
WHOLE period they are exhausted, not part of it.

| air | median min as candidate | median min rising | steepest rise while exhausted |
|---|---|---|---|
| 10 | 10.0 | 10.0 | 0.0203 degC/min |
| 20 | 10.0 | 10.0 | 0.0157 degC/min |
| 30 | 20.0 | 20.0 | 0.1695 degC/min |
| 40 | 40.0 | 40.0 | 0.2599 degC/min |

So in this model the cardiovascular limit never, in any runner, turns the heat
balance negative while the reserve is gone. That is the author's hypothesis
confirmed, and it is also a warning about the model: 0.1695 degC/min at 30 degC
is about 10 degC an hour, which is itself part of the warm-side over-prediction
that README 27 and 31 record. A rise that steep while the runner is already
being slowed says the heat balance, not the pacing loop, is what is wrong.

One honest limit: with a 10-minute step, "still rising" is measured over
10-minute intervals, so a plateau shorter than that is invisible here.

## 5. What this does not claim

It does not predict dropout, and nothing downstream may read it as such. A stop
candidate is a runner the model says is in cardiovascular trouble; whether he
stops is category 3, which is either observed or modelled separately and is off.
Nor does candidacy mean the reserve is literally zero blood flow to muscle: it
means the demanded circulatory capacity exceeds the computed available capacity,
which is a model quantity, not a measurement.

## 6. Where it leaves the open questions

The warm side keeps its four findings unchanged (README 27, 30, 31, 32). What
this adds is a second, independent risk channel in the COOL range, and a
quantitative statement that the pacing loop cannot contain the heat once the
reserve is gone -- which points, again, at the heat balance in the warm band as
the thing to fix, and at Falmouth 2015 as where to fix it.
