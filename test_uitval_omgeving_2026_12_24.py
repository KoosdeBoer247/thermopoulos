"""The environment-driven stop model: structure, streams, and off means off.

[2026-12-24] Added on the external review's point 6C, which noted the new
module had no regression test of its own. Covers the six properties it listed,
plus the two claims the review made about the code that were checked against it
(the CO_reserve timing, refuted; the stream key's uniqueness, measured).
"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm

ok = 0
fail = []


def check(naam, voorwaarde):
    global ok
    if voorwaarde:
        ok += 1
        print(f"  [OK ] {naam}")
    else:
        fail.append(naam)
        print(f"  [FAIL] {naam}")


print(__doc__)

# 1. OFF MEANS OFF -- the shipped default
check("model is off by default", hm.UITVAL_OMGEVING is False)

# 2. each term can be switched off independently
a_was, b_was = hm.UITVAL_TERM_A, hm.UITVAL_TERM_B
try:
    hm.UITVAL_TERM_A = False
    check("term A off gives no environmental hazard",
          hm.uitval_env_gevaar_per_min(40.0) == 0.0)
    hm.UITVAL_TERM_A = True
    check("term A on gives a positive hazard in heat",
          hm.uitval_env_gevaar_per_min(40.0) > 0.0)
    hm.UITVAL_TERM_B = False
    check("term B off gives no collapse hazard",
          hm.uitval_instorting_gevaar_per_min(41.0, 0.01) == 0.0)
finally:
    hm.UITVAL_TERM_A, hm.UITVAL_TERM_B = a_was, b_was

# 3. the collapse hazard has the structure the literature requires:
#    nothing below the clinical threshold, full hazard only where hyperthermia
#    and cardiovascular failure coincide, and a far smaller hazard for
#    compensated hyperthermia (Ely: runners above 40 degC held their speed)
vol = hm.uitval_instorting_gevaar_per_min(41.0, 0.01)
comp = hm.uitval_instorting_gevaar_per_min(41.0, 0.60)
check("no collapse hazard below the clinical threshold",
      hm.uitval_instorting_gevaar_per_min(39.0, 0.01) == 0.0)
check("full hazard is 1/tau in the EHS state",
      abs(vol - 1.0 / hm.UITVAL_TAU_INSTORTING_MIN) < 1e-9)
check("compensated hyperthermia is slower by the stated factor",
      abs(comp * hm.UITVAL_GECOMPENSEERD_FACTOR - vol) < 1e-9)
check("compensated hyperthermia is not zero either", comp > 0.0)
check("a non-finite core temperature gives no hazard",
      hm.uitval_instorting_gevaar_per_min(float('nan'), 0.01) == 0.0)
check("a non-finite reserve falls to the compensated branch, not the full one",
      abs(hm.uitval_instorting_gevaar_per_min(41.0, float('nan')) - comp) < 1e-9)

# 4. El Helou's curve reproduces its own published minimum -- the only internal
#    check available on the coefficients
check("El Helou minimum is 1.40 % at 14.75 degC",
      abs(hm.el_helou_uitval_pct(14.75) - 1.40) < 0.01)
check("the curve is clipped at zero, never negative",
      hm.el_helou_uitval_pct(14.75) > 0 and hm.el_helou_uitval_pct(100.0) > 0)
check("withdrawal rises on both sides of the minimum",
      hm.el_helou_uitval_pct(5.0) > hm.el_helou_uitval_pct(14.75) and
      hm.el_helou_uitval_pct(30.0) > hm.el_helou_uitval_pct(14.75))


class _P:
    def __init__(self, vo2max=50.0, age=40, mf_score=0.5, weight=70.0, height=1.80):
        self.vo2max, self.age, self.mf_score = vo2max, age, mf_score
        self.weight, self.height = weight, height


# 5. the two streams are independent of each other
p = _P()
sa = [hm.uitval_rng(p, 'A').random() for _ in range(3)]
sb = [hm.uitval_rng(p, 'B').random() for _ in range(3)]
check("term A and term B draw different sequences", sa != sb)

# 6. the stream depends on the participant, not on the order participants run in
check("the same participant gives the same stream however it is reached",
      hm.uitval_rng(_P(), 'A').random() == hm.uitval_rng(_P(), 'A').random())
check("a different participant gives a different stream",
      hm.uitval_rng(_P(), 'A').random() != hm.uitval_rng(_P(vo2max=51.0), 'A').random())
check("every key field changes the stream", len({
    hm.uitval_rng(q, 'A').random() for q in
    (_P(), _P(vo2max=51.0), _P(age=41), _P(mf_score=0.6),
     _P(weight=71.0), _P(height=1.81))}) == 6)

# 7. the hazards compose as a per-step probability that cannot exceed 1
for dt in (1.0, 10.0, 600.0):
    pr = 1.0 - np.exp(-(hm.uitval_env_gevaar_per_min(40.0) + vol) * dt)
    if not (0.0 <= pr <= 1.0):
        fail.append("step probability out of range at dt=%g" % dt)
check("the per-step probability stays within [0, 1] for any step length",
      not any(f.startswith("step probability") for f in fail))

print()
if fail:
    print(f"{len(fail)} CHECK(S) FAILED: " + "; ".join(fail))
    sys.exit(1)
print(f"ALL {ok} CHECKS PASSED")
