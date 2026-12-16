"""Golden-output regression test.

tests/golden_reference.json was produced by the calibration version of
2026-11-04 (HUTAS maximum skin wettedness and dripping sweat in JOS-3).
[2026-11-19] Regenerated for the ERA5 land-sea correction: only the Data
Engine pipeline entries changed (new column T_air_era5; in
de_process_coastal the former 3 C coastal correction is gone, and the new
correction is not applied because the dump runs with ERA5_KUST_OFFLINE=1).
Every other number was checked to be identical to the previous reference.
[2026-11-23] Regenerated for PYROX option B (each group an ensemble of
members that differ in heat tolerance, pyrox_model.PyroxPopulation): only the
'pyrox' entries changed (ensemble means plus the new keys fraction_emergency,
fraction_caution, member_peak_strain, resilience_factors, heterogeneity_cv).
All other entries were checked to be identical to the previous reference.
[2026-12-07] Regenerated after the independent review: wind at 1.5 m from the
Liljegren/EPA power law (also in HESTIA), WBGT with the natural wet bulb (new
column T_wetbulb_natural), Data Engine requests in GMT, and the recalibrated
intercepts. These change most weather-derived and HESTIA entries by design.
[2026-12-12] Regenerated after the net fluid deficit was coupled to JOS-3
thermoregulation and the intercepts were recalibrated: only the HESTIA-based
entries changed (clinic, engine_df, engine_stats, engine_trace0, loper_*);
the weather pipelines, Klimatos, HEAT-Lim, radiation, reference weather and
PYROX entries were checked to be identical to the previous reference.
[2026-12-12, later] Regenerated for the two-time-constant heart-rate recovery
in the clinic reconstruction (version 2 the same day: slow part only after a
stop): only clinic.*.hr.*.hr changed and the column
hr_direct was added; co_reserve, co_vraag and co_max are identical.
[2026-12-15] Regenerated after body size and VO2max were linked
(TECHNICAL_REFERENCE 4.6.2a) and the intercepts recalibrated: the sampled
population itself changes, so engine_df, engine_stats and engine_trace0
changed by design, and in loper_per_run only p_collapse and eac_kans (the
recalibrated intercepts). The weather pipelines, Klimatos, HEAT-Lim,
radiation, reference weather, PYROX and clinic entries were checked to be
identical to the previous reference.
[2026-12-16] Regenerated again after W_T2 was lowered from 4.0 to 0.1 and
every endpoint recalibrated (onderzoek_helling_2026-12-16.md). Only the
collapse probability moved: engine_df, engine_stats and loper_per_run's
p_collapse, 48 of 14749 fields. eac_kans is unchanged, which is the expected
check that the EAC endpoint does not use the collapse score. This test
re-runs the same seeded computations (weather pipelines, HESTIA event engine,
runner module, clinic reconstruction, calibration reference weather, PYROX)
and requires every number to match within a relative tolerance of 1e-9, so a
refactoring cannot silently change model results.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent


def _close(a, b, path="root"):
    if isinstance(a, dict):
        assert isinstance(b, dict) and set(a) == set(b), f"{path}: keys differ"
        for k in a:
            _close(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), f"{path}: length differs"
        for i, (x, y) in enumerate(zip(a, b)):
            _close(x, y, f"{path}[{i}]")
    elif isinstance(a, float) and isinstance(b, (int, float)):
        assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12), f"{path}: {a} != {b}"
    else:
        assert a == b, f"{path}: {a!r} != {b!r}"


def test_golden_outputs(tmp_path):
    out = tmp_path / "golden_now.json"
    subprocess.run([sys.executable, str(HERE / "golden_dump.py"), str(ROOT), str(out)],
                   check=True, capture_output=True, text=True, timeout=900)
    _close(json.load(open(HERE / "golden_reference.json")), json.load(open(out)))
