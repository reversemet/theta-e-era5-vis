import xarray as xr
import metpy.calc as mpcalc
import metpy.xarray
from metpy.units import units
from xarray.namedarray.daskmanager import DaskManager


def calculate_theta_e(ds):

    # 1. Chunk the dataset
    ds_chunked = ds.chunk(
        {
            "valid_time": 1,
            "pressure_level": -1,
            "latitude": 30,
            "longitude": 30
        },
        chunked_array_type=DaskManager(),
    )

    # 2. Prepare variables
    q_chunked = ds_chunked["q"].where(ds_chunked["q"] > 0)

    temperature_q = ds_chunked["t"].metpy.quantify()
    humidity_q = q_chunked.metpy.quantify()

    pressure_q = xr.DataArray(
        ds_chunked["pressure_level"].values * units.hPa,
        dims="pressure_level",
        coords={"pressure_level": ds_chunked["pressure_level"].values},
        name="pressure"
    )

        # Calculate dewpoint
    dewpoint_q = mpcalc.dewpoint_from_specific_humidity(
        pressure_q,
        humidity_q,
    )

    # Calculate equivalent potential temperature
    theta_e_q = mpcalc.equivalent_potential_temperature(
        pressure_q,
        temperature_q,
        dewpoint_q
    )
    theta_e_q = theta_e_q.transpose(
        "valid_time",
        "pressure_level",
        "latitude",
        "longitude"
    )
    theta_e_ds = theta_e_q.to_dataset(name="theta_e")
    return theta_e_ds