from .config import THETA_E_FILE

from .data_loader import load_raw_era5, load_theta_e
from .quality_control import check_specific_humidity
from .thermodynamics import calculate_theta_e
from .save_results import save_theta_e

def run_pipeline(output_path=THETA_E_FILE):

    # Check whether processed data already exists
    if output_path.exists():
        print("Processed θe data found. Loading existing dataset...")
        return load_theta_e(output_path)

    # Load raw ERA5 data
    print("Loading raw ERA5 data...")
    ds = load_raw_era5()

    # Quality control
    print("Performing quality control...")
    check_specific_humidity(ds)

    # Calculate θe
    print("Calculating equivalent potential temperature...")
    theta_e_ds = calculate_theta_e(ds)

    # Save results
    print("Saving processed data...")
    save_theta_e(theta_e_ds, output_path)

    return theta_e_ds