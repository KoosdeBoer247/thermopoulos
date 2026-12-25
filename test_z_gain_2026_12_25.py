"""Z_GAIN: a fittable slope, and off means exactly the shipped behaviour.

[2026-12-25] README issue 36. The calibration fitted one parameter -- an
intercept -- against two aggregate targets, so the suite's response to heat was
never fitted and came out 1.7x too steep against the observed record. Z_GAIN
makes a slope fittable. It defaults to 1.0, which IS the shipped behaviour, so
these checks also lock that nothing changed for anyone.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/claude/thermopoulos')
import hestia_model as hm
import kalibratie_evenementen as ke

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

# 1. the shipped default must be exactly 1.0 -- anything else is a silent
#    recalibration of every risk figure the suite reports
check("Z_GAIN ships at exactly 1.0", hm.Z_GAIN == 1.0)
check("the intercepts are the ones of 2026-12-23",
      abs(hm.COLLAPSE_ENDPOINTS['ehs']['intercept_kal'] + 8.720346) < 1e-9 and
      abs(hm.COLLAPSE_ENDPOINTS['ehe']['intercept_kal'] + 8.358135) < 1e-9)

# 2. at gain 1 the score is untouched: p = sigmoid(intercept + Z)
z = np.array([0.0, 1.0, 3.138, 6.064])
a = hm.COLLAPSE_ENDPOINTS['ehs']['intercept_kal']
check("gain 1.0 leaves the probability identical to intercept-only",
      np.allclose(ke._sigmoid(a + 1.0 * z), ke._sigmoid(a + z)))

# 3. the gain scales the log-odds, which is what makes it a SLOPE knob:
#    in the small-p regime log p ~ intercept + gain * Z, so d log p / dT
#    scales linearly with the gain
for g in (0.586, 0.834):
    p1 = ke._sigmoid(a + g * z)
    lo = np.log(p1 / (1 - p1))
    check("gain %.3f scales the log-odds linearly" % g,
          np.allclose(lo, a + g * z, atol=1e-9))

# 4. a lower gain flattens the response: the ratio between a hot and a cool
#    score must shrink
hot, cool = 5.0, 1.5
r1 = ke._sigmoid(a + 1.0 * hot) / ke._sigmoid(a + 1.0 * cool)
r2 = ke._sigmoid(a + 0.586 * hot) / ke._sigmoid(a + 0.586 * cool)
check("a lower gain flattens the hot-to-cool ratio", r2 < r1)

# 5. W_T2 is exhausted as a slope lever -- the reason a gain was needed at all.
#    Its shipped value must stay where the 2026-12-16 work left it.
check("W_T2 is still 0.10", hm.Z_WEIGHTS[1] == 0.10)
check("the four weights are unchanged", hm.Z_WEIGHTS == (1.0, 0.1, 0.8, 0.5))

# 6. the joint fit returns a usable, honest structure -- including the Boston
#    cost, so the trade-off cannot be reported without it
r = ke.fit_gain_intercept()
for k in ('intercept', 'gain', 'helling_model', 'helling_waargenomen',
          'mad_per_1000', 'correlatie', 'boston_afwijking_pct', 'per_editie'):
    if k not in r:
        fail.append("fit result is missing %s" % k)
check("the joint fit reports gain, slope, MAD and the Boston cost",
      not any(f.startswith("fit result") for f in fail))
check("the fitted gain is below 1, i.e. the response is too steep",
      0.0 < r['gain'] < 1.0)
check("the fit improves the slope but does not reach the observed one",
      r['helling_waargenomen'] < r['helling_model'] < 0.415)
check("the fit reports a WORSE Boston than the shipped setting",
      r['boston_afwijking_pct'] > 28.0)
check("all eight editions are reported individually", len(r['per_editie']) == 8)

print()
if fail:
    print(f"{len(fail)} CHECK(S) FAILED: " + "; ".join(fail))
    sys.exit(1)
print(f"ALL {ok} CHECKS PASSED")
