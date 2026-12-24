# -*- coding: utf-8 -*-
"""
Thermopoulos.Meteodata v3.2 - Extended Historical Data Engine
==============================================================

Standalone console-executable meteorological data acquisition and processing
engine for the Thermopoulos heat-stress modeling suite.

NEW in v3.2 (2026-11-19):
- ERA5 land-sea correction (era5_kustcorrectie.py) on all ERA5 archive data
  (hindcast and custom historical period), replacing the provisional 3 C
  coastal correction and the question whether the site is coastal. Fitted on
  26 KNMI stations; corrects hot days (fading out between 24 and 20 C since
  2026-11-27); not yet tested outside the
  Netherlands. New columns T_air_era5 (uncorrected) and
  coastal_correction_reason. Needs the package global-land-mask; without it
  nothing is corrected and a warning is printed.

NEW in v3.1:
- wind_speed_unit="ms" added explicitly to all Open-Meteo API requests.
  Open-Meteo default is km/h; without this parameter wind_10m would be
  stored in km/h in the Excel output while all downstream calculations
  (wind_speed_at_height, globe temperature, MRT, JOS-3, UTCI) assume m/s.
  This fix affects fetch_hourly_forecast() and fetch_historical_data().
  Verified against Open-Meteo API documentation (Settings section,
  default wind speed unit = km/h). March 2026.

NEW in v3.0:
- Automatic 14-day hindcast (historical data before forecast)
- Optional custom historical period selection
- Multi-sheet Excel export (Forecast / Hindcast / Custom Historical)
- Unified processing pipeline for all data types
- Enhanced data validation and error handling

Features from v2.2:
- Interactive city selection
- Hourly meteorological data from Open-Meteo
- Urban Heat Island (UHI) correction (Pre-radiation calculation)
- Mean Radiant Temperature (MRT) via ISO 7726 (HESTIA-consistent)
- UTCI & WBGT calculations
- Vectorized performance for high-speed processing

UTCI CALCULATION NOTES:
- UTCI is calculated using the pythermalcomfort library
- Valid input ranges per UTCI standard:
  * Temperature: -50 to +50°C
  * Wind speed: 0.5 to 17 m/s (1.8 to 61.2 km/h)
  * Relative humidity: 5 to 100%
- Wind values outside this range are automatically clipped
- Column 'UTCI_valid' flags hours inside ALL applicability limits, including
  water-vapour pressure <= 50 hPa (NOT wind alone -- see README issue 30)
- Column 'UTCI_extrap' holds UTCI with limit_inputs=False: defined everywhere,
  but extrapolated beyond the polynomial's validated range
- UTCI values for clipped wind should be interpreted with caution
- For high wind conditions (>17 m/s), UTCI represents extrapolated estimates

Author: Koos de Boer 25-01-2026
v3.1:  wind_speed_unit fix — March 2026
v3.2:  ERA5 land-sea correction — 19-11-2026
"""

import os
import sys
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import logging

import numpy as np
import pandas as pd
import pvlib

# OPTIONAL. TimezoneFinder is not used anywhere in this module -- the
# timezone comes from the geocoding API response -- and is only genuinely
# needed by hestia_model.py, which is not part of the Streamlit apps. It is
# imported defensively because on Python 3.14 timezonefinder ships no
# prebuilt wheel and has to compile from source, which stalls the deploy
# build indefinitely. Keeping the name bound preserves the suite's import
# surface for anything that expects it.
try:
    from timezonefinder import TimezoneFinder
except ImportError:  # pragma: no cover - environment-dependent
    TimezoneFinder = None

# Pythermalcomfort imports
from pythermalcomfort.models import wbgt, utci

# Import wet bulb temperature handling different library versions
try:
    from pythermalcomfort.models import wet_bulb_temperature
    WET_BULB_FUNC = 'models'
except ImportError:
    try:
        from pythermalcomfort.utilities import wet_bulb_tmp as wet_bulb_temperature
        WET_BULB_FUNC = 'utilities'
    except ImportError:
        raise ImportError("Could not import wet bulb temperature function.")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =============================================================================
# ERA5 land-sea correction
# =============================================================================
# [2026-11-19, author's decision] The provisional coastal correction (a fixed
# 3 C peak scaled with solar elevation, validated on one station and one day,
# switched on by a distance check and the KUSTLOCATIE question) is replaced
# by the ERA5 land-sea correction of era5_kustcorrectie.py, fitted on 26 KNMI
# stations (May-September 2018-2022). It is applied to every ERA5 archive
# dataset and decides per site and per hour itself: land cells within 30 km,
# km of land against the wind, a night rule for the coast and an island term.
# Hot days (daily maximum of the land reference >= 24 C) are corrected in
# full; since 2026-11-27 the correction fades out linearly to 0 at 20 C.
# [2026-12-07] Outside the Netherlands the rule of the climate zone from the
# THALASSA test applies (klimaatzone.py, era5_zoneregels.json): Gematigd
# unchanged; Subtropen, Mediterraan, Droog no correction at night; Tropen a
# shifted land reference; cold coasts no correction and a warning. HESTIA and
# PYROX get this through process_weather_data. See era5_kustcorrectie.py and
# Known issue 14 in the README.
import era5_kustcorrectie

# =============================================================================
# Terrain roughness: settings and helper function
# =============================================================================
# [fix v3.1] Previously inferred purely from `city.get("population") > 0`
# (0.8 "urban" vs. 0.1 "rural") -- which for a named place is almost always
# true regardless of what the actual course/site looks like (e.g. an open
# beachfront road in a town with population data still got 0.8). Replaced
# by an explicit choice from a small set of common terrain categories,
# following the standard Davenport/Wieringa roughness-length classification.
# z0 values in metres.
ROUGHNESS_Z0_TERRAIN = {
    "1": ("Open water / zee",                              0.0002),
    "2": ("Open kust, strand, kort gras (weinig obstakels)", 0.03),
    "3": ("Open agrarisch terrein, verspreide obstakels",    0.1),
    "4": ("Parkland / verspreide bebouwing, bomen",          0.3),
    "5": ("Voorstedelijk (lage bebouwing, tuinen, bomen)",   0.8),
    # [2026-09] Was 1.5 -- identical to the 1.5m runner-height target used
    # throughout this suite, which made wind_speed_at_height() divide by
    # ln(1.5/1.5)=ln(1)=0 and silently return exactly 0 m/s wind for this
    # choice (now also guarded against directly in wind_speed_at_height,
    # but the value itself no longer sits on that boundary either).
    # 1.2 m stays within the Davenport/Wieringa dense-urban range while
    # keeping clear of the 1.5m target.
    "6": ("Stedelijk / binnenstad (hoge, dichte bebouwing)", 1.2),
}

# [fix v3.1] Previously a module-level global set as a side effect inside
# fetch_historical_data() and read back inside process_weather_data(). That
# meant whichever dataset was fetched *last* (hindcast, then optionally
# custom-historical) silently determined the coastal-correction status used
# when *every* dataset -- including the forecast, processed first in
# Step 5 -- was processed. Replaced by an explicit (df, coastal_active)
# return value from each fetch_* function, threaded through main() and
# passed directly into process_weather_data(). No shared state anymore.

def _haversine_km(lat1, lon1, lat2, lon2):
    """Distance in km between two coordinates (spherical-earth approximation)."""
    r = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))

# =============================================================================
# Geocoding & API
# =============================================================================


def _lokaliseer(index: pd.DatetimeIndex, tz: str) -> pd.DatetimeIndex:
    """Local wall-clock times from Open-Meteo -> tz-aware index.

    [fix 2026-10-12] At the end of daylight saving time (last Sunday of
    October) the hour 02:00 occurs twice. Open-Meteo returns it only once,
    so ambiguous='infer' fails with "Cannot infer dst time ... as there are
    no repeated times" (seen for a forecast window containing 2026-10-25).
    Then fall back to ambiguous=True (summer time), the same choice as
    individual_engine.py; the series has a one-hour gap there, which the
    downstream interpolation handles. Spring-forward hours are shifted as
    before.
    """
    try:
        return index.tz_localize(tz, nonexistent="shift_forward", ambiguous="infer")
    except Exception:
        return index.tz_localize(tz, nonexistent="shift_forward", ambiguous=True)

def _utc_naar_lokaal(index: pd.DatetimeIndex, tz: str) -> pd.DatetimeIndex:
    """[2026-12-07] Open-Meteo times requested in GMT -> tz-aware local index.

    With timezone=<zone> Open-Meteo uses ONE fixed UTC offset for the whole
    answer: the offset in force on the day of the request; daylight-saving
    changes inside the requested range are ignored (Open-Meteo API docs:
    "Daylight saving time (DST) changes within the requested range are
    ignored"). Reading those times as local wall-clock time (_lokaliseer) put
    a summer hindcast requested in winter one hour early, so results depended
    on the date of the run. Found in an independent review. All Data Engine
    requests now ask for GMT and convert here, as Klimatos already did; the
    autumn hour that occurs twice is then simply present twice, and the
    result no longer depends on the request date."""
    if index.tz is None:
        index = index.tz_localize("UTC")
    return index.tz_convert(tz)


# [2026-10-25] Shared physics and location helpers now live in thermal_env.py
# (one implementation for the Data Engine and Klimatos).
from thermal_env import (utci_geldigheid, utci_reden,
                         geocode_city_candidates, select_city, calculate_solar_parameters,
                         wind_speed_at_height, calculate_uhi_oke, _calculate_globe_scalar,
                         _calculate_mrt_scalar, calculate_globe_vectorized, calculate_mrt_vectorized,
                         GLOBE_MODEL, natuurlijke_natte_bol)



HOURLY_VARS = ["temperature_2m", "relative_humidity_2m", "surface_pressure",
               "wind_speed_10m", "shortwave_radiation", "cloud_cover"]
OPEN_METEO_KOLOMMEN = {
    "temperature_2m": "T_air_rural",
    "relative_humidity_2m": "RH",
    "surface_pressure": "pressure",
    "wind_speed_10m": "wind_10m",
    "shortwave_radiation": "solar_radiation",
    "cloud_cover": "cloud_cover",
}
# [2026-11-12] ERA5 (archive, models=era5_seamless) runs about 5 days behind
# real time: the most recent days come back as null. Any gap that starts
# within RECENT_GAP_DAYS of today is filled from the forecast API's recent
# analyses (past_days), i.e. the same model chain as the forecast itself
# (HARMONIE via knmi_seamless where available). Open-Meteo allows past_days
# up to 92.
RECENT_GAP_DAYS = 10
MAX_PAST_DAYS = 92


def _forecast_request(params: dict) -> dict:
    """GET on the Open-Meteo forecast API: knmi_seamless first, Open-Meteo's
    default model on the documented 'no data for this location' 400 reply
    (see the comment in fetch_hourly_forecast). Returns the JSON."""
    url = "https://api.open-meteo.com/v1/forecast"
    response = requests.get(url, params={**params, "models": "knmi_seamless"}, timeout=30)
    if response.status_code == 400:
        try:
            body = response.json()
        except ValueError:
            body = {}
        if body.get("error"):
            logger.warning(f"KNMI model unavailable for this location "
                           f"({body.get('reason', 'no data')}) -- "
                           f"falling back to Open-Meteo's default model.")
            response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def fill_recent_gap(df: pd.DataFrame, lat: float, lon: float, tz: str) -> pd.DataFrame:
    """Fill the hours that ERA5 does not have yet (the last ~5 days) with the
    forecast API's recent analyses. Only hours where T_air_rural is missing
    AND that lie within RECENT_GAP_DAYS of today are filled; older gaps are
    left as they are. Filled rows get from_forecast_api = True, so that the
    ERA5 coastal correction is not applied to them. Columns and units are the
    same as the archive's."""
    if "from_forecast_api" not in df.columns:
        df["from_forecast_api"] = False
    if "T_air_rural" not in df.columns or len(df) == 0:
        return df
    leeg = df["T_air_rural"].isna()
    if not leeg.any():
        return df
    nu = pd.Timestamp.now(tz=df.index.tz) if df.index.tz is not None else pd.Timestamp.now()
    recent = leeg & (df.index >= nu - pd.Timedelta(days=RECENT_GAP_DAYS))
    if not recent.any():
        return df
    eerste = df.index[recent][0]
    past = int(min(MAX_PAST_DAYS, (nu.normalize() - eerste.normalize()).days + 1))
    params = {"latitude": lat, "longitude": lon, "past_days": past, "forecast_days": 1,
              "hourly": HOURLY_VARS, "timezone": "GMT", "wind_speed_unit": "ms"}   # [2026-12-07]
    def _haal(extra):
        data = _forecast_request(params)["hourly"] if extra is None else None
        if extra is not None:   # second try: Open-Meteo's own model choice
            r = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=30)
            r.raise_for_status()
            data = r.json()["hourly"]
        fc = pd.DataFrame(data)
        fc["time"] = pd.to_datetime(fc["time"])
        fc = fc.set_index("time").rename(columns=OPEN_METEO_KOLOMMEN)
        fc.index = _utc_naar_lokaal(fc.index, tz)
        return fc[~fc.index.duplicated()].reindex(df.index[recent])

    try:
        fc = _haal(None)
        # knmi_seamless may not keep every past hour; then the default model fills the rest
        if fc["T_air_rural"].isna().any():
            try:
                fc = fc.combine_first(_haal("default"))
            except (requests.RequestException, KeyError, ValueError):
                pass
    except (requests.RequestException, KeyError, ValueError) as e:
        logger.warning(f"Recent ERA5 gap ({int(recent.sum())} h) could not be filled "
                       f"from the forecast API: {e}")
        return df
    gevuld = fc["T_air_rural"].notna()
    if gevuld.any():
        rijen = fc.index[gevuld]
        for kol in OPEN_METEO_KOLOMMEN.values():
            if kol in df.columns and kol in fc.columns:
                df.loc[rijen, kol] = fc.loc[rijen, kol].values
        df.loc[rijen, "from_forecast_api"] = True
    over = int(recent.sum() - gevuld.sum())
    logger.warning(f"ERA5 is not yet available for the last {int(recent.sum())} h "
                   f"(from {eerste:%Y-%m-%d %H:%M}); {int(gevuld.sum())} h filled from the "
                   f"forecast API's recent analyses" + (f", {over} h still missing" if over else "") + ".")
    print(f"  Note: {int(gevuld.sum())} recent hours (ERA5 not yet available) taken from the "
          f"forecast model's analyses" + (f"; {over} h still missing" if over else "") + ".")
    return df


def fetch_hourly_forecast(lat: float, lon: float, tz: str, days: int = 7) -> pd.DataFrame:
    """
    Fetch hourly weather forecast from Open-Meteo API.
    
    Parameters
    ----------
    lat : float
        Latitude
    lon : float
        Longitude
    tz : str
        Timezone string (e.g., 'Europe/Amsterdam')
    days : int
        Number of forecast days (default: 7, max: 16)
    
    Returns
    -------
    pd.DataFrame
        Hourly forecast data with timezone-aware index
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat, 
        "longitude": lon, 
        "forecast_days": days,
        "hourly": ["temperature_2m", "relative_humidity_2m", "surface_pressure",
                   "wind_speed_10m", "shortwave_radiation", "cloud_cover"],
        "timezone": "GMT",        # [2026-12-07] see _utc_naar_lokaal
        "wind_speed_unit": "ms",  # explicit: Open-Meteo default is km/h; all
                                  # downstream code (wind_speed_at_height, globe,
                                  # MRT, JOS-3, UTCI) expects m/s. (v3.1 fix)
    }
    # [fix, 2026-08-26] Explicit model selection rather than Open-Meteo's
    # undocumented automatic "Best Match" -- see get_weather_forecast() in
    # hestia_model.py for the full rationale AND for why this is not simply
    # a fixed params["models"]="knmi_seamless": KNMI's HARMONIE AROME only
    # covers the Netherlands/Belgium and a wider Central/Northern-Europe
    # inset. A request for a city outside that area is not silently handled
    # by Open-Meteo -- confirmed via a real, documented GitHub issue
    # (open-meteo/open-meteo#1364) that an out-of-domain model request
    # returns HTTP 400 with {"error": true, "reason": "No data is available
    # for this location"}. Tries knmi_seamless first and falls back to
    # Open-Meteo's own default (no models parameter) specifically on that
    # documented error shape, rather than hard-coding a geographic boundary
    # that could drift out of sync with Open-Meteo's actual coverage.

    try:
        data = _forecast_request(params)["hourly"]
    except requests.RequestException as e:
        logger.error(f"Weather forecast API failed: {e}")
        raise

    df = pd.DataFrame(data)
    df["time"] = pd.to_datetime(df["time"])
    df.set_index("time", inplace=True)
    
    df.index = _utc_naar_lokaal(df.index, tz)    # [2026-12-07]

    df.rename(columns={
        "temperature_2m": "T_air_rural",
        "relative_humidity_2m": "RH",
        "surface_pressure": "pressure",
        "wind_speed_10m": "wind_10m",
        "shortwave_radiation": "solar_radiation",
        "cloud_cover": "cloud_cover"
    }, inplace=True)

    # [fix v3.1] Forecast uses Open-Meteo's best-match high-resolution model
    # (not era5_seamless), which doesn't have ERA5's land/sea grid-dilution
    # problem, so coastal_active is always False here: the ERA5 land-sea
    # correction (era5_kustcorrectie.py) is fitted on ERA5 only. Returned explicitly
    # per dataset instead of being inherited from whatever a *different*
    # fetch call (hindcast/custom-historical) last set on a shared global.
    coastal_active = False

    return df, coastal_active

def fetch_historical_data(lat: float, lon: float, tz: str, 
                         start_date: str, end_date: str) -> pd.DataFrame:
    """
    Fetch hourly historical weather data from Open-Meteo Archive API.
    
    Parameters
    ----------
    lat : float
        Latitude
    lon : float
        Longitude
    tz : str
        Timezone string
    start_date : str
        Start date in 'YYYY-MM-DD' format
    end_date : str
        End date in 'YYYY-MM-DD' format
    
    Returns
    -------
    tuple of (pd.DataFrame, bool)
        Hourly historical data with timezone-aware index, and the
        coastal_active flag: always True here, meaning "ERA5 archive data,
        offer it to the ERA5 land-sea correction in process_weather_data"
        (era5_kustcorrectie.py decides per hour). Specific to *this*
        dataset only.
    """
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        # [2026-12-07] requested in GMT, one UTC day extra on each side, then
        # converted to local time and trimmed to the local dates asked for
        "start_date": (pd.Timestamp(start_date) - pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
        "end_date": (pd.Timestamp(end_date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
        "hourly": ["temperature_2m", "relative_humidity_2m", "surface_pressure",
                   "wind_speed_10m", "shortwave_radiation", "cloud_cover"],
        "timezone": "GMT",        # [2026-12-07] see _utc_naar_lokaal
        "wind_speed_unit": "ms",  # explicit: Open-Meteo default is km/h; all
                                  # downstream code (wind_speed_at_height, globe,
                                  # MRT, JOS-3, UTCI) expects m/s. (v3.1 fix)
        # [2026-11-06] Note: without 'models' the archive no longer serves
        # plain ERA5 but Open-Meteo's "Best Match", which up to 2016 equals
        # era5_seamless and from 2017 switches to a finer source (see
        # Klimatos_ClimateShift.ARCHIVE_MODEL and klimatos_bronnen_test.py).
        # Fixing era5_seamless here keeps every year on one source.
        # [fix] Without an explicit 'models' parameter, this endpoint used
        # plain ERA5 (0.25° / ~25 km) -- too coarse for narrow coastal strips
        # (e.g. Woods Hole/Falmouth), where a grid cell falls largely over
        # open water and temperature/WBGT come out systematically too low/
        # damped as a result (the sea warms up much more slowly than land).
        # era5_seamless combines ERA5-Land (0.1° / ~9-11 km) for temperature/
        # humidity with plain ERA5 for wind/solar radiation (which aren't
        # available at finer resolution) -- best resolution where possible,
        # with no gaps in the required variables. Available from 1950
        # onward, so also suitable for the Falmouth hindcasts (1997, 2003).
        "models": "era5_seamless",
        # [fix] Was already the default, now set explicitly so it's visible
        # in the code and can't silently change with a future Open-Meteo
        # update.
        "cell_selection": "land",
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        response_json = response.json()
        data = response_json["hourly"]
    except requests.RequestException as e:
        logger.error(f"Historical weather API failed: {e}")
        raise

    # [2026-11-19] Every ERA5 archive dataset is offered to the ERA5 land-sea
    # correction (era5_kustcorrectie.py); the correction itself decides per
    # site and hour whether anything changes. The former distance check
    # (grid cell vs. requested location) is no longer used for this.
    coastal_active = True

    df = pd.DataFrame(data)
    df["time"] = pd.to_datetime(df["time"])
    df.set_index("time", inplace=True)
    
    df.index = _utc_naar_lokaal(df.index, tz)    # [2026-12-07]
    dag = df.index.normalize().tz_localize(None)
    df = df[(dag >= pd.Timestamp(start_date)) & (dag <= pd.Timestamp(end_date))]

    df.rename(columns={
        "temperature_2m": "T_air_rural",
        "relative_humidity_2m": "RH",
        "surface_pressure": "pressure",
        "wind_speed_10m": "wind_10m",
        "shortwave_radiation": "solar_radiation",
        "cloud_cover": "cloud_cover"
    }, inplace=True)

    # [2026-11-12] ERA5 is ~5 days behind: fill a recent gap from the
    # forecast API (see fill_recent_gap). Rows filled that way are marked
    # from_forecast_api and are left out of the coastal correction.
    df = fill_recent_gap(df, lat, lon, tz)

    return df, coastal_active

def validate_weather_data(df: pd.DataFrame, data_type: str = "weather") -> pd.DataFrame:
    """
    Validate weather data for physical plausibility and missing values.
    
    Parameters
    ----------
    df : pd.DataFrame
        Weather data to validate
    data_type : str
        Description for logging (e.g., 'forecast', 'historical')
    
    Returns
    -------
    pd.DataFrame
        Validated data (may have warnings logged)
    """
    # Check for missing values
    missing_pct = df.isnull().sum() / len(df) * 100
    if (missing_pct > 0).any():
        logger.warning(f"{data_type.capitalize()} data has missing values:")
        for col in missing_pct[missing_pct > 0].index:
            logger.warning(f"  {col}: {missing_pct[col]:.1f}% missing")
    
    # Temperature bounds
    if 'T_air_rural' in df.columns:
        temp_out_of_bounds = (df['T_air_rural'] < -90) | (df['T_air_rural'] > 60)
        if temp_out_of_bounds.any():
            logger.error(f"{data_type.capitalize()}: {temp_out_of_bounds.sum()} temperature values out of physical bounds (-90 to 60°C)")
    
    # Humidity bounds
    if 'RH' in df.columns:
        rh_out_of_bounds = (df['RH'] < 0) | (df['RH'] > 100)
        if rh_out_of_bounds.any():
            logger.warning(f"{data_type.capitalize()}: {rh_out_of_bounds.sum()} RH values out of bounds (0-100%)")
            df.loc[df['RH'] < 0, 'RH'] = 0
            df.loc[df['RH'] > 100, 'RH'] = 100
    
    # Wind bounds
    if 'wind_10m' in df.columns:
        wind_extreme = df['wind_10m'] > 50  # > 180 km/h
        if wind_extreme.any():
            logger.warning(f"{data_type.capitalize()}: {wind_extreme.sum()} extreme wind values (>50 m/s)")
    
    return df

# =============================================================================
# Solar & Wind Physics
# =============================================================================



def dew_point_from_rh(t_air, rh):
    """
    Dew point via the standard Magnus formula.

    Parameters
    ----------
    t_air : array-like
        Air temperature [°C]
    rh : array-like
        Relative humidity [%]

    Returns
    -------
    array-like
        Dew point [°C]

    Notes
    -----
    Used by the ERA5 land-sea correction (see process_weather_data): the dew
    point represents the absolute moisture content and stays unchanged when
    T_air is corrected -- only the RH derived from it changes. Magnus
    constants (a=17.62, b=243.12) are the common, widely used set for
    temperatures between 0-60°C; not validated for extreme cold, which is
    not an issue here since this correction is only relevant for heat cases.
    """
    a, b = 17.62, 243.12
    gamma = (a * t_air) / (b + t_air) + np.log(np.clip(rh, 1e-6, 100.0) / 100.0)
    return (b * gamma) / (a - gamma)

def rh_from_dew_point(t_air, dew_point):
    """
    Recompute relative humidity from dew point and (new) T_air, inverse of
    dew_point_from_rh, same Magnus constants.
    """
    a, b = 17.62, 243.12
    numerator = np.exp((a * dew_point) / (b + dew_point))
    denominator = np.exp((a * t_air) / (b + t_air))
    return np.clip(100.0 * numerator / denominator, 0.0, 100.0)


# =============================================================================
# Thermal Physics (Vectorized Wrappers)
# =============================================================================



# Create vectorized versions for DataFrame application

# =============================================================================
# Unified Processing Pipeline
# =============================================================================

def process_weather_data(df: pd.DataFrame, city: Dict, lat: float, lon: float, tz: str,
                          coastal_active: bool, roughness_z0: float) -> pd.DataFrame:
    """
    Complete processing pipeline for weather data (forecast or historical).
    
    Parameters
    ----------
    df : pd.DataFrame
        Raw weather data from API
    city : dict
        City metadata (must contain 'population' key)
    lat : float
        Latitude
    lon : float
        Longitude
    tz : str
        Timezone string
    coastal_active : bool
        Whether `df` is ERA5 archive data that is offered to the ERA5
        land-sea correction (era5_kustcorrectie.py). Comes directly from the
        fetch_* call that produced `df` -- never shared across datasets.
        [fix v3.1; meaning since 2026-11-19]
    roughness_z0 : float
        Terrain roughness length (m) used for the 10m->1.5m wind-speed
        profile. User-selected per run from a fixed set of terrain
        categories (see ROUGHNESS_Z0_TERRAIN) -- no longer inferred from
        population. [fix v3.1]
    
    Returns
    -------
    pd.DataFrame
        Fully processed data with all thermal indices
    """
    # 0. ERA5 land-sea correction [2026-11-19]
    # Replaces the provisional 3 C coastal correction. Applied to ERA5 archive
    # data only (coastal_active comes from the fetch_* call), before the solar
    # step and before UHI, so UHI is still added on top of the corrected
    # T_air_rural. Hours filled from the forecast API (from_forecast_api) are
    # left alone: the correction is fitted on ERA5. The dew point stays fixed
    # (no new moisture measurement) and RH is recomputed from it. The ERA5
    # value is kept in T_air_era5, the correction in coastal_correction_degrees,
    # and coastal_correction_reason says per hour why it was or was not applied.
    df["T_air_era5"] = df["T_air_rural"]
    df["coastal_correction_applied"] = False
    df["coastal_correction_degrees"] = 0.0
    df["coastal_correction_reason"] = "not ERA5" if not coastal_active else ""
    if coastal_active:
        overslaan = (df["from_forecast_api"].fillna(False).astype(bool)
                     if "from_forecast_api" in df.columns else None)
        corr, info = era5_kustcorrectie.corrigeer_dataframe(df, lat, lon, overslaan=overslaan)
        print(f"  {info['melding']}")
        logger.info(info["melding"])
        if isinstance(info.get("reden"), pd.Series):
            df["coastal_correction_reason"] = info["reden"].values
        else:
            df["coastal_correction_reason"] = "not applied"
        if info.get("toegepast"):
            dew_point = dew_point_from_rh(df["T_air_rural"].values, df["RH"].values)
            df["T_air_rural"] = df["T_air_rural"] + corr.values
            df["RH"] = rh_from_dew_point(df["T_air_rural"].values, dew_point)
            df["coastal_correction_degrees"] = corr.values
            df["coastal_correction_applied"] = df["coastal_correction_reason"].eq("applied").values

    # 1. Solar calculations
    df = calculate_solar_parameters(df, lat, lon, tz)

    # 2. UHI & Urban Temperature
    # [fix v3.1] UHI still follows population (that part was fine -- Oke's
    # UHI relationship is genuinely population-driven). Roughness no longer
    # is: it now comes from the explicit roughness_z0 parameter (terrain
    # chosen by the user, see ROUGHNESS_Z0_TERRAIN/select_terrain_roughness),
    # since "does this place have a population field > 0" said nothing
    # about whether the actual course/site is open coast, farmland, or a
    # built-up area.
    pop = city.get("population", 0)
    if pop and pop > 0:
        logger.info(f"Applying UHI for population: {pop:,}")
        df["UHI_delta"] = calculate_uhi_oke(pop, df.index)
        df["T_air_urban"] = df["T_air_rural"] + df["UHI_delta"]
        # [fix 2026-09] RH must drop when UHI raises the temperature at
        # constant absolute moisture -- exactly the same physics the
        # coastal correction just above already applies (dew point
        # preserved, RH recalculated at the new temperature), but this
        # step never had the equivalent treatment: T_air_urban was raised
        # while RH stayed at its rural value unchanged, silently feeding
        # an unadjusted (too-high) RH into every downstream urban
        # wet-bulb/WBGT/UTCI calculation. Real, reproduced case: an
        # unadjusted urban RH means "warmer AND equally as humid as the
        # surrounding rural air", which is not what a warmer city with the
        # same absolute moisture content actually is.
        dew_point_rural = dew_point_from_rh(df["T_air_rural"].values, df["RH"].values)
        df["RH_urban"] = rh_from_dew_point(df["T_air_urban"].values, dew_point_rural)
    else:
        logger.info("No population data - assuming rural conditions")
        df["UHI_delta"] = 0.0
        df["T_air_urban"] = df["T_air_rural"]
        df["RH_urban"] = df["RH"]
    
    # 3. Wind at height (1.5m) using correct roughness
    df["wind_1.5m"] = wind_speed_at_height(
        df["wind_10m"].values, 10.0, 1.5, z0=roughness_z0
    )
    
    # 4. Globe & MRT (Vectorized)
    logger.info("Calculating radiation balance (Globe/MRT)...")
    df["T_globe"] = calculate_globe_vectorized(
        df["T_air_urban"].values,
        df["solar_radiation"].values,
        df["wind_1.5m"].values,
        df["solar_elevation"].values,
        df["pressure"].values,
        df["cloud_cover"].values,
        1,
        rh=df["RH_urban"].values,      # [2026-10-31] sky emissivity (Liljegren globe)
    )
    
    df["MRT"] = calculate_mrt_vectorized(
        df["T_globe"].values,
        df["T_air_urban"].values,
        df["wind_1.5m"].values,
        df["solar_radiation"].values,
        df["solar_elevation"].values
    )
    
    # 5. Wet Bulb
    logger.info("Calculating Wet Bulb temperature...")
    if WET_BULB_FUNC == 'models':
        df["T_wetbulb"] = wet_bulb_temperature(
            tdb=df["T_air_urban"].values,
            rh=df["RH_urban"].values,
            pressure=df["pressure"].values
        )
    else:
        logger.warning("Using pressure-independent wet bulb - reduced accuracy")
        df["T_wetbulb"] = wet_bulb_temperature(
            tdb=df["T_air_urban"].values,
            rh=df["RH_urban"].values
        )
    
    # 6. WBGT [2026-12-07] with the NATURAL wet bulb (Liljegren et al. 2008,
    # thermal_env.natuurlijke_natte_bol), as ISO 7243 defines it; T_wetbulb
    # above stays the psychrometric wet bulb (reported as wet-bulb temperature).
    # Until 2026-12-06 the psychrometric wet bulb went into WBGT, too low in sun.
    logger.info("Calculating WBGT...")
    df["T_wetbulb_natural"] = natuurlijke_natte_bol(
        df["T_air_urban"].values, df["RH_urban"].values, df["pressure"].values,
        df["wind_1.5m"].values, df["solar_radiation"].values, df["solar_elevation"].values)
    df["WBGT"] = (0.7 * df["T_wetbulb_natural"] + 0.2 * df["T_globe"]
                  + 0.1 * df["T_air_urban"])
    
    # 7. UTCI (with input validation for pythermalcomfort limits)
    logger.info("Calculating UTCI...")
    
    # UTCI valid ranges (per pythermalcomfort library):
    # - Temperature: -50 to +50°C
    # - Wind speed: 0.5 to 17 m/s
    # - Relative humidity: 5 to 100%
    
    # Store original wind values
    wind_original = df["wind_10m"].values.copy()
    
    # Clip wind to UTCI valid range
    wind_clipped = np.clip(wind_original, 0.5, 17.0)
    
    # Track which values were clipped
    wind_clipped_low = (wind_original < 0.5).sum()
    wind_clipped_high = (wind_original > 17.0).sum()
    
    if wind_clipped_low > 0 or wind_clipped_high > 0:
        logger.warning(f"UTCI wind limits applied: {wind_clipped_low} values clipped to 0.5 m/s, "
                      f"{wind_clipped_high} values clipped to 17 m/s")
        logger.warning(f"Original wind range: {wind_original.min():.1f} - {wind_original.max():.1f} m/s")
    
    # Calculate UTCI with clipped wind values
    utci_res = utci(
        tdb=df["T_air_urban"].values,
        tr=df["MRT"].values,
        v=wind_clipped,  # Use clipped wind values
        rh=df["RH_urban"].values
    )
    df["UTCI"] = utci_res.utci if hasattr(utci_res, 'utci') else utci_res

    # [2026-12-24, README issue 30] The flag used to cover WIND ALONE, and the
    # comment above still lists only temperature, wind and humidity. UTCI is
    # also undefined above 50 hPa water-vapour pressure (33 degC at RH 100 %,
    # 35 degC at RH 89 %), where pythermalcomfort returns NaN without raising.
    # Those are precisely the hot, humid hours a warming-climate warning is
    # about. The flag now follows every limit, read from the library's own
    # answer, and UTCI_extrap carries an explicitly extrapolated series so a
    # consumer can choose between a gap and a labelled extrapolation instead
    # of losing the hours without noticing.
    geldig = utci_geldigheid(df["T_air_urban"].values, df["MRT"].values,
                             wind_original, df["RH_urban"].values,
                             utci_standaard=df["UTCI"].values)
    df["UTCI_valid"] = geldig["geldig"]
    df["UTCI_vapour_pressure_hPa"] = geldig["pa_hpa"]
    utci_extr = utci(tdb=df["T_air_urban"].values, tr=df["MRT"].values,
                     v=wind_clipped, rh=df["RH_urban"].values, limit_inputs=False)
    df["UTCI_extrap"] = utci_extr.utci if hasattr(utci_extr, 'utci') else utci_extr
    valid_pct = df["UTCI_valid"].sum() / len(df) * 100
    logger.info(f"UTCI validity: {valid_pct:.1f}% of hours within the applicability limits")
    if valid_pct < 100.0:
        logger.warning(utci_reden(geldig))
        logger.warning("UTCI is NaN for those hours; use UTCI_extrap (extrapolated, "
                       "outside the polynomial's validated range) if a value is needed.")
    
    return df

# =============================================================================
# User Input & Date Management
# =============================================================================

def select_terrain_roughness() -> Tuple[float, str]:
    """
    Interactive prompt for terrain roughness selection.

    Replaces the old population>0 heuristic: the actual course/site terrain
    (e.g. an open beachfront road) often has nothing to do with whether the
    place as a whole has population data. [fix v3.1]

    Returns
    -------
    tuple of (roughness_z0, label)
        z0 in metres, and the terrain description for the Excel metadata.
    """
    print("\n" + "="*60)
    print("Terrain roughness (for 10m -> 1.5m wind-speed profile)")
    print("="*60)
    print("Choose the terrain that best matches the actual course/site --")
    print("not just the town it's located in.\n")

    for key, (label, z0) in ROUGHNESS_Z0_TERRAIN.items():
        print(f"  {key}. {label} (z0 = {z0} m)")

    default_key = "5"
    while True:
        choice = input(f"\nEnter choice [{default_key}]: ").strip() or default_key
        if choice in ROUGHNESS_Z0_TERRAIN:
            label, z0 = ROUGHNESS_Z0_TERRAIN[choice]
            print(f"  Using: {label} (z0 = {z0} m)")
            return z0, label
        print("Invalid choice, please enter one of: " + ", ".join(ROUGHNESS_Z0_TERRAIN.keys()))

def get_custom_historical_period() -> Optional[Tuple[str, str]]:
    """
    Interactive prompt for custom historical period selection.
    
    Returns
    -------
    tuple of (start_date, end_date) as strings, or None if skipped
    """
    print("\n" + "="*60)
    print("OPTIONAL: Custom Historical Period")
    print("="*60)
    print("You can retrieve additional historical data for any past period.")
    print("Note: Open-Meteo Archive has data from 1940 onwards.")
    print("\nPress ENTER to skip, or enter dates to proceed.")
    
    choice = input("\nDo you want to fetch custom historical data? (y/N): ").strip().lower()
    
    if choice not in ['y', 'yes']:
        return None
    
    print("\nEnter date range (format: YYYY-MM-DD)")
    
    while True:
        try:
            start_str = input("Start date: ").strip()
            end_str = input("End date: ").strip()
            
            # Validate dates
            start = datetime.strptime(start_str, "%Y-%m-%d")
            end = datetime.strptime(end_str, "%Y-%m-%d")
            
            if start >= end:
                print("Error: Start date must be before end date.")
                continue
            
            if end >= datetime.now():
                print("Error: End date must be in the past.")
                continue
            
            # Check maximum span (API limit typically 1 year for free tier)
            days_span = (end - start).days
            if days_span > 365:
                print(f"Warning: {days_span} days requested. This may take longer to process.")
                confirm = input("Continue? (y/N): ").strip().lower()
                if confirm not in ['y', 'yes']:
                    continue
            
            return (start_str, end_str)
            
        except ValueError as e:
            print(f"Invalid date format. Please use YYYY-MM-DD. Error: {e}")
        except KeyboardInterrupt:
            print("\nSkipping custom historical period.")
            return None

# =============================================================================
# Excel Export (Multi-Sheet)
# =============================================================================

def save_to_excel_multisheet(
    forecast_df: pd.DataFrame,
    hindcast_df: pd.DataFrame,
    historical_df: Optional[pd.DataFrame],
    meta: Dict
) -> str:
    """
    Save multiple datasets to Excel with separate sheets.
    
    Parameters
    ----------
    forecast_df : pd.DataFrame
        7-day forecast data
    hindcast_df : pd.DataFrame
        14-day hindcast data
    historical_df : pd.DataFrame or None
        Optional custom historical data
    meta : dict
        Metadata dictionary
    
    Returns
    -------
    str
        Filepath of saved Excel file
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"Thermopoulos_DataEngine_{meta['city']}_{timestamp}.xlsx"
    
    try:
        # Remove timezone for Excel compatibility
        forecast_save = forecast_df.copy()
        hindcast_save = hindcast_df.copy()
        
        if forecast_save.index.tz is not None:
            forecast_save.index = forecast_save.index.tz_localize(None)
        if hindcast_save.index.tz is not None:
            hindcast_save.index = hindcast_save.index.tz_localize(None)
        
        with pd.ExcelWriter(filename, engine="xlsxwriter") as writer:
            # Sheet 1: Forecast
            forecast_save.to_excel(writer, sheet_name="Forecast_7d")
            
            # Sheet 2: Hindcast
            hindcast_save.to_excel(writer, sheet_name="Hindcast_14d")
            
            # Sheet 3: Custom Historical (if provided)
            if historical_df is not None:
                historical_save = historical_df.copy()
                if historical_save.index.tz is not None:
                    historical_save.index = historical_save.index.tz_localize(None)
                historical_save.to_excel(writer, sheet_name="Historical_Custom")
            
            # Sheet 4: Metadata
            meta_df = pd.DataFrame([meta])
            meta_df.to_excel(writer, sheet_name="Metadata", index=False)
            
            # Format sheets
            workbook = writer.book
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1
            })
            
            for sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]
                if sheet_name != "Metadata":
                    # Freeze first row and column
                    worksheet.freeze_panes(1, 1)
        
        filepath = os.path.abspath(filename)
        logger.info(f"Excel file saved: {filepath}")
        print(f"\n{'='*60}")
        print(f"✓ Data exported successfully!")
        print(f"{'='*60}")
        print(f"File: {filepath}")
        print(f"\nSheets created:")
        print(f"  1. Forecast_7d      - {len(forecast_df)} hours")
        print(f"  2. Hindcast_14d     - {len(hindcast_df)} hours")
        if historical_df is not None:
            print(f"  3. Historical_Custom - {len(historical_df)} hours")
        print(f"  {'4' if historical_df is not None else '3'}. Metadata")
        
        return filepath
        
    except Exception as e:
        logger.error(f"Excel save failed: {e}")
        raise

# =============================================================================
# Main Execution
# =============================================================================

def main():
    """Main execution function."""
    print("\n" + "="*60)
    print("  Thermopoulos.Meteodata v3.0 - Data Engine")
    print("="*60)
    print("  Automated: 7-day Forecast + 14-day Hindcast")
    print("  Optional: Custom Historical Period")
    print("="*60 + "\n")

    # =========================================================================
    # STEP 1: City Selection
    # =========================================================================
    city_name = input("Enter city name: ").strip()
    if not city_name:
        print("No city entered. Exiting.")
        return

    try:
        candidates = geocode_city_candidates(city_name)
        city = candidates[0] if len(candidates) == 1 else select_city(candidates)
    except Exception as e:
        print(f"Error during geocoding: {e}")
        return

    lat = city["latitude"]
    lon = city["longitude"]
    tz = city["timezone"]
    
    print(f"\n{'='*60}")
    print(f"Selected: {city['name']}, {city.get('country', 'Unknown')}")
    print(f"Coordinates: {lat:.4f}°, {lon:.4f}°")
    print(f"Timezone: {tz}")
    print(f"Population: {city.get('population', 'Unknown'):,}" if city.get('population') else "Population: Unknown")
    print(f"{'='*60}\n")

    # [fix v3.1] Explicit terrain choice, replacing the population>0
    # heuristic. Applies to all three datasets fetched below.
    roughness_z0, terrain_label = select_terrain_roughness()

    # =========================================================================
    # STEP 2: Fetch 7-Day Forecast
    # =========================================================================
    print("Fetching 7-day forecast...")
    try:
        forecast_df, forecast_coastal_active = fetch_hourly_forecast(lat, lon, tz, days=16)
        forecast_df = validate_weather_data(forecast_df, "forecast")
        logger.info(f"Forecast data: {len(forecast_df)} hours ({forecast_df.index[0]} to {forecast_df.index[-1]})")
    except Exception as e:
        print(f"Error fetching forecast: {e}")
        return

    # =========================================================================
    # STEP 3: Fetch 14-Day Hindcast
    # =========================================================================
    print("Fetching 14-day hindcast (historical)...")
    
    # Calculate date range: 14 days before first forecast date
    forecast_start = forecast_df.index[0].date()
    hindcast_end = forecast_start - timedelta(days=1)
    hindcast_start = hindcast_end - timedelta(days=13)  # 14 days total
    
    try:
        hindcast_df, hindcast_coastal_active = fetch_historical_data(
            lat, lon, tz,
            start_date=hindcast_start.strftime("%Y-%m-%d"),
            end_date=hindcast_end.strftime("%Y-%m-%d")
        )
        hindcast_df = validate_weather_data(hindcast_df, "hindcast")
        logger.info(f"Hindcast data: {len(hindcast_df)} hours ({hindcast_df.index[0]} to {hindcast_df.index[-1]})")
    except Exception as e:
        print(f"Error fetching hindcast: {e}")
        return

    # =========================================================================
    # STEP 4: Optional Custom Historical Period
    # =========================================================================
    historical_df = None
    custom_period = get_custom_historical_period()
    
    if custom_period:
        start_date, end_date = custom_period
        print(f"\nFetching custom historical data: {start_date} to {end_date}...")
        
        try:
            historical_df, historical_coastal_active = fetch_historical_data(lat, lon, tz, start_date, end_date)
            historical_df = validate_weather_data(historical_df, "custom historical")
            leeg = historical_df["T_air_rural"].isna()
            if leeg.all():
                # [fix 2026-10-12] Open-Meteo's ERA5 archive lags about 5 days
                # behind real time; a period that is too recent comes back as
                # all-null and used to crash process_weather_data().
                beschikbaar = (pd.Timestamp(end_date) + pd.Timedelta(days=6)).date()
                print(f"\n  ! Nog geen archiefdata voor {start_date} t/m {end_date}: het "
                      f"ERA5-archief van Open-Meteo loopt ongeveer 5 dagen achter.\n"
                      f"    Probeer het opnieuw vanaf ongeveer {beschikbaar}. "
                      f"Verder zonder eigen historische periode.")
                historical_df = None
                historical_coastal_active = False
            else:
                if leeg.any():
                    print(f"\n  ! {leeg.mean():.0%} van de uren ontbreekt nog (archief loopt "
                          f"~5 dagen achter); die uren blijven leeg in het bestand.")
                logger.info(f"Custom historical data: {len(historical_df)} hours")
        except Exception as e:
            logger.error(f"Error fetching custom historical data: {e}")
            print("Continuing without custom historical data...")
            historical_df = None
            historical_coastal_active = False

    # =========================================================================
    # STEP 5: Process All Datasets
    # =========================================================================
    print("\n" + "="*60)
    print("Processing thermal calculations...")
    print("="*60 + "\n")
    
    # Process forecast
    # [fix v3.1] Each call gets its *own* dataset's coastal_active value
    # (forecast_coastal_active, hindcast_coastal_active, ...) -- no longer a
    # shared global that the last fetch call happened to set. roughness_z0
    # is the single value chosen once in select_terrain_roughness(), used
    # consistently across all three datasets since they describe the same
    # physical site.
    print("[1/3] Processing 7-day forecast...")
    forecast_df = process_weather_data(forecast_df, city, lat, lon, tz,
                                        coastal_active=forecast_coastal_active,
                                        roughness_z0=roughness_z0)
    
    # Process hindcast
    print("\n[2/3] Processing 14-day hindcast...")
    hindcast_df = process_weather_data(hindcast_df, city, lat, lon, tz,
                                        coastal_active=hindcast_coastal_active,
                                        roughness_z0=roughness_z0)
    
    # Process custom historical (if exists)
    if historical_df is not None:
        print("\n[3/3] Processing custom historical period...")
        historical_df = process_weather_data(historical_df, city, lat, lon, tz,
                                              coastal_active=historical_coastal_active,
                                              roughness_z0=roughness_z0)
    else:
        print("\n[3/3] No custom historical period - skipping.")

    # =========================================================================
    # STEP 6: Export to Excel
    # =========================================================================
    print("\n" + "="*60)
    print("Saving to Excel...")
    print("="*60 + "\n")
    
    meta = {
        "city": city["name"],
        "country": city.get("country", "Unknown"),
        "latitude": lat,
        "longitude": lon,
        "timezone": tz,
        "population": city.get("population", 0),
        "roughness_z0": roughness_z0,
        "terrain_type": terrain_label,
        "model_version": "Thermopoulos v3.0",
        "globe_model": GLOBE_MODEL,    # [2026-10-31] loaders recompute radiation for older files
        "processing_timestamp": datetime.now().isoformat(),
        "forecast_period": f"{forecast_df.index[0]} to {forecast_df.index[-1]}",
        "hindcast_period": f"{hindcast_df.index[0]} to {hindcast_df.index[-1]}",
        "custom_historical_period": f"{historical_df.index[0]} to {historical_df.index[-1]}" if historical_df is not None else "None"
    }
    
    try:
        filepath = save_to_excel_multisheet(forecast_df, hindcast_df, historical_df, meta)
    except Exception as e:
        print(f"Error saving Excel file: {e}")
        return

    # =========================================================================
    # STEP 7: Summary Statistics
    # =========================================================================
    print("\n" + "="*60)
    print("SUMMARY STATISTICS (Urban Conditions)")
    print("="*60 + "\n")
    
    print("7-DAY FORECAST:")
    print(forecast_df[["T_air_urban", "MRT", "WBGT", "UTCI"]].describe().loc[['mean', 'min', 'max']].round(1))
    
    print("\n14-DAY HINDCAST:")
    print(hindcast_df[["T_air_urban", "MRT", "WBGT", "UTCI"]].describe().loc[['mean', 'min', 'max']].round(1))
    
    if historical_df is not None:
        print("\nCUSTOM HISTORICAL PERIOD:")
        print(historical_df[["T_air_urban", "MRT", "WBGT", "UTCI"]].describe().loc[['mean', 'min', 'max']].round(1))
    
    print("\n" + "="*60)
    print("Processing complete!")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user. Exiting...")
    except Exception as e:
        logger.exception("Fatal error occurred")
        print(f"\nFatal error: {e}")
        sys.exit(1)
