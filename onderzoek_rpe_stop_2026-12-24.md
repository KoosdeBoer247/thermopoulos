# The dropout mechanism exists and cannot fire

2026-12-24. Found by the author's question: "my EHS criterion still works, so
those runners do drop out, don't they?" Script `uitval_sweep_2026-12-24.py`.

## 1. The author is right about the criterion, and that is the problem

The EHS criterion works exactly as documented. Over the warm sweep (15 km, own
pace, clothing from the table, RH 50 %, wind 4 m/s, N = 200, seed 42):

| air | WBGT | stopped | EHS | median peak core | validated band |
|---|---|---|---|---|---|
| 10 | 11.09 | **0.0 %** | 0.5 % | 39.017 | 95.5 % |
| 20 | 19.42 | **0.0 %** | 1.0 % | 39.250 | 97.5 % |
| 30 | 27.82 | **0.0 %** | 23.5 % | 40.833 | 36.0 % |
| 40 | 36.36 | **0.0 %** | 81.5 % | 43.880 | 0.0 % |
| 45 | 40.71 | **0.0 %** | 97.0 % | 45.313 | 0.0 % |

[CORRECTION, same day. An earlier version of this table carried rows at 20, 25,
30 and 35 degC whose WBGT and median came from the HUMIDITY axis of
warmtesweep_2026-12-24 and were shifted by one row. The output of the first
dropout run was lost when it was moved to the background, and I filled the gap
from the wrong column instead of saying so. The rows above are measured, at
RH 50 %, by rpe_stop_sweep_2026-12-24.py (10-40) and the surviving lines of the
first run (40, 45); 40 degC appears in both and agrees exactly. The EHS counts
below were never in doubt -- they are verbatim from the first run.]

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

## 5. What making it reachable actually does -- measured, not predicted

`rpe_stop_sweep_2026-12-24.py`. `RPE_STOP_THRESHOLD` is the cleanest single
knob: it touches neither the heart-rate model, nor the training discount, nor
the motivation span, so whatever moves is attributable to reachability alone.
Five settings against four temperatures, N = 200, seed 42.

**Stop rate (% of the field):**

| limit | 10 C | 20 C | 30 C | 40 C |
|---|---|---|---|---|
| 19.50 (shipped) | 0.0 | 0.0 | 0.0 | 0.0 |
| 19.25 | 0.0 | 1.0 | 6.0 | 16.0 |
| 19.00 | 8.0 | 10.5 | 28.5 | 59.5 |
| 18.50 | 19.0 | 21.5 | 51.5 | 79.0 |
| 18.00 | 36.5 | 42.0 | 69.5 | 96.0 |

**The SHAPE is right at every setting**: the rate rises monotonically with heat,
and the stop comes earlier the hotter it is (at 19.25: 97 % of the distance
covered at 20 degC, 90 % at 30, 70 % at 40). That is qualitatively how real
withdrawal behaves.

**The LEVEL is defensible at exactly one setting.** El Helou's withdrawal curve
has its minimum at 1.40 % near 14.75 degC. Only 19.25 gives a plausible
cool-weather floor (0.0 and 1.0 %); 19.00 already puts 8 % of a 15 km field out
at 10 degC, which no mass event shows. Note that 19.25 is also the exact
arithmetic break-even for mf <= 0.5, so the usable window is not merely narrow,
it is pinned to one point.

**The SENSITIVITY makes it unusable as a calibrated mechanism.** A step of 0.25
RPE in a hand-chosen constant with no measurement behind it moves the
cool-weather rate from 0 to 8 % and the 40 degC rate from 16 to 59 %. The whole
plausible range lives inside that one step.

## 6. The decisive finding: it is anti-selective for heat

The question is not how many stop but WHO. Of the runners who end up above
42 degC:

| limit | air | n above 42 | of those, stopped | field stop rate |
|---|---|---|---|---|
| 19.25 | 30 | 24 | **0.0 %** | 6.0 % |
| 19.25 | 40 | 185 | **10.3 %** | 16.0 % |
| 19.00 | 30 | 12 | **0.0 %** | 28.5 % |
| 19.00 | 40 | 143 | 44.8 % | 59.5 % |

At the defensible setting and 30 degC, **not one of the 24 runners heading past
42 degC stops**, while 6 % of the field does. At 40 degC the runners in danger
stop LESS often than the field average (10.3 against 16.0 %). Even at 19.00,
with 28.5 % of the field quitting, not one of the dangerous runners quits.

The reason is structural, not a tuning accident. The stop fires on heart-rate
reserve and is raised by motivation (to 20.5 at mf 1). The runners who reach
42 degC are the fit, motivated ones: their heart-rate reserve holds and their
threshold is the highest. The mechanism removes the unfit and unmotivated, who
were never going to overheat.

The 30 degC column also disposes of the obvious objection -- that stoppers look
cooler only because stopping truncated their heating. There they stop at 90 % of
the distance, with nearly all the heat already stored, and their median peak
(40.763) is indistinguishable from the finishers' (40.789).

## 7. Verdict

Making the stop reachable does NOT supply the missing physiology, and the cost
was never the obstacle: at 19.25 the median peak core moves 0.05 to 0.12 degC,
EHS moves about 1 percentage point, and the share above 42 degC goes 99.0 to
92.5 % at 40 degC and 13.0 to 12.0 % at 30. A recalibration on that would be
cheap. **It is simply not worth doing, because it does not reach the people the
suite is wrong about.** An earlier note in this file predicted an expensive
recalibration as the reason to hold off; that prediction was wrong in both
directions -- the cost is small and so is the benefit.

This confirms, from a second and independent direction, what the literature
review of 2026-12-23 concluded: a core-temperature termination threshold is not
supported, and what is missing is not voluntary exhaustion but collapse and
withdrawal driven by the environment. The RPE stop models cardiovascular
exhaustion. The runners the suite reports at 43 to 45 degC are exactly the ones
it never takes out.

RECOMMENDATION, for the author's decision: leave `RPE_STOP_THRESHOLD` at 19.5
rather than set it to 19.25. A mechanism that fires on 6 % of a field while
catching 0 % of its casualties would read, in a report, as though dropout were
modelled. Inert and documented is more honest than reachable and anti-selective.
The real gap stays what issue 27 named: no collapse, and no environmental
withdrawal. Those are a model to be built, not a constant to be moved.
