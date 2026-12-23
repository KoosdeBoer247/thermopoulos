# The pacing loop is deaf to heat

**Date:** 2026-12-23 · **Prompted by:** a contradiction left over from 2026-12-22 --
the pacing loop absorbed about nine tenths of a pace perturbation, yet the suite
still delivers runners at 43 degC. Both cannot be true of one working loop.

## 1. The finding

**They are both true, of different terms.** The loop is strong against
cardiovascular strain and has almost no authority over heat.

Voluntary pace reduction in `hestia_model.py` is the sum of three terms:

    met_reduction = kp_ind * thermal_overshoot + kp_ind_cv * cv_overshoot + cv_integral_met

with `thermal_overshoot = max(0, T_rect - 38.5)` and `K_P_PACING = 0.10 MET/degC`.
For a 15 km runner starting at 10.6 MET:

| term | at 40.5 degC | at 43.0 degC | ceiling |
|---|---|---|---|
| thermal, `K_P x (T - 38.5)` | 0.200 | **0.450** | none |
| cardiovascular, proportional | 0.200 | 0.200 | 0.200 |
| cardiovascular, integral | — | — | 4.240 |

**At a core temperature of 43 degC the thermal term removes 0.45 MET: 4.2 % of the
load.** The runner slows by four per cent while cooking.

To bring that runner from 10.6 MET to the floor of 1.5 would take 9.1 MET. At
0.10 MET/degC that needs an overshoot of 91 degC -- **a core temperature of
130 degC**. The thermal branch of the pacing loop cannot stop anybody. This is not a
gain that wants tuning; the term has no authority by construction.

The nine tenths measured on 12-22 came from the integral term, which may take up to
`PACING_CV_INTEGRAL_MAX_FRAC` = 40 % of the initial load. That term reacts to
cardiac reserve, not to temperature. A runner with intact reserve and a soaring core
is given no reason to slow.

## 2. The gain is used entirely outside the range it came from

The constant's own docstring attributes it to Ely BR et al. (2010), *Med Sci Sports
Exerc* 42(1):135-141, and is honest that this is "een kort (15 min) fietslab-
experiment met milde oververhitting (piek Tc 38,1-38,4 degC)" which "bevestigt het
kwalitatieve verschijnsel, niet per se deze exacte kwantitatieve waarden".

What the docstring does not say is sharper. **The suite's pacing threshold is
38.5 degC and that study's peak core was 38.1 to 38.4.** The source experiment
therefore observed no overshoot at all -- not a small one, none -- and every use of
the linear gain in this model lies outside the range in which anything was measured.

## 3. Why this matters more than the validity bands

The confidence bands added earlier today label the runners who end up outside the
model's envelope. This is why they get there. A loop that cannot respond to heat
will keep a runner at race pace through 41, 42 and 43 degC, and the band then
reports what the loop produced.

It also reframes the dropout question (`onderzoek_uitval_2026-12-23.md`). That review
found the literature supports pacing rather than termination -- people slow, they do
not stop at a threshold. The suite agrees with the literature in structure and then
sets the gain so low that the agreed mechanism does nothing.

## 4. What is NOT yet established

- **The right value of `K_P_PACING` is unknown**, and nothing here should be read as
  proposing one. The sweep run alongside this document varies it over 0.10 to 2.00
  to see what the term is capable of, with `K_P_SIGMA` scaled so the population keeps
  the same relative spread. No value in it is chosen to make an observation come out
  right.
- **A larger gain may be the wrong repair.** Tucker 2006 found the regulation is
  anticipatory, set from the rate of heat storage in the first few minutes, rather
  than proportional to an instantaneous overshoot. A proportional term with a bigger
  constant reproduces the magnitude without the mechanism.
- **Race time is the constraint that decides it.** The suite already runs 89 min
  where Veltmeijer's field ran 77. A gain that brings the temperatures inside the
  bands by making everyone walk has fixed nothing, so the sweep reports median race
  time beside the band shares.
