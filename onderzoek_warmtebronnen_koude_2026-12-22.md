# Other sources of heat production in cool conditions, and why none of them is the answer

**Date:** 2026-12-22 · **Prompted by:** the author asking, before testing the
three remaining possibilities, whether something else produces heat in cool
conditions that the suite is missing.

## 1. Shivering: ruled out by the control law, no measurement needed

JOS-3 computes `sig_shiv = 24.36 * clds * (-err_cr[0])`, clamped at zero. It
therefore requires a core BELOW its set point. A running athlete's core error was
measured at +1.80 K at the 10 degC point on 2026-12-21, so the term is zero
throughout the race and the post-finish window, where the core stays above 39 degC.
Shivering contributes nothing here.

## 2. Non-shivering thermogenesis: it does fire, and it is small

Unlike shivering, `sig_nst = 2.8 * clds` has **no core term at all**. It is capped
at `1.80*bat + 2.43 + 5.62` W, with `bat = 10**(-0.10502*BMI + 2.7708)`. So it
fires on cold skin alone, however hot the core, which is physiologically doubtful
but is what the model does.

At the measured `clds` of 5.22 the raw signal is 14.6 W, above the cap for every
ordinary build, so the cap governs. Over a field with Veltmeijer's BMI of
23.6 +/- 2.7 the cap averages 12.4 W (sd 3.1), against about 946 W of metabolic
production at 15 km in 89 minutes. That is **1.3 % of production, worth about
0.033 degC of core** by the suite's own measured sensitivity.

One detail is worth keeping: because `bat` falls with BMI, thinner runners get
more of it, so this term adds a little between-runner variance specifically in the
cold -- about 0.008 degC, which is small but has the right sign for the
homogeneity problem.

## 3. A higher metabolic cost of running in the cold: measured, and it lowers the core

According to PubMed the one direct human measurement in the relevant range is Ito
et al.: seven men running at 70 % VO2max for 30 minutes at 5 degC with and without
40 mm/h of rain. Oxygen consumption, ventilation, plasma lactate and
noradrenaline were all significantly higher in the rain, so the energy demand of
running in cold wet conditions really is greater -- but **oesophageal temperature
was significantly LOWER** (doi 10.1055/s-0032-1331770, not read in full). The
extra production did not raise the core; the cooling dominated. And the effect is
rain-specific, since the control condition was also at 5 degC.

## 4. A flaw in my own Veltmeijer test, and then a measurement that makes it moot

Re-reading the comparison turned up something worse than a missing mechanism. The
suite's simulated field finished in a median 89 minutes where Veltmeijer's real
field finished in about 77 -- **15 % slower**, which is 13.8 % less metabolic heat.
The test I have been treating all day as the suite's one solid cool-weather
anchor compared two different fields and called the result agreement.

Estimating from that, I expected the pace correction to be worth about 0.34 degC,
two thirds of the 0.52 degC gap. **Measured, it is worth 0.03 degC.**

| | median duration | finish core | sd | >= 40 degC |
|---|---|---|---|---|
| suite's own pace | 89.0 min | 39.14 | 0.32 | 2.8 % |
| pace scaled to the observed field | 82.0 min | **39.17** | 0.38 | 4.5 % |
| the same, cold-skin limit on | 82.0 min | 38.84 | 0.49 | 4.0 % |
| observed (Veltmeijer) | 77.2 min | 39.2 +/- 0.7 | 0.70 | 15 % |

Two things fall out of this and they matter more than the flaw did.

**The reactive loop absorbs almost all of it.** Scaling the pace median by 13 %
moved the median finishing time only from 89 to 82 minutes -- the suite's own
thermal and cardiovascular pacing slowed the runners back down -- and moved the
core by 0.03 degC where production-based arithmetic said 0.34. The loop eats
roughly nine tenths of the thermal effect of a pace increase. That is the
measurement I said this morning had to be made before anything was built, and
here it is as a by-product.

**So the whole class of answers the author asked about is ruled out.** Any
mechanism that works by raising heat PRODUCTION in cool conditions -- the pace
path, non-shivering thermogenesis, a higher metabolic cost -- is largely
regulated away by a loop that is already in the model. The 0.52 degC gap cannot be
filled from the production side at all.

**And my correction turns out not to change the conclusion.** The pace mismatch
was real but immaterial, because the core barely depends on pace in this regime.
The original reading therefore stands: without the limit the suite matches the
observed level (39.17 against 39.2), and with it the suite is 0.36 degC too cold.

One thing does improve with the limit: the spread goes 0.32 to 0.38 to 0.49
against the observed 0.70, so the limit moves the distribution in the right
direction while moving the level in the wrong one.

## 5. What this leaves

If the gap cannot come from production, it comes from heat LOSS -- which is where
the clothing and vasoconstriction paths already are. That makes the remaining
question narrower than it was this morning: not "what else makes heat" but "how
much suppression of heat loss is right in the cold", with the Veltmeijer level and
the Veltmeijer spread pulling in opposite directions on the answer.

This is the sixth magnitude I have mis-estimated today, and the second time in
this document. The first five came from reading a size off a mechanism's
direction. This one came from arithmetic that ignored a feedback loop I had drawn
in the diagram myself two hours earlier.

## Sources

Abstract only, and marked at the citation: Ito 2013. The JOS-3 control laws are
read from `pythermalcomfort/jos3_functions/thermoregulation.py` in the installed
package. The DOI resolves, is not retracted and carries no notice.
