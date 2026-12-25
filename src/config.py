from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

OUTPUT_DIR = PROJECT_ROOT / "outputs"
ANIMATION_DIR = OUTPUT_DIR / "animations"
VISUALIZATION_DIR = OUTPUT_DIR / "visualizations"

NOTEBOOK_DIR = PROJECT_ROOT / "notebook"

RAW_ERA5_FILE = RAW_DATA_DIR / "era5_japan2.nc"
THETA_E_FILE = PROCESSED_DATA_DIR / "era5_japan_theta_e3.nc"