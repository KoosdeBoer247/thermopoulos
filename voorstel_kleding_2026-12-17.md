# Proposal: a clothing advice and a clothing colour

17 December 2026. Nothing has been changed. The numbers below come from the
suite's own engine, not from bare JOS-3; an earlier note the same day used bare
JOS-3 and overstated how much clothing a runner tolerates.

## 1. Recomputation through the suite's own engine

MET 11, marathon distance, fixed pace, n = 150, seed 42, synthetic weather with
and without sun, so the radiant load is isolated.

| Sun | Air | MRT | clo | Core P50 | Core P95 | Fluid P50 % | Ceiling /1000 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 500 | 10 | 39.4 | 0.05 | 40.00 | 40.24 | 1.50 | 53 |
| 500 | 10 | 39.4 | 0.20 | 39.57 | 39.80 | 1.60 | 107 |
| 500 | 10 | 39.4 | **0.40** | **39.17** | 39.70 | 2.27 | 193 |
| 500 | 10 | 39.4 | 0.80 | 42.65 | 43.92 | 2.29 | 620 |
| 500 | 22 | 50.6 | **0.05** | **39.11** | 39.33 | 2.05 | 173 |
| 500 | 22 | 50.6 | 0.20 | 39.67 | 40.30 | 2.33 | 233 |
| 500 | 22 | 50.6 | 0.40 | 41.78 | 42.78 | 2.25 | 447 |
| 500 | 30 | 58.4 | **0.05** | **40.24** | 41.05 | 2.71 | 300 |
| 500 | 30 | 58.4 | 0.20 | 42.22 | 43.23 | 2.30 | 480 |
| 0 | 10 | 2.2 | **0.40** | **38.84** | 39.06 | 1.97 | 173 |
| 0 | 22 | 14.0 | **0.05** | **38.81** | 39.26 | 1.56 | 113 |
| 0 | 30 | 21.8 | **0.05** | **39.34** | 39.90 | 2.21 | 227 |

Four things follow, and two of them change the earlier conclusions.

**Sun dominates the radiant load.** MRT runs 29 to 37 degC above air temperature
with 500 W/m2 of shortwave. Every sweep earlier in this session set MRT equal to
air temperature, which is a night race. That omission mattered for the level, not
for where the optimum sits: with and without sun the optimum is 0.40 clo at 10
degC and 0.05 clo at 22 and 30 degC.

**The usable window is narrow and the cliff is steep.** At 22 degC in sun the core
goes 39.11 at 0.05 clo, 41.78 at 0.40, 44.97 at 0.80. Over-dressing is far more
dangerous than under-dressing. Bare JOS-3 was much more forgiving, so the earlier
document's tolerance figures should not be used.

**Fluid loss cannot be an objective across the whole clothing range.** It is
nearly flat and even falls as clothing increases (2.05, 2.33, 2.25, 2.13, 2.00 at
22 degC). That is an artefact: in the runaway cases the simulated runner is past
any survivable state, so the fluid figure is not comparable. Fluid is only usable
**inside** the survivable band.

**The ceiling rate is the clean secondary signal.** It rises monotonically with
clothing in every row: 53, 107, 193, 620, 960 at 10 degC. Unlike fluid it stays
interpretable throughout.

And for the suite as it stands: the fixed 0.2 clo is close to right between 10
and 22 degC, and wrong at both ends -- 0.40 would be better at 10 degC, 0.05 at 22
degC and above.

## 2. Proposal: the clothing advice

### Two switches, not one

- `kleding_advies` -- computes a recommended clo for this event's weather, pace
  and duration. An **output**, shown beside the report.
- `kleding_bron` -- what the **simulation** uses: `gedragen` (the user's value,
  the default), `advies`, or `verdeling`.

These must stay separate. Hindcasting a real race needs what people wore; the
optimum answers a different question, and silently substituting it would change
what the model is answering. The 2018 Boston lesson is exactly this.

### The advice in three stages, no invented weights

1. **Survivable band.** Scan clo and keep only values where the 95th percentile
   core temperature stays below a stated bound (40.0 degC is the natural choice,
   being the clinical EHS threshold). Outside this band nothing else matters.
2. **Hypothermia guard.** Drop values where the minimum core falls below 36.5
   degC. Without this the advice tells a walker at 2 degC to wear almost nothing;
   that was demonstrated earlier today.
3. **Within what remains, minimise the peak core temperature**, and report the
   fluid loss and the ceiling rate **alongside** it, not folded in.

Stage 3 deliberately does not combine the three into one cost. The weights would
be invented, which is how W_T2 came to be 4.0.

### Computed, not tabulated

The optimum depends on air temperature, MRT (hence sun, start time and cloud),
wind, MET and duration. A table over temperature and MET alone would miss the
radiant load entirely. A precomputed table over air temperature x MET x (MRT
minus air) x wind can ship for speed, with the full scan as the fallback and as
the generator of that table.

Humidity can be left out of the table: it does not move the optimum, though it
governs how much over-dressing costs.

### Where it lives

The scan needs the physiology, so it belongs with the model, not in the Data
Engine. The Data Engine supplies the weather the scan runs on.

## 3. Proposal: clothing colour

### What is missing

There is no shortwave absorptivity for clothing anywhere in the suite.
`ABSORPTIVITY = 0.95` in `thermal_env.py` belongs to the 0.15 m black globe of
the WBGT instrument. MRT reaches JOS-3 as `jos3_model.tr`, and JOS-3 has no
separate shortwave channel, so a white singlet and a black one are the same
garment to it.

### The change

Add one parameter, `KLEDING_ABSORPTIE`, default 0.70 for an unknown garment,
with option values of roughly 0.35 white, 0.60 light, 0.75 mid, 0.90 black. Keep
`MRT` exactly as it is -- it is defined for a black globe and WBGT depends on it
-- and derive a separate body-level radiant temperature at the one place where
`tr` is set:

```
MRT_lichaam = T_air + max(0, MRT - T_air) * (KLEDING_ABSORPTIE / 0.95)
```

applied only where shortwave radiation is above zero, and only to the positive
part, so that night-time longwave cooling is untouched. Feed `MRT_lichaam` to
`jos3_model.tr` in place of `MRT`. That is a one-line change at each of the three
sites where `tr` is assigned, plus the constant and the option list.

### What it is worth

Approximating colour this way, on a sunny day with MRT 20 degC above air:

| | Effective MRT | Core | Fluid over 4 h | % of 72 kg |
| --- | --- | --- | --- | --- |
| 22 degC, black | 41 | 38.72 | 3.57 L | 5.0 |
| 22 degC, white | 29 | 38.63 | 3.12 L | 4.3 |
| 30 degC, black | 49 | 39.28 | 4.87 L | 6.8 |
| 30 degC, white | 37 | 39.11 | 4.40 L | 6.1 |

About 0.45 L over a marathon and 0.7 percentage points of body mass, against
under 0.2 degC of core temperature. Against the 3 % threshold in `W_D` that is
material. Measured as core temperature alone it would have been dismissed.

(These figures are from bare JOS-3 and should be regenerated through the suite's
engine before use, for the reason given in section 1.)

### Honest limits of this treatment

It conflates shortwave and longwave: `MRT - T_air` is not purely solar. The guard
of applying it only when shortwave is positive limits but does not remove that.
A proper treatment separates the two radiant streams and gives the clothing its
own absorptivity in the radiant exchange, which is a change to JOS-3, not to the
suite.

## 4. What this proposal does not settle

- The cold side of the optimum rests on the vasoconstriction behaviour of issue
  19, which is unverified against measured skin temperature.
- Core temperatures above about 41 degC in these tables are a numerical steady
  state, not a prediction. They mark where the model stops meaning anything.
- Bare JOS-3 and the suite's engine disagree substantially on how much clothing a
  runner tolerates. Only the suite's engine should be used for the advice. The
  earlier document of this date, `onderzoek_kleding_2026-12-17.md`, is bare
  JOS-3 throughout and its tolerance figures are superseded by section 1 here.
- One body shape, one pace, n = 150, three temperatures. The advice table needs a
  proper grid before it ships.

---

## 5. Check of 17 December, 17:15: section 4's verdict was wrong

A verdict given at 17:00 held that this proposal changes no validated output,
because Falmouth runners wore 0.2 clo and the suite therefore had it right. That
was asserted, not measured. Measured now, through the suite's own engine, n = 500,
seed 42, 09:00 start, the cached Falmouth weather:

### A. Falmouth moves by a factor of 13

| Year | Air temp | clo | EHS /1000 | Core P50 | Ceiling /1000 |
| --- | --- | --- | --- | --- | --- |
| 2015 | 26.4 | 0.10 | 0.463 | 39.91 | 64 |
| 2015 | 26.4 | 0.20 | 1.767 | 40.91 | 142 |
| 2015 | 26.4 | 0.30 | **5.998** | 41.87 | 266 |
| 2018 | 22.6 | 0.10 | 0.172 | 39.11 | 6 |
| 2018 | 22.6 | 0.20 | 0.243 | 39.32 | 16 |
| 2018 | 22.6 | 0.30 | 0.602 | 39.84 | 48 |

Across 0.2 clo of range -- a running vest against a T-shirt -- the endpoint moves
by a factor of 13 in the warm edition and 3.5 in the cool one. Clothing is not a
second-order correction. At a single event it is a larger lever than W_T2 was.

The consequence is worse than the proposal. **The entire Falmouth validation is
conditional on a clothing value that was never justified.** The eight-year mean of
2.07 per 1000, the WBGT slope, the r2 of 0.925 against observed heat illness, the
three-layer comparison -- all of it was computed at clo 0.2, and at 0.1 or 0.3 the
model gives a different answer by a factor of several. 0.2 clo is a plausible
value for an August road race, but plausible is not measured, and nothing in the
repository records why it was chosen.

### B. Colour is worth a factor of two, not a rounding error

Falmouth 2015, clo 0.2, with the proposed `MRT_lichaam` scaling applied in the
Data Engine exactly as section 3 describes:

| Clothing absorptivity | MRT, race hours | EHS /1000 | Core P50 |
| --- | --- | --- | --- |
| unchanged (0.95, as now) | 70.4 | 1.767 | 40.91 |
| black, 0.90 | 68.1 | 1.643 | 40.85 |
| grey, 0.70 | 58.8 | 1.231 | 40.61 |
| white, 0.35 | 42.6 | **0.768** | 40.20 |

Black against white is a factor of 2.1 in the endpoint and 0.65 degC of core
temperature. Section 3 estimated under 0.2 degC from bare JOS-3 and called it
material only through fluid loss. Through the suite's engine, with the real
radiant load of an August midday, it is material through core temperature
directly.

Note also that the suite as it stands behaves like a garment of absorptivity
0.95 -- a black globe. Every simulated runner is currently dressed in the most
absorptive clothing there is.

### What this does to the verdict

The 17:00 answer -- that the clothing default is a cheap bug fix and the advice
and colour are unvalidatable additions -- does not survive its own test. Three
corrections:

1. The clothing value is among the most influential inputs in the suite, not a
   second-order one. Fixing the default is not a tidy-up.
2. Colour is worth a factor of two at a warm event, and the current implicit
   value, 0.95, is the worst case rather than a neutral one. Changing it to a
   neutral 0.70 is closer to a correction than to a feature.
3. Every result in this repository that rests on a Falmouth or Boston run rests
   also on an unjustified clothing value. That belongs in the known issues as its
   own entry, above the proposal.

What does not change: the advice algorithm still needs two chosen thresholds, and
there is still no dataset of what runners wore against what happened. The advice
remains unvalidatable. The clothing *value*, and the colour *constant*, are now
clearly first-order and clearly wrong as they stand.
