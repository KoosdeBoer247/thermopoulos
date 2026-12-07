# Data sources and licences

## Weather data (runtime)

The Thermopoulos Data Engine (`Thermopoulos_Data_Engine.py`), Klimatos
(`Klimatos_ClimateShift.py`) and the HESTIA forecast path fetch weather from
the Open-Meteo APIs (forecast, historical/archive, geocoding, air quality).

- **Weather data by [Open-Meteo.com](https://open-meteo.com)**, offered under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Anyone who shows
  or redistributes data or reports produced with this suite must give the same
  credit with a link to open-meteo.com and the licence, and indicate that the
  data were processed (this suite derives urban temperature, globe temperature,
  MRT, wet-bulb temperature, WBGT and UTCI from them).
- The archive data are the Copernicus **ERA5 / ERA5-Land reanalysis**:
  *contains modified Copernicus Climate Change Service information*. Forecast
  data come from national weather services (for example KNMI, DWD) via
  Open-Meteo; see Open-Meteo's licence page for the source list and terms.
- **ERA5 land-sea correction** (`era5_kustcorrectie.py`, 2026-11-19): for each
  hindcast site the Data Engine also fetches, once, the ERA5 temperatures of
  all cells within 30 km for May–September 2018–2022 (about 2,000 call units,
  kept in a local cache), and for each period the land cells and the ERA5 wind
  direction. The land-sea mask comes from the Python package
  [global-land-mask](https://github.com/toddkarin/global-land-mask) (MIT
  according to its package classifier; the package's licence field is empty),
  built from the NOAA GLOBE 1-km elevation data set. The frozen parameters
  (`era5_kustcorrectie_params.json`) were fitted by the author on KNMI station
  observations (KNMI open data) and ERA5; no observations are included.
- **Klimatos land-sea calibration** (`klimatos_kustcorrectie.py`, 2026-12-07): for
  each Klimatos site, once, the same land-cell data for the five calibration
  seasons 2018–2022 (cached), plus `wind_direction_10m` in the yearly fetch.
- **Free API: non-commercial use only.** Open-Meteo's terms state: "You may
  only use the free API services for non-commercial purposes" (limits: fewer
  than 10,000 calls per day, 5,000 per hour, 600 per minute). Commercial users,
  for example organisers running a paid service, need a paid Open-Meteo plan.
  See <https://open-meteo.com/en/terms> and <https://open-meteo.com/en/licence>.

## Bundled data files

| File | Content | Origin / licence |
|---|---|---|
| `DtD2024_Amsterdam_hindcast.xlsx` | Hourly weather Amsterdam, 22–23 Sept 2024 (Data Engine hindcast), reference weather of the Dam tot Damloop calibration | Open-Meteo (ERA5), CC BY 4.0, processed by the Data Engine |
| `Thermopoulos_SmokeTest.xlsx`, `testdata/Thermopoulos_TestAMS.xlsx` | Synthetic weather for tests | generated, no external data |
| `testdata/era5_kustcorrectie_referentie.csv` | 5 KNMI station locations × 3 hot days: ERA5 hourly values (site and land reference), wind direction and the correction computed by the development script; checks the formula | Open-Meteo (ERA5), CC BY 4.0, processed |
| `era5_kustcorrectie_params.json` | Frozen parameters of the ERA5 land-sea correction | fitted by the author (`buurcel_toets.py`, run of 19-11-2026) |
| `era5_zoneregels.json` | Rules of the ERA5 land-sea correction per climate zone (provisional) | decided by the author from the THALASSA test (run of version 1.14, 7-12-2026) |
| `data/koppen_geiger_0p1.tif` | Köppen–Geiger climate classes 1991–2020 at 0.1°, for the climate zone of a site | Beck, H.E. et al. (2023), *Scientific Data* 10, 724; gloh2o.org/koppen; CC BY 4.0 (the 0.1° version, unchanged; the same file as THALASSA) |
| `paris2003.py` (embedded series) | Paris August 2003: reconstructed daily maximum temperature, Météo-France station values for night minima, national excess mortality | Fouillet et al. (2006) and the sources cited in the file; used only for the PYROX shape check |
| `intercept_controle_2026-10-24.json` | Raw results of the current endpoint calibration | produced by `intercept_estimation.py` |
| `criteria.json` | Pre-registered acceptance limits of the Thermo Clinic validation | author |
| `loper_invoer_voorbeeld.json` | Example input of the personal runner analysis (fictitious runner) | author |

## Calibration targets (published or provided)

| Endpoint | Target | Source |
|---|---|---|
| EHS (`ehs`) | 4.5 per 10,000 starters | Breslow RG et al. (2021) Med Sci Sports Exerc 53(9):1818–1825 (3.7 per 10,000 pooled 2015–2019; 4.5 is the author's choice for a warm edition) |
| Hospital admission (`hospitalisation`) | 50 per 35,000 | Dam tot Damloop 2024: data provided by GHOR Noord-Holland Noord and Le Champion |
| First-aid contact (`first_aid`) | 150 per 35,000 | Dam tot Damloop 2024: data provided by GHOR Noord-Holland Noord and Le Champion (estimate) |
| Collapse on standing after the finish (EAC) | 1.5 per 1000 | Naidoo D et al. (2022) J Sports Med Phys Fitness 62(11):1519–1525 |

## Third-party code

| File | Origin | Licence |
|---|---|---|
| `HEATLim.py` | ASU/USYD HEAT-Lim by Gisel Guzman-Echavarria, Jennifer Vanos et al., Zenodo doi:10.5281/zenodo.15642387 (v2); scientific basis Vanos et al. (2023) Nature Communications 14, doi:10.1038/s41467-023-43121-5 | **CC BY 4.0** (not MIT); attribution and changes in `THIRD_PARTY_LICENSES.md` |

Runtime dependencies (pythermalcomfort MIT, pvlib BSD-3, numpy/pandas/scipy
BSD, matplotlib PSF-based, docx for Node MIT) are installed separately and not
redistributed.

## Field data

Thermo Clinic recordings (Garmin watch, CORE sensor, weighing) are **not**
included. They stay with the clinic and the author. The documentation reports
group-level results only.
