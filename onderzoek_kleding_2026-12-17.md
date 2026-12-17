# Clothing: the optimum, and what humidity, radiation and colour do to it

17 December 2026. Nothing was changed. Bare `pythermalcomfort` 4.6.2 JOS3, one
body (1.78 m, 72 kg, 35 y, male), 240 minutes, wind 2.5 m/s unless stated.

## 1. The optimum exists, and metabolic rate weighs as much as temperature

Clothing that minimises core temperature after 240 minutes:

| | 2 degC | 6 | 10 | 14 | 18 | 22 | 26 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MET 3 | 0.05 | 0.05 | 0.05 | 0.05 | 0.05 | 0.05 | 0.45 |
| MET 5 | 0.05 | 0.05 | 0.05 | 0.95 | 0.70 | 0.45 | 0.20 |
| MET 8 | 0.90 | 0.80 | 0.65 | 0.50 | 0.35 | 0.15 | 0.05 |
| MET 11 | 0.55 | 0.50 | 0.35 | 0.25 | 0.15 | 0.05 | 0.05 |
| MET 14 | 0.35 | 0.25 | 0.20 | 0.08 | 0.05 | 0.05 | 0.05 |

For MET 8 to 14 this is what practice does: less clothing as it warms and as the
pace rises. Against the suite's fixed 0.2 clo the gain reaches -1.39 degC at MET
14 and 2 degC, and -1.28 degC at MET 11. At MET 14 and 10 degC the gain is 0.00:
0.2 clo is already optimal there, which is the Boston range.

**The MET 3 and 5 rows are not usable.** Minimising core temperature drives the
answer toward undressing: at MET 3 and 2 degC it wants 0.05 clo and settles the
core at 36.39 degC, heading for hypothermia. The objective has to be two-sided --
hold the core inside a band rather than minimise it -- or the advice is dangerous
at low workload. The MET 5 jump to 0.95 clo at 14 degC is a spurious minimum of
the same flat objective.

## 2. Humidity: it does not move the optimum, it moves what is at stake

An earlier note in this session said humidity has no effect. That was wrong: it
reported only where the minimum sits, not what the minimum is worth.

Core temperature at MET 11, MRT = air temperature:

| Air | RH | optimal clo | core at optimum | at clo 0.2 | at clo 0.6 |
| --- | --- | --- | --- | --- | --- |
| 22 | 30 | 0.05 | 38.53 | 38.66 | 39.44 |
| 22 | 90 | 0.05 | 38.61 | 38.82 | 41.75 |
| 30 | 30 | 0.05 | 38.82 | 38.99 | 41.40 |
| 30 | 90 | 0.05 | 39.25 | 40.44 | 45.85 |
| 34 | 30 | 0.05 | 39.00 | 39.25 | 42.73 |
| 34 | 90 | 0.05 | 40.57 | 42.67 | 48.25 |

The optimal clo stays at 0.05 throughout. But the **penalty for over-dressing
grows with humidity**: at 22 degC the gap between 0.05 and 0.6 clo is 0.90 degC at
RH 30 and 3.14 degC at RH 90. Humidity does not change what to wear; it changes
how much the choice matters.

(Core temperatures above about 41 degC in the clo 0.6 column are a numerical
steady state, not a prediction. They mark where the model runs away.)

## 3. Mean radiant temperature acts on fluid loss, not on core temperature

At MET 11 and the optimal clothing, raising MRT 25 degC above air temperature
changes the core by 0.19 degC at 22 degC air and 0.36 degC at 30 degC. That looked
negligible, and it is -- for core temperature. The heat balance shows where the
load actually goes. At 30 degC air, clo 0.05, raising MRT from 30 to 55 degC:

| MRT | Core | Skin | Dry loss (W) | Evaporation (W) |
| --- | --- | --- | --- | --- |
| 30 | 39.01 | 35.69 | 176.6 | 693.4 |
| 40 | 39.15 | 36.12 | 111.8 | 758.3 |
| 55 | 39.37 | 36.71 | 12.4 | 857.6 |

Dry loss collapses by 164 W, which is the radiant load arriving, and evaporation
rises by the same amount. The core barely moves because sweating absorbs it. The
cost shows up as fluid:

| Air | MRT - air | Core | Evaporation (W) | Fluid loss over 4 h | % of 72 kg |
| --- | --- | --- | --- | --- | --- |
| 22 | 0 | 38.58 | 482.3 | 2.87 L | 4.0 |
| 22 | 25 | 38.77 | 637.5 | 3.80 L | 5.3 |
| 30 | 0 | 39.01 | 693.4 | 4.13 L | 5.7 |
| 30 | 25 | 39.37 | 857.6 | 5.11 L | 7.1 |

**So the objective used in section 1 was the wrong one.** Core temperature hides
what radiation does. Any clothing advice has to weigh fluid loss as well, and the
suite's own `W_D` term starts contributing above 3 % dehydration, which is
exactly the range these figures sit in.

## 4. Clothing colour is not in the model at all

There is no albedo or shortwave absorptivity for clothing anywhere in the suite.
`ABSORPTIVITY = 0.95` in `thermal_env.py` belongs to the 0.15 m black globe of
the WBGT instrument, not to the runner. MRT reaches JOS-3 as `jos3_model.tr`, and
JOS-3 has no separate shortwave channel: a white singlet and a black one are the
same garment to it.

Approximating colour as a scaling of the solar part of MRT -- black absorbs about
0.90 of shortwave, white about 0.35, against the globe's 0.95 -- on a sunny day
with MRT 20 degC above air:

| | Effective MRT | Core | Fluid loss over 4 h | % of 72 kg |
| --- | --- | --- | --- | --- |
| 22 degC air, black | 41 | 38.72 | 3.57 L | 5.0 |
| 22 degC air, grey | 35 | 38.67 | 3.34 L | 4.6 |
| 22 degC air, white | 29 | 38.63 | 3.12 L | 4.3 |
| 30 degC air, black | 49 | 39.28 | 4.87 L | 6.8 |
| 30 degC air, white | 37 | 39.11 | 4.40 L | 6.1 |

Colour is worth about **0.45 L over a marathon**, or 0.7 percentage points of
body mass, and under 0.2 degC of core temperature. Against the 3 % threshold in
`W_D` that is material -- roughly a quarter of the distance from 4.3 % to 5.0 %.
Measured as core temperature it would have been dismissed as noise.

This is a first-order approximation: JOS-3 has no shortwave channel, so colour
can only be represented by adjusting the radiant temperature it is given. A
proper treatment needs an absorptivity on the clothing and a separate shortwave
term.

## 5. What this means for a clothing advice

- The optimum is real and computable, and depends on air temperature, metabolic
  rate and wind. Wind shifts it one or two steps and then saturates. Humidity
  does not shift it.
- The objective must be two-sided in core temperature and must include fluid
  loss. Minimising core temperature alone gives dangerous advice below MET 8 and
  blinds the advice to radiation and colour entirely.
- Advice and simulation input have to stay separate. Hindcasting a real race
  needs what people wore; the optimum answers a different question.
- A better default than either a fixed 0.2 or the optimum is a realistic
  temperature-dependent value, and better still a distribution across the field.
  Unlike susceptibility, how a field dresses is observable.
- Below about 10 degC the cold side of the optimum rests on the vasoconstriction
  behaviour of issue 19, which is unverified. Treat that part as provisional.

## 6. Limits

One body, par 11 unless stated, 240 minutes, bare JOS-3 without the suite's age
and acclimatization patches, and MRT handled as a single number rather than a
sun-and-sky split. The colour figures are an approximation as described in
section 4.
