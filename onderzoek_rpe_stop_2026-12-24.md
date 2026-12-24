# The dropout mechanism exists and cannot fire

2026-12-24. Found by the author's question: "my EHS criterion still works, so
those runners do drop out, don't they?" Script `uitval_sweep_2026-12-24.py`.

## 1. The author is right about the criterion, and that is the problem

The EHS criterion works exactly as documented. Over the warm sweep (15 km, own
pace, clothing from the table, RH 50 %, wind 4 m/s, N = 200, seed 42):

| air | WBGT | stopped | EHS | first aid | median peak core | median min |
|---|---|---|---|---|---|---|
| 20 | 16.0 | **0.0 %** | 1.0 % | 100 % | 38.98 | 90 |
| 25 | 20.4 | **0.0 %** | 4.0 % | 100 % | 39.25 | 90 |
| 30 | 25.1 | **0.0 %** | 23.5 % | 100 % | 39.72 | 92 |
| 35 | 30.4 | **0.0 %** | 50.5 % | 100 % | 42.34 | 94 |
| 40 | 36.4 | **0.0 %** | 81.5 % | 100 % | 43.88 | 98 |
| 45 | 40.7 | **0.0 %** | 97.0 % | 100 % | 45.31 | 122 |

Of the EHS cases themselves -- 2, 8, 47, 101, 163 and 194 runners -- **0.0 %
stopped at every single temperature.**

So at 45 degC the suite states both of the following about the same field: 97 %
have exertional heat stroke, and all of them finished, in a median 122 minutes,
with a median core of 45.3 degC. Those two statements cannot both be true. The
warning is produced and then has no consequence.

## 2. The mechanism is not missing. It is unreachable.

README issue 27 recorded that "the missing physiology is dropout". That was
imprecise, and the author's question exposed it. HESTIA HAS a dropout
mechanism: an RPE stop with a motivation-dependent limit
(`rpe_stop_threshold`, `RPE_STOP_ENDS_RACE = True`, `RPE_FROM_CVR_HR = True`),
plus a first-aid flag at `T_rect >= 40.5`. Both are switched on.

The stop never fires because of arithmetic, not judgement:

    rpe_physical   = clip(base_rpe * (1 - training_factor * 0.15), 6, 20)
    base_rpe       = 6 + 14 * heart-rate reserve        -> at most 20
    stop threshold = 19.5 + 2.0 * max(0, mf_score - 0.5) -> at least 19.5

At the population's standard `training_factor = 0.25`, the highest
`rpe_physical` any runner can reach -- heart rate pinned at that runner's own
maximum, heart-rate reserve 1.0 -- is

    20 x (1 - 0.25 x 0.15) = **19.25**

against a lowest possible threshold of **19.500**. Measured over the 200
profiles: **0 of 200 runners can reach their own stop threshold**; the smallest
shortfall is 0.25 RPE and the largest 1.25. The stop becomes reachable only at
`training_factor <= 0.1667`:

| training_factor | highest reachable rpe_physical | 19.5 floor |
|---|---|---|
| 0.000 | 20.000 | reachable |
| 0.100 | 19.700 | reachable |
| 0.1667 | 19.500 | unreachable (equality fails the strict comparison path) |
| 0.250 | 19.250 | **unreachable** |
| 0.400 | 18.800 | unreachable |

So in every production run at the default training factor, the dropout
mechanism is dead code. That is why the sweep gives exactly 0.0 %, at every
temperature, rather than a small number.

## 3. How it got there

The 2026-10-19 note records the history honestly. A FIXED limit made "EVERY
runner who approached the ceiling stop before the forced slowing could act", so
the limit was made motivation-dependent and raised to 19.5-20.5. The same note
records "without it, 6 %, late in the race". The raise cured over-stopping and
produced never-stopping, because it was set against `rpe_total` thinking while
the firing path uses `rpe_physical`, which carries a training discount of up to
15 %. Nothing in the note is wrong; the interaction was not measured.

## 4. What this does and does not mean

It does NOT mean the suite's comparative use is affected: the 12-24 sweep showed
the warm side monotone in both axes, and every arm of the calibration was fitted
with the stop equally inert, so no comparison between events, editions or
scenarios is distorted by it.

It DOES mean the absolute warm-side numbers are produced by a body that never
stops. The peak-core distribution, and therefore every band share in README
issue 27 and 31, is the distribution of a field that ran to the finish through
heat stroke.

## 5. What it would cost to repair, which is why this is not repaired here

Making the stop reachable is a one-line change in either direction (the
threshold floor, or the training discount). The consequence is not one line.
Runners who stop peak lower, so:

- the peak-core distribution moves down in exactly the hot editions,
- Falmouth 2015, which supplies 114 of the 272 EHS cases (42 % of the whole
  calibration), loses cases first and most,
- so both logistic intercepts (-8.720346, -8.358135) must be refitted,
- and the Boston/Falmouth event mismatch (+28 % / -7 %) moves by an unknown
  amount and sign.

That is a recalibration, not a bug fix, and the direction cannot be guessed
from here: the 12-23 censoring test showed that every cap on the stored peak
made the event mismatch WORSE, and a dropout model is a cap that also shortens
exposure. It has to be measured, and it is the author's decision whether to
spend a calibration on it.
