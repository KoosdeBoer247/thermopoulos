# An environment-driven stop model: built, measured, and what it turns out to be

2026-12-24, at the author's request. `hestia_model.py` (off by default),
`omgevingsstop_sweep_2026-12-24.py`.

## 1. Why, and what the literature allows

README issue 33 established that the RPE stop is anti-selective: at 30 degC and
its only defensible setting it removes 6 % of the field and 0 % of the runners
heading past 42 degC, because it fires on heart-rate reserve and is RAISED by
motivation. Issues 27 and 31 name the real gap: the model keeps integrating heat
into a body that has already collapsed.

The 2026-12-23 review constrains what may be built:

- **Not** a core-temperature termination threshold. Ely et al. 2009
  ([doi](https://doi.org/10.1152/japplphysiol.00577.2009)) found runners above
  40 degC ran 279 +/- 28 m/min against 282 +/- 27 below, P = 0.82. Hyperthermia
  with intact circulation is compensated and those runners finish.
- The **conjunction** of hyperthermia and cardiovascular failure is what stops a
  person. That is the suite's own EHS criterion, so it introduces no new one.
- Withdrawal rises with heat at **field** level: El Helou et al. 2012 give
  withdrawal (%) = 0.02 T^2 - 0.59 T + 5.75 with its minimum 1.40 % at
  14.75 degC. The implementation reproduces that minimum (1.3988), which is the
  only internal check available on the coefficients. Vihma 2010
  ([doi](https://doi.org/10.1007/s00484-009-0280-x)) found non-finishers against
  air temperature and specific humidity at r = 0.72.

## 2. The model

Two hazards, kept apart because they rest on different evidence and fail
differently. Each draws once per step from a stream of its own, keyed on stable
participant attributes so the result does not depend on the order participants
are run in.

**Term A, environmental withdrawal.** El Helou's field curve converted to a
per-minute hazard over a marathon's exposure (240 min) and applied over the
actual race duration. Not selective for any individual; it reproduces an
observed aggregate and nothing more. The duration scaling is the weakest
assumption in the whole model.

**Term B, collapse.** Hazard conditioned on the suite's own EHS state
(`T_rect >= 40.5` and `CO_reserve <= 0.05`): characteristic time
`UITVAL_TAU_INSTORTING_MIN`, default 10 min. Compensated hyperthermia -- hot,
reserve intact -- gets a hazard smaller by `UITVAL_GECOMPENSEERD_FACTOR`
(default 10), which is Ely's observation expressed as a rate.

Every constant is a domain choice with no measurement behind it, and none is
fitted: fitting them against the EHS outcome they alter would be circular. The
model is OFF unless `HESTIA_UITVAL_OMGEVING=1`.

## 3. What it does

N = 200, seed 42, 15 km, own pace, clothing from the table, RH 50 %, wind 4 m/s.
With the model off, every cell is identical to the shipped suite (35 degC:
median peak 42.340, validated band 2.0 %, as warmtesweep_2026-12-24 gives).

| air | WBGT | stopped | collapse | env | median peak off -> on | above 42 off -> on | EHS off -> on |
|---|---|---|---|---|---|---|---|
| 10 | 11.09 | 2.0 % | 2 | 2 | 39.017 -> 39.011 | 0.0 -> 0.0 % | 0.5 -> 0.5 % |
| 20 | 19.42 | 2.0 % | 1 | 3 | 39.250 -> 39.242 | 0.0 -> 0.0 % | 1.0 -> 1.0 % |
| 30 | 27.82 | 31.5 % | 59 | 4 | 40.833 -> 40.783 | 13.0 -> 11.0 % | 23.5 -> 20.5 % |
| 35 | 32.07 | 62.0 % | 120 | 4 | 42.340 -> 41.921 | 64.0 -> 46.0 % | 50.5 -> 37.5 % |
| 40 | 36.36 | 85.0 % | 167 | 3 | 43.880 -> 43.316 | 99.0 -> 81.0 % | 81.5 -> 60.5 % |

**Decomposition at 35 degC**, streams separated:

| configuration | stopped | collapse | env | median peak | above 42 | EHS |
|---|---|---|---|---|---|---|
| off | 0.0 % | 0 | 0 | 42.340 | 64.0 % | 50.5 % |
| both terms | 62.0 % | 120 | 4 | 41.921 | 46.0 % | 37.5 % |
| term B only | 60.5 % | 121 | 0 | 41.923 | 46.5 % | 38.0 % |
| term A only | 3.0 % | 0 | 6 | 42.320 | 63.5 % | 49.5 % |

**Sensitivity to tau** (35 degC; measured before the stream separation, so
reliable to about 1 point): 5 / 10 / 20 / 40 min give 79 / 63 / 48 / 35 %
stopped and 36.5 / 46.0 / 52.0 / 57.0 % above 42 degC.

## 4. What succeeds

- **It is selective**, which is the whole point. 59 of 63, 120 of 124 and 167 of
  170 stops come from the collapse term, i.e. from runners in the EHS state.
  Term A on its own changes the thermal outcome by nothing worth reporting
  (64.0 -> 63.5 % above 42).
- **Cool weather is undisturbed.** 2.0 % withdrawal at 10 and 20 degC against El
  Helou's 1.40 % minimum, with the median peak moving 0.006 to 0.008 degC and
  the EHS share not moving at all. So the cool editions that carry much of the
  calibration -- every Boston edition sits 92 % or more inside the validated
  band -- would barely move.
- **The shape is right**: 2.0, 2.0, 31.5, 62.0, 85.0 % with rising heat.

## 5. What fails, decisively

**The rate is impossible in the middle of the range.** At 30 degC air / WBGT
27.8 the model puts 31.5 % of a 15 km field out. El Helou's curve at the same
air temperature gives 6.05 % -- for a MARATHON, whose exposure is about 2.5
times longer and which should therefore be an upper bound on a 15 km race. The
model overshoots a bound by roughly a factor five. Falmouth 2015 ran at WBGT
29.0, so this is inside the calibration, not a projection-only concern.

The cause is not the hazard. It is the input. Term B fires on the suite's own
EHS state, and README issue 27 recorded that in the rebuilt Falmouth arm,
edition 2015 has **89.8 % of its runners above 40.5 degC**. A collapse model
built on a core-temperature distribution that is itself too hot converts a
hidden over-prediction into a visible one. **You cannot calibrate a dropout
model on top of a thermal model that is out of band in exactly the conditions
where the dropout model fires.**

**And it does not even fix what it was built for.** At 40 degC, with 85 % of the
field stopped, **81 % still end up above 42 degC** (from 99 %). Stopping does
not cool anyone: the post-finish module follows the runner and the core goes on
rising. So removing a runner from the race does not remove him from the band --
it only changes what he is called, from a finisher to a casualty.

**And tau controls everything** while resting on nothing: 5 to 40 min moves the
stop rate from 79 to 35 % and the above-42 share from 36.5 to 57 %.

## 6. The proposal

**Ship it off, and use it as a DIAGNOSTIC of the thermal model rather than as a
dropout model.** This is not a consolation prize. The collapse term converts the
simulated core-temperature distribution into a quantity that published race data
can falsify: a withdrawal rate. If the thermal model were right, term B at any
plausible tau would reproduce a plausible DNF. It overshoots El Helou's upper
bound five-fold at 30 degC while leaving cool weather untouched -- which is
independent, quantitative evidence that the core distribution is too hot
specifically in the warm band, and it localises the error to the same place
issues 27 and 31 found it, by a route that does not use core temperature as its
own evidence.

Concretely, for the author to decide:

1. Keep `HESTIA_UITVAL_OMGEVING` at 0. Nothing in any report changes.
2. Use it as a check: a thermal change that is genuinely an improvement should
   move the diagnostic DNF at 30 degC toward El Helou's 6 % and leave the cool
   cells at about 2 %. That is a test the suite does not currently have.
3. Do NOT fit tau. Fitting it to make DNF plausible would hide the thermal error
   that the diagnostic exists to expose.
4. Term A could be switched on alone with far less risk -- it moves the thermal
   outcome by nothing (64.0 -> 63.5 % above 42) and would give event reports a
   defensible, literature-anchored withdrawal figure. It is also the term with
   the weakest assumption (duration scaling), and it answers no question the
   suite is actually being asked. Probably not worth it either.

## 7. Corrections logged while doing this

Both terms first drew from one shared stream, so switching term A off shifted
term B's draws and the first decomposition credited term B with 40.0 % EHS where
the separated streams give 38.0, and the both-terms case with 33.0 where they
give 37.5. Found while measuring and corrected before reporting; the table in
section 3 for 10 to 40 degC was measured with the shared stream and is reliable
to about one point (both-terms at 35 degC: 63.0 shared against 62.0 separated).
The earlier pickle is kept as `omgevingsstop_sweep_2026-12-24_gedeelde_stroom.pkl`.
