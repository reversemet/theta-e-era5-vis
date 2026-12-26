from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional, Sequence, Tuple

import numpy as np
import xarray as xr

try:
    from .config import RAW_DATA_DIR
except ImportError:
    from config import RAW_DATA_DIR

## Paste your API request code from CDS below
DATASET = "reanalysis-era5-pressure-levels"

DEFAULT_DATES = ("2026-08-13", "2026-08-14")
DEFAULT_AREA = (50.0, 120.0, 20.0, 155.0)
DEFAULT_TIMES = tuple(f"{hour:02d}:00" for hour in range(24))
DEFAULT_PRESSURE_LEVELS = (
    "1", "2", "3", "5", "7", "10", "20", "30", "50",
    "70", "100", "125", "150", "175", "200", "225", "250",
    "300", "350", "400", "450", "500", "550", "600", "650",
    "700", "750", "775", "800", "825", "850", "875", "900",
    "925", "950", "975", "1000",
)
DEFAULT_VARIABLES = (
    "geopotential",
    "specific_humidity",
    "temperature",
    "u_component_of_wind",
    "v_component_of_wind",
)

VARIABLE_NAMES = {
    "geopotential": ("geopotential", "z"),
    "specific_humidity": ("specific_humidity", "q"),
    "temperature": ("temperature", "t"),
    "u_component_of_wind": ("u_component_of_wind", "u"),
    "v_component_of_wind": ("v_component_of_wind", "v"),
}
## Paste your API request code from CDS above

def _parse_dates(dates: Iterable[str]) -> list[datetime]:
    parsed = []
    for date in dates:
        if isinstance(date, datetime):
            parsed.append(date)
        else:
            parsed.append(datetime.strptime(str(date).strip()[:10], "%Y-%m-%d"))
    return parsed


def _expand_requested_times(
    dates: Sequence[datetime],
    times: Sequence[str],
) -> list[np.datetime64]:
    timestamps = []
    for date in dates:
        for time_value in times:
            hour, minute = (int(part) for part in time_value.strip().split(":"))
            timestamps.append(
                np.datetime64(
                    datetime(
                        date.year,
                        date.month,
                        date.day,
                        hour,
                        minute,
                    ).isoformat()
                )
            )
    return timestamps


def _find_coordinate(
    ds: xr.Dataset,
    candidates: Sequence[str],
) -> Optional[xr.DataArray]:
    for name in candidates:
        if name in ds.coords:
            return ds.coords[name]
        if name in ds.variables:
            return ds[name]
    return None


def _contains_requested_variables(
    ds: xr.Dataset,
    variables: Sequence[str],
) -> bool:
    available = set(ds.data_vars) | set(ds.variables)
    for variable in variables:
        possible_names = VARIABLE_NAMES.get(variable, (variable,))
        if not any(name in available for name in possible_names):
            return False
    return True


def _contains_requested_times(
    ds: xr.Dataset,
    requested_times: Sequence[np.datetime64],
) -> bool:
    time_coordinate = _find_coordinate(
        ds,
        ("valid_time", "time", "date", "datetime"),
    )
    if time_coordinate is None:
        return False

    try:
        available = np.asarray(
            time_coordinate.values,
            dtype="datetime64",
        ).reshape(-1)
        requested_values = np.asarray(
            requested_times,
            dtype="datetime64",
        ).reshape(-1)
    except (TypeError, ValueError):
        return False

    available_seconds = available.astype("datetime64[s]").astype(np.int64)
    requested_seconds = requested_values.astype("datetime64[s]").astype(np.int64)
    return all(np.any(available_seconds == requested) for requested in requested_seconds)


def _contains_requested_pressure_levels(
    ds: xr.Dataset,
    pressure_levels: Sequence[str],
) -> bool:
    pressure = _find_coordinate(ds, ("pressure_level", "pressure"))
    if pressure is None:
        return False

    available = {float(value) for value in np.asarray(pressure.values).reshape(-1)}
    return all(float(level) in available for level in pressure_levels)


def _longitude_values(values: np.ndarray) -> np.ndarray:
    values = np.asarray(values, dtype=float).reshape(-1)
    return np.mod(values, 360.0)


def _contains_requested_area(
    ds: xr.Dataset,
    area: Sequence[float],
) -> bool:
    north, west, south, east = (float(value) for value in area)

    latitude = _find_coordinate(ds, ("latitude", "lat"))
    longitude = _find_coordinate(ds, ("longitude", "lon"))

    if latitude is None or longitude is None:
        return False

    lat_values = np.asarray(latitude.values, dtype=float).reshape(-1)
    lon_values = _longitude_values(np.asarray(longitude.values))

    if lat_values.size == 0 or lon_values.size == 0:
        return False

    lat_min = float(np.min(lat_values))
    lat_max = float(np.max(lat_values))
    dataset_west = float(np.min(lon_values))
    dataset_east = float(np.max(lon_values))

    normalized_west = west % 360.0
    normalized_east = east % 360.0

    if normalized_west <= normalized_east:
        lon_matches = (
            dataset_west <= normalized_west
            and dataset_east >= normalized_east
        )
    else:
        lon_matches = (
            dataset_west <= normalized_west
            and dataset_east >= normalized_east
        )

    return (
        lat_min <= south
        and lat_max >= north
        and lon_matches
    )


def _build_request(
    dates: Sequence[datetime],
    times: Sequence[str],
    area: Sequence[float],
    pressure_levels: Sequence[str],
    variables: Sequence[str],
) -> dict:
    unique_dates = sorted({date.date() for date in dates})

    return {
        "product_type": ["reanalysis"],
        "variable": list(variables),
        "date": [date.isoformat() for date in unique_dates],
        "time": list(times),
        "pressure_level": [str(level) for level in pressure_levels],
        "data_format": "netcdf",
        "download_format": "unarchived",
        "area": list(area),
    }


def _default_output_path(
    dates: Sequence[datetime],
    area: Sequence[float],
) -> Path:
    start = min(dates).strftime("%Y%m%d")
    end = max(dates).strftime("%Y%m%d")
    north, west, south, east = area
    area_tag = f"N{north:g}_W{west:g}_S{south:g}_E{east:g}"
    return RAW_DATA_DIR / f"era5_{start}_{end}_{area_tag}.nc"


def _available_output_path(path: Path) -> Path:
    path = Path(path)
    if not path.exists():
        return path

    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def _is_cache_match(
    ds: xr.Dataset,
    variables: Sequence[str],
    requested_times: Sequence[np.datetime64],
    pressure_levels: Sequence[str],
    area: Sequence[float],
) -> bool:
    return (
        _contains_requested_variables(ds, variables)
        and _contains_requested_times(ds, requested_times)
        and _contains_requested_pressure_levels(ds, pressure_levels)
        and _contains_requested_area(ds, area)
    )


def download_era5(
    dates: Iterable[str] = DEFAULT_DATES,
    times: Iterable[str] = DEFAULT_TIMES,
    area: Sequence[float] = DEFAULT_AREA,
    pressure_levels: Iterable[str] = DEFAULT_PRESSURE_LEVELS,
    variables: Iterable[str] = DEFAULT_VARIABLES,
    output_path: Optional[str | Path] = None,
) -> Tuple[xr.Dataset, Path]:
    """
    Return a matching cached ERA5 dataset and path, or download a new one.

    Existing files are never overwritten. A cache match is accepted only when
    the file covers the requested variables, times, pressure levels, and area.
    """
    parsed_dates = _parse_dates(dates)
    if not parsed_dates:
        raise ValueError("dates must contain at least one date")

    time_values = tuple(times)
    pressure_level_values = tuple(str(level) for level in pressure_levels)
    variable_values = tuple(variables)
    area_values = tuple(float(value) for value in area)

    if len(area_values) != 4:
        raise ValueError("area must be [North, West, South, East]")

    requested_times = _expand_requested_times(parsed_dates, time_values)
    request = _build_request(
        parsed_dates,
        time_values,
        area_values,
        pressure_level_values,
        variable_values,
    )

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    for cached_path in sorted(RAW_DATA_DIR.glob("*.nc")):
        try:
            with xr.open_dataset(cached_path) as candidate:
                if _is_cache_match(
                    candidate,
                    variable_values,
                    requested_times,
                    pressure_level_values,
                    area_values,
                ):
                    ds = xr.open_dataset(cached_path)
                    print(f"[CACHE HIT] Using existing dataset: {cached_path}")
                    return ds, cached_path
        except (OSError, ValueError):
            continue

    if output_path is not None:
        target_path = Path(output_path)
        if not target_path.is_absolute():
            target_path = RAW_DATA_DIR / target_path
    elif (
        tuple(DEFAULT_DATES) == tuple(
            date.isoformat()[:10] for date in parsed_dates
        )
        and tuple(time_values) == tuple(DEFAULT_TIMES)
        and tuple(pressure_level_values) == tuple(DEFAULT_PRESSURE_LEVELS)
        and tuple(variable_values) == tuple(DEFAULT_VARIABLES)
        and tuple(area_values) == tuple(DEFAULT_AREA)
    ):
        target_path = RAW_DATA_DIR / "era5_japan2.nc"
    else:
        target_path = _default_output_path(parsed_dates, area_values)

    target_path = _available_output_path(target_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    print("[CDS DOWNLOAD] Fetching new ERA5 data...")

    import cdsapi

    client = cdsapi.Client()
    client.retrieve(DATASET, request).download(str(target_path))

    ds = xr.open_dataset(target_path)
    return ds, target_path
