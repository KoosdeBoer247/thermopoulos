# Why HESTIA's risk is too steep against WBGT

Follows `uitkomst_falmouth_2026-12-16.md`, which measured a factor 44.6 between
the cool and warm halves of eight Falmouth years where the observation shows
about 2.6. Diagnosed by re-running the coolest year (2018, WBGT 21.5) and the
hottest (2015, WBGT 29.0) with 600 runners each and decomposing the collapse
score term by term.

## Not the cause: the thermal model

Median peak core temperature goes from 39.30 to 40.88 C, a rise of 1.57 C for
7.5 C of WBGT, or 0.21 C per degree. For roughly an hour of hard running that
is a physiologically ordinary number. JOS-3 is not misbehaving.

## Not the cause: the pacing loop

The median pace reduction grows from 1.3% to 3.9% and the 95th percentile from
4.2% to 13.5%. Ely et al. 2007 (doi:10.1249/mss.0b013e31802d3aba, 140
race-years) found elite men slowing by 1.7, 2.5, 3.3 and 4.5% across WBGT
quartiles from 5-10 to 20-25 C, with slower runners penalised more. The model's
response is of that order. The loop is not the problem here.

## The cause: the shape of the risk score

Mean contributions per runner:

| term | 2018 cool | 2015 hot | difference |
|---|---|---|---|
| core above 39.5 C (weight 1.0) | 0.14 | 1.42 | +1.28 |
| core above 40.5 C (weight 4.0) | 0.03 | 2.01 | +1.98 |
| cardiac reserve (weight 0.8) | 0.64 | 1.15 | +0.50 |
| fluid loss (weight 0.5) | 0.00 | 0.00 | 0.00 |
| **total z** | **0.81** | **4.58** | **+3.77** |

A rise of 3.77 in log-odds is a factor exp(3.77) = 43.4, against the 44.6
measured over the eight years. The whole of the slope problem therefore sits in
the score, and **87% of the rise comes from the two temperature terms**.

Two structural reasons:

**1. Temperature outweighs circulation about four to one.** The temperature
terms are unbounded: at a core of 41.5 C they contribute 1.0 x 2.0 + 4.0 x 1.0
= 6.0. The cardiac term cannot exceed 0.8 x 2 = 1.6, because reserve is floored
at zero. The score is temperature-dominated by construction, so anything that
shifts the core distribution moves the risk almost on its own.

**2. The score is additive where the criterion is conjunctive.** The raw EHS
criterion in `hestia_bridge` requires a core at or above 40.5 C **and** a
cardiac reserve at or below 0.05 L/min **at the same moment**. The calibrated
score simply adds its terms, so a runner who is hot but still has ample cardiac
reserve scores high anyway. That contradicts both the suite's own raw criterion
and the clinical picture: a core above 40.5 C is common in healthy finishers
and is not in itself heat stroke, which needs the body to have run out of ways
to shed heat as well. Falmouth is the case where this bites hardest, because at
WBGT 29 the model puts 73% of the field above 40.5 C while only part of them
have exhausted their circulation.

## Secondary finding: slowing down does not lengthen the race

`finish_time_h` is the planned duration, and the pacing loop lowers MET inside a
fixed simulated duration. A runner who slows by 4% still covers 11.3 km in the
same 64 minutes: the median and the 5th and 95th percentiles of finish time are
identical in the coolest and the hottest year. This is internally inconsistent.
Note the direction: the model takes the heat-production benefit of slowing
without the exposure cost of a longer race, so it makes the model cooler rather
than hotter. It is not the cause of the steep slope, but it should be fixed.

## What would follow from this

Making the score conjunctive rather than additive - multiplying the temperature
excess by a circulation factor, or requiring both to be breached - would flatten
the slope, because at high WBGT many runners are hot while fewer have run their
cardiac reserve down. That is a change to the heart of the model and needs
recalibration of every endpoint, so it is not a small edit; and the weights
cannot be set from Falmouth alone. The clinical data from Radboudumc is what
would constrain the relative weight of temperature and circulation.

Until then the honest statement for the reports is narrower than the current
one: the suite compares scenarios **within** one set of conditions, but its
response to a change in conditions is too strong by roughly a factor of three to
seven in log terms.
