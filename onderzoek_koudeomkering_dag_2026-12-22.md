# The cold inversion: not observed in the field, and a causal reading of why

**Date:** 2026-12-22 · **Prompted by:** the author asking whether the cold inversion
has ever been seen in the real world, and then for a causal diagram of it.

## 1. Has it been observed? No.

According to PubMed, three strands bear on this and none of them reports an
inverted relationship.

**A documented EHS in cold air, but explained by the individual.** Roberts
describes a well-trained runner who collapsed 10 m before the finish of a
marathon; the race started at 6 degC with 99 % humidity and the three-hour
temperature was 9.5 degC with 62 %, and his rectal temperature in the emergency
department was 40.7 degC (doi 10.1249/01.mss.0000227302.80783.0f, not read in
full). So EHS at 6 to 9.5 degC happens. But he had a viral syndrome the week
before the race and was paced over the last 16 km by a fresh runner, so the case
rests on individual factors rather than on the ambient conditions. That 9.5 degC
sits almost exactly on the suite's spurious maximum is a coincidence, not
evidence.

**The U-shape in medical encounters is real, but its cold arm is a different
illness.** Roberts' review reports that finish-line encounters and course dropouts
increase as conditions move away from the most advantageous 4.4 to 15 degC WBGT
range in either direction, and that the risk rises considerably above 15.5 degC
WBGT. But he attributes the two arms differently: heat stress raises the
finish-line encounter rate, the dropout rate, hyponatraemia and heat stroke, while
cold conditions raise the dropout rate and, when wet, the encounter rate
(doi 10.2165/00007256-200737040-00033, not read in full). The cold arm is
hypothermia and cold-plus-wet, not heat illness. The suite points the other way.

**The real cool-weather mechanism is metabolic, not sartorial.** Grundstein et al.
report that runners who suffer an EHS run at a faster average pace than others,
even controlling for age, sex, race performance and starting-time WBGT, which they
read as the role of metabolic heat production as a risk factor
(doi 10.3389/fspor.2019.00042, not read in full). In cool weather the whole field
runs faster. That is where cool-weather cases come from.

**And the direction, where it has been measured, is the opposite of the suite's.**
Across nineteen 10-km road races the association between WBGT and EHS encounters
per 1000 finishers was small, positive and not significant
(doi 10.1249/MSS.0000000000002068, read in full). Weak, but not negative.

So the inversion is a model defect to be removed, not an effect to be reproduced.
That settles a question issue 9 left open.

## 2. The causal reading

The suite does produce heat strain in cool air, but through the wrong edges.
`onderzoek_gradient_2026-12-21.md` measured the mechanism; what the diagram adds
is how the paths feed each other.

**The paths from cooler air:**

- **Dry heat loss** (correct, present). A colder environment widens the core-to-air
  gradient and sheds more heat. Lowers the core.
- **As-worn clothing** (present, too strong). The table dresses runners more warmly
  as it cools, and the suite's sensitivity to clo is extreme -- 0.2 clo moves the
  Falmouth 2015 endpoint by a factor 13, recorded at
  `KLEDING_AFWIJKING_WAARSCHUWING`.
- **Skin cooling into vasoconstriction** (present, sign inverted). This is JOS-3's
  own control law, not this suite's code: `sig_stric = -10.8*err_cr - 10.8*(wrms -
  clds)`. Measured at the 10 degC point: `clds` 5.22 against `wrms` 0.00, which puts
  `sig_stric` at 36.9 where without the cold signal it would be 0. Vasoconstriction
  then cuts the delivery of heat to the skin and so reverses the first path.
- **Anticipatory pace** (missing entirely). `sample_recreational_pace_min_per_km`
  takes gender, distance and a VO2max z-score, and no weather argument at all. The
  suite has REACTIVE pacing -- MET falls once `T_rect` passes its threshold and once
  the reserve passes 2.0 L/min -- but nothing makes a runner set off faster because
  the morning is cool.

**The edges between them, which is what the first version of this diagram
missed:**

- **Clothing feeds the cold signal.** More clothing keeps the skin warmer and so
  suppresses `clds`. The two defects are therefore not independent: the amber path
  feeds the red one. This is why the 2026-12-21 sweep at a constant clo of 0.30
  still showed the inversion (39.20 degC at 10 degC air against 38.94 at 14), and why
  the clothing table's steps were its location rather than its cause.
- **Clothing feeds dry heat loss** directly, as insulation in series with the
  gradient.
- Those two effects of clothing OPPOSE each other, and the rebuild of 2026-12-22
  measures which wins: Boston 2018 went from clo 0.40 to 0.45 and from 0.20 % to
  1.00 % EHS, so the direct insulation edge beats the skin-signal edge at the cold
  end.
- **Metabolic heat production feeds the cold signal too.** A runner working harder
  has warmer skin, so an added pace path would damp the red path by itself.
- **And the reactive loop bounds all of it.** Core and reserve feed back into
  metabolic production, so a runner who starts faster gets hotter and is then
  slowed. The net effect of adding an anticipatory pace path is therefore bounded
  by machinery the suite already has.

## 3. What follows, and in which order

The red and grey paths are substitutes for the symptom. Switching
`COLD_SKIN_LIMIT_K` on -- damping the red path -- brought the core at Veltmeijer's
conditions to 38.68 degC against 39.2 observed, half a degree too cold. That is not
because the limit is wrong but because nothing else then supplies heat in cool
weather: the red path is currently covering the hole the missing grey path leaves.

So the order is: **the pace path first, then damp the red path.** Taken the other
way round every test fails, as it did on 2026-12-21.

Two things must be measured before anything is built, and both are cheap:

1. **The bound the reactive loop puts on an added pace path.** The ceiling
   machinery already exists and was measured on 2026-12-18 (the forced reduction
   fires for 24.2 % of runners over 1.10 h and 43.3 % over 4.45 h). A pace offset
   is a one-line experiment against it. I have mis-estimated the size of four
   mechanisms today by reading it off the direction instead of measuring, so this
   is a measurement and not an estimate.
2. **A calibration point for the pace-weather relation.** Finish time against
   temperature in mass events is well studied and is the obvious anchor; it has
   not been gathered here yet.

## Sources

Read in full: Breslow 2019. Abstract only, and marked at each citation: Roberts
2006, Roberts 2007, Grundstein 2019. All four DOIs resolve, none is retracted and
none carries a correction or expression of concern.
