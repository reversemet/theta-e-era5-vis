from pathlib import Path
from .config import THETA_E_FILE


def save_theta_e(theta_e_ds, output_path=THETA_E_FILE, overwrite=False):

    output_path = Path(output_path)

    if output_path.exists() and not overwrite:
        raise FileExistsError(
            f"File already exists: {output_path}"
        )

    theta_e_ds_plain = theta_e_ds.metpy.dequantify()

    theta_e_ds_plain.to_netcdf(output_path)

    print(f"Saved to: {output_path}")