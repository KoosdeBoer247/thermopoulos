# Manifest — release 2026.10.27

Every file in the release and what it does. History of individual files:
`CHANGELOG.md`. Architecture: `TECHNICAL_REFERENCE.md` §2.

## Documentation and metadata

| File | Contents |
|---|---|
| `README.md` | overview, validation status, known issues, installation, quick start |
| `TECHNICAL_REFERENCE.md` | architecture, equations, calibration, validation chapter (§8a), glossary |
| `CHANGELOG.md` | changes, reasons and findings, newest first |
| `MANIFEST.md` | this file |
| `CORE_SENSOR.md` | the CORE sensor as field reference: literature on its error, Emmen analysis, recommendations for the clinics |
| `DATA_SOURCES.md` | weather data, bundled data files, calibration targets, third-party code, licences |
| `THIRD_PARTY_LICENSES.md` | licence and attribution of included third-party code (HEAT-Lim, CC BY 4.0) |
| `CITATION.cff` | citation metadata |
| `LICENSE` | MIT licence of the suite's own code (third-party parts: `THIRD_PARTY_LICENSES.md`) |
| `CHECKSUMS.txt` | SHA-256 of every released file (`sha256sum -c CHECKSUMS.txt`) |
| `requirements.txt` | exact, tested dependency versions (lock file) |
| `pyproject.toml` | project metadata, compatible dependency ranges, pytest settings |
| `package.json`, `package-lock.json` | Node.js dependency (`docx`) for the optional Node renderer of the Word export (`THERMOPOULOS_DOCX_ENGINE=node`, after `npm install`); not needed by default |
| `.gitignore` | keeps outputs, caches and field data out of version control |
| `.github/workflows/tests.yml` | GitHub Actions: fast tests + golden check, then the slow tests |
| `branding/` | logos of the suite and its components (author's own) |
| `diagrams/` | PYROX block diagrams (causal loop and control-engineering notation) |

## Weather

| File | Purpose |
|---|---|
| `Thermopoulos_Data_Engine.py` | fetches forecast/archive weather (Open-Meteo), computes UHI, solar position, globe temperature, MRT, wet-bulb, WBGT, UTCI; writes `Thermopoulos_DataEngine_*.xlsx` |
| `era5_kustcorrectie.py` | ERA5 land-sea correction for hourly air temperature (land cells within 30 km, km of land against the wind, night rule, island term; hot days only); used by the Data Engine for all ERA5 archive data |
| `era5_kustcorrectie_params.json` | frozen parameters of that correction, with checksums of the development script and result file |
| `era5_zoneregels.json` | rules of that correction per climate zone, from the THALASSA test (provisional values) |
| `klimaatzone.py` | climate zone of a location (Köppen–Geiger map plus cold-coast boxes, as THALASSA); shared by the Data Engine and Klimatos |
| `data/koppen_geiger_0p1.tif` | Köppen–Geiger map 1991–2020, 0.1° (Beck et al. 2023, CC BY 4.0) |
| `klimatos_kustcorrectie.py` | land-sea correction for Klimatos: calibrate on 2018–2022, transfer to all years as a table |
| `thermal_env.py` | shared physics and location helpers for the Data Engine and Klimatos (wind profile, Oke UHI, ISO 7726 globe/MRT, solar position, geocoding, location choice) |
| `thermopoulos_loader.py` | reads the Data Engine Excel format for PYROX and HESTIA |

## HESTIA (individual thermophysiology and event risk)

| File | Purpose |
|---|---|
| `hestia_model.py` | engine core: JOS-3 set-up (`maak_jos3`), population generation, Monte Carlo, pacing, post-finish phase, collapse endpoints and their calibrated intercepts, radiation handling (`radiation_series`) |
| `hestia_console.py` | the engine's own interactive console (menus, prompts) |
| `hestia_model_plots.py` | figures of that console |
| `jos3_leeftijd.py` | gradual, fitness- and heat-scaled JOS-3 age effect; replaces three JOS-3 functions in memory; requires pythermalcomfort 4.6.2 |
| `HESTIA_CVR_Module_v2.py` | cardiovascular response (Lloyd et al. 2022): heart rate, CO_reserve |
| `HESTIA_CVR_Console.py` | stand-alone demo of the CVR module |
| `HESTIA_ControlFailure_Module.py` | thermoregulatory control-failure (TCF) dose |
| `run_hestia.py` | event Monte Carlo on a Data Engine file, with report |
| `hestia_plots.py` | population figures for the reports |
| `participant_dose_analysis.py` | per-participant dose build-up over time (optional after a run) |
| `uncertainty.py` | uncertainty band of the headline EHS estimate |
| `individual_engine.py` | one-person wrapper of the same physiology (scenarios, EHS/EHE/EAC criteria) |
| `local_storage.py` | local-only persistence for the personal app |
| `hestia_bridge.py` | adapter for Klimatos and the app (weather to engine input, summaries) |
| `hestia_werk.py` | work mode: a group of outdoor workers over a working day (own time loop on the engine's building blocks; work–rest schedule, occupational limits, WBGT against ISO 7243, PHS check) |
| `hestia_werk_rapport.py` | Word report of the work mode |
| `intercept_estimation.py` | calibration of the collapse-risk intercepts per endpoint (Boston, Dam tot Damloop 2024 with real weather) |
| `intercept_controle_2026-12-07.json` | raw results of the recalibration of 2026-12-07 (wind, WBGT, time zone) |
| `intercept_controle_2026-11-04.json` | raw results of the calibration before the wind/WBGT fixes |
| `intercept_controle_2026-11-01.json` | raw results of the previous calibration (before the HUTAS wettedness change) |
| `intercept_controle_2026-10-31.json` | raw results of the calibration of 31 October |
| `intercept_controle_2026-10-24.json` | raw results of the previous calibration |
| `DtD2024_Amsterdam_hindcast.xlsx` | real hourly weather of 22–23 Sept 2024 (Amsterdam), reference of the Dam tot Damloop calibration |

## Personal runner analysis

| File | Purpose |
|---|---|
| `hestia_loper.py` | analysis for one runner (input, fitness, weather, ensemble, risk measures, signal) |
| `hestia_loper_plots.py` | figures of the personal report (Dutch or English, follows `taal.py`) |
| `hestia_loper_rapport.py` | personal Word report (Dutch or English, follows `taal.py`); research-software status on the first page |
| `run_loper.py` | command line / menu for the runner analysis |
| `loper_invoer_voorbeeld.json` | example input (fictitious runner) |

## Field validation (Thermo Clinic)

| File | Purpose |
|---|---|
| `fit_lezer.py` | reads Garmin/CORE FIT files, keeps an allow-list of fields, anonymises file names |
| `clinic_invoer.py` | reads the clinic participant file |
| `inspanning_uit_fit.py` | turns a FIT export into model input and measurement |
| `hestia_reconstructie.py` | mode B: reconstruction with the measured effort (variants B1/B2/B3) |
| `dynamiek.py` | system identification (gain, dead time, time constants) for model and sensor |
| `aanmelding.py` | sign-up list + FIT files with e-mail addresses in their names -> codelist `deelnemers.xlsx`, `fit_uitvoer/` and a private `PRIVE_koppeltabel.xlsx`; codes per Garmin set (G001) |
| `groep_lopers.py` | a list of known runners (Deelnemers sheet) through a chosen run: own body, pace and fitness (from a test, an earlier FIT run, or estimated); overview Excel/Word, optional per-runner reports |
| `fit_loop.py` | one run from a FIT file recomputed with HESTIA (measured pace, Data Engine weather; variants B3 and B4), with Excel, figure and Word report |
| `clinic_validatie.py` | the validation chain: frozen prediction (mode A), comparison (mode B) |
| `clinic_rapport.py` | Excel, figures and Word report of the validation |
| `criteria.json` | pre-registered measures and acceptance limits |

## PYROX (population groups)

| File | Purpose |
|---|---|
| `pyrox_model.py` | the dynamic heat-strain model (reference implementation) |
| `pyrox_groups.py` | parameters of the 19 population groups |
| `run_pyrox.py` | PYROX on a Data Engine file |
| `pyrox_plots.py` | diagnostic and publication figures |
| `paris2003.py` | Paris August 2003 reference series (shape validation) |
| `toetsplan_pyrox_leeftijdsgradient_2026-11-23.md` | pre-registered test plan: PYROX option B against the age gradient of Paris 2003 |
| `toets_pyrox_leeftijdsgradient.py` | runs that test; writes `toets_pyrox_leeftijdsgradient_resultaat.json` |
| `toets_pyrox_leeftijdsgradient_resultaat.json` | raw result of the test (main test and sensitivity) |
| `verify.py` | reproduces the paper's results |

## Klimatos (climate trends)

| File | Purpose |
|---|---|
| `Klimatos_ClimateShift.py` | climate-shift engine: ERA5 series, windows, trends, event windows, EHS evolution, liveability |
| `klimatos_ehs_worker.py` | picklable worker for the EHS-evolution module |
| `HEATLim.py` | ASU/USYD HEAT-Lim survivability/liveability functions (third-party, CC BY 4.0, see `THIRD_PARTY_LICENSES.md`) |

## Reports

| File | Purpose |
|---|---|
| `generate_event_report.py` | factual HESTIA event report (Dutch or English, follows `taal.py`) |
| `generate_klimatos_report.py` | Klimatos event report |
| `generate_recommendation_report.py` | timing-advice report (proof of concept) |
| `generate_pyrox_report.py` | PYROX population report |
| `report_to_docx.py`, `build_report_docx.js` | Word export of the reports: python-docx by default; `build_report_docx.js` is the optional Node renderer |

## Visual interfaces (Tkinter)

Separate scripts on top of the suite: they only call existing suite functions
and change no calculation. Each opens its own window, in Dutch or English (chosen
on the start screen; see `taal.py`).

| File | Purpose |
|---|---|
| `thermopoulos_ui.py` | start screen: choose one of the five interfaces below (keys 1–5); each opens in its own process. Dutch by default; the British flag switches the start screen and the interfaces opened from it to English (the Dutch flag switches back) |
| `taal.py` | language of the interfaces and of the charts and Word reports made from them: `vt(nl, en)` for texts, `getal()` for decimal comma (NL) or point (EN), dates; set by `--lang en` or the environment variable `THERMOPOULOS_TAAL`, which spawned workers inherit. Display only: the values passed to the suite are the same in both languages |
| `hestia_loper_ui.py` | one runner (or a person at rest): core temperature, CO reserve, WBGT, air temperature, humidity and wind during the run; online weather or a Data Engine file; live recalculation when the start time changes; HEAT-Lim rest mode; Word report of the personal analysis (`hestia_loper_rapport`) |
| `hestia_populatie_ui.py` | event population: progressive Monte Carlo through `run_monte_carlo_adult`, EHS per 1000 with interval, risk bar, when/where/who, ten hottest participants, start-time comparison, Excel export, event report (`generate_event_report` + `report_to_docx`, Dutch or English) |
| `hestia_werk_ui.py` | outdoor workers over a working day (`hestia_werk.py`): work–rest schedule and breaks, core temperature, fluid loss and heart rate of the group against occupational limits, WBGT per hour against ISO 7243, PHS (ISO 7933) check, ten hottest workers, Word report (`hestia_werk_rapport.py`) |
| `pyrox_ui.py` | PYROX: strain per group via `run_pyrox.assess_population`, heatmap, feedback loop, forecast uncertainty, regimes with stability of the equilibrium and the tipping zone, briefing (calendar, margin, after-effect), buckets, tipping-point landscape, Excel, Word report and an A4 briefing (`python-docx`) |
| `ui_gemeen.py` | shared presentation parts for the interfaces (display only, no calculations): input sections labelled required / optional / model setting, result tiles with a one-line interpretation, a provenance line (data source, suite version, status, what the result is not) and a short explanation per tab |
| `klimatos_ui.py` | Klimatos: year-by-year fetch through `build_annual_maxima` with a disk cache (resumable), analysis through `Klimatos_ClimateShift.main()` itself, elapsed/remaining clocks, quick 30-year exploration, EHS evolution on request, and an assessment mode that runs the ERA5 land-sea correction for every year (kept separate from the suite results) |

## Menu and tests

| File | Purpose |
|---|---|
| `start_thermopoulos.py` | main menu for the whole suite (Dutch): HESTIA, PYROX, Klimatos, FIT files, weather, reports |
| `rapportpakket.py` | keeps the report data of every calculation (`*_rapportpakket.pkl`) and makes the report later (menu choice R) |
| `test_aanmelding.py` | sign-up list conversion with invented names/addresses: column recognition, linking, codes, no personal data in outputs, tempo override |
| `test_hindcast_gat.py` | Recent ERA5 gap (~5 days) in a hindcast is filled from the forecast API's recent analyses, without ERA5 land-sea correction; no network |
| `test_era5_kustcorrectie.py` | ERA5 land-sea correction: frozen parameters, same result as the development script on a reference set, hot days only, night rule, island term, cache, failing archive, Data Engine integration, local hour, rules per climate zone; no network |
| `test_tijdzone.py` | Data Engine weather requests in GMT, converted to local time; a hindcast across the end of summer time; no network |
| `test_wbgt_liljegren.py` | natural wet bulb (Liljegren) for WBGT and the 1.5-m wind power law: physical properties and frozen reference values |
| `test_klimatos_kustcorrectie.py` | Klimatos land-sea correction: a known pattern recovered and transferred, fixed heat classes, fallback, humidity, cold coast, cache, the modes uit/scenario/aan of build_annual_maxima; no network |
| `test_klimatos_bron.py` | Klimatos requests one fixed reanalysis source (models=era5_seamless, cell_selection=land) for every year; no network |
| `klimatos_bronnen_test.py` | diagnostic (needs internet): compares the archive default with ERA5, ERA5-Land and ERA5-Seamless per year for seven locations, 2007–2025 |
| `test_hutas_zweet.py` | maximum skin wettedness and dripping sweat as in HUTAS: w_max per acclimatisation, whole-body cap, sweating efficiency, effect in cool, dry and humid heat |
| `test_wandelaars.py` | walkers' population (Four Days Marches type): runners unchanged, sex, age, BMI and VO2max as in the sources |
| `test_hittegewenning.py` | heat acclimation: JOS-3 sweat gain (dry and humid heat), plasma volume in the CVR module, sweat factor independent of acclimation |
| `test_globe_liljegren.py` | globe temperature against the Liljegren et al. (2008) C reference, recomputing older weather files, urban humidity |
| `test_herladen.py` | the suite keeps working when modules are reloaded between runs (Spyder) |
| `test_groep_lopers.py` | group what-if run on synthetic weather, overview and per-runner reports |
| `test_fit_loop.py` | FIT-loop analysis, report packages and a scripted walk through the main menu |
| `run_all_tests.py` | runs every test script with a summary |
| `tests/test_scripts.py` | the same scripts under pytest (slow ones marked `slow`) |
| `tests/test_golden.py`, `tests/golden_dump.py`, `tests/golden_reference.json` | golden-output regression test against the 2026-11-04 calibration version |
| `tests/test_hestia_werk.py` | work mode: schedule, group of workers, limits and a short working day end to end |
| `tests/test_taal.py` | language layer: text and number functions, English texts, the work-mode calculation and a PYROX report identical in Dutch and English |
| `tests/test_pyrox_populatie.py` | PYROX population layer: CV 0 equals the single model, median member, determinism, ordering on Paris 2003, removed groups |
| `suite_smoke_test.py` | end-to-end smoke test |
| `test_koude_huid.py` | cold-skin limit of JOS-3 (off by default, effect in cold, none in heat, clinic variant B4) |
| `test_leefbaarheid_uren.py` | Klimatos liveability: rest floor of the worst-hour Mmax, hours-per-year trend and projection, report section |
| `test_*.py` | regression and feature tests per module (see each file's docstring) |
| `Thermopoulos_SmokeTest.xlsx`, `testdata/` | synthetic weather for the tests |
