import xarray as xr

from .config import RAW_ERA5_FILE, THETA_E_FILE


def load_raw_era5():
    ds = xr.open_dataset(RAW_ERA5_FILE)
    return ds

def load_theta_e(path=THETA_E_FILE):
    ds = xr.open_dataset(path)
    return ds

