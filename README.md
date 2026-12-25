# ERA5 Equivalent Potential Temperature (θe) Analysis

A Python-based workflow for processing ERA5 pressure-level reanalysis data and calculating equivalent potential temperature (θe).

The project uses **xarray**, **Dask**, and **MetPy** to process multidimensional atmospheric data efficiently, with support for saving processed NetCDF datasets and generating meteorological visualizations.

## Data

### Source
- Dataset: ERA5 pressure-level reanalysis
- Provider: Copernicus Climate Change Service (C3S)
- Data format: NetCDF (`.nc`)

### Spatial coverage
- Latitude: 20°N–50°N
- Longitude: 120°E–155°E
- Horizontal resolution: 0.25°

### Temporal coverage
- Period: 13–14 August 2026
- Temporal resolution: Hourly
- Number of time steps: 48

### Vertical coverage
- 37 pressure levels
- 1000 hPa to 1 hPa

### Variables
- Temperature (`t`)
- Specific humidity (`q`)
- Geopotential (`z`)
- U-component of wind (`u`)
- V-component of wind (`v`)

## Methodology

### Equivalent Potential Temperature

Equivalent potential temperature (θe) is calculated from ERA5 pressure-level temperature and specific humidity.

The processing workflow consists of:

1. Loading ERA5 pressure-level data from NetCDF.
2. Performing quality control on specific humidity.
3. Masking non-positive specific humidity values.
4. Calculating dew-point temperature from pressure and specific humidity using MetPy.
5. Calculating equivalent potential temperature using MetPy's `equivalent_potential_temperature`.
6. Saving the resulting θe dataset in NetCDF format.

### Computational approach

- **xarray:** Multidimensional dataset handling.
- **Dask:** Chunk-based processing to manage memory usage.
- **MetPy:** Meteorological calculations and unit handling.
- **Pint:** Physical units and dimensional consistency.

The resulting θe dataset retains the original temporal, vertical, and horizontal dimensions.

## Project Structure

```text
ERA5/
├── data/
│   ├── raw/
│   │   └── era5_japan2.nc
│   └── processed/
│       └── era5_japan_theta_e3.nc
│
├── notebook/
│   └── EPT_clean.ipynb
│
├── outputs/
│   ├── animations/
│   └── visualizations/
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── pipeline.py
│   ├── quality_control.py
│   ├── save_results.py
│   └── thermodynamics.py
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

### Source Modules

| Module | Responsibility |
|---|---|
| `config.py` | Project paths and configuration |
| `data_loader.py` | Loading raw and processed datasets |
| `quality_control.py` | Specific humidity quality control |
| `thermodynamics.py` | Dew-point and θe calculations |
| `save_results.py` | Saving processed NetCDF data |
| `pipeline.py` | Coordinating the processing workflow |
| `main.py` | Application entry point |

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd ERA5
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows (PowerShell)**

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Data Retrieval

Raw ERA5 data can be retrieved through the Copernicus Climate Data Store (CDS) API using `cdsapi`.

Configure your CDS API credentials according to the official CDS documentation.

Place the downloaded NetCDF file at:

```text
data/raw/era5_japan2.nc
```

## Usage

Run the processing pipeline from the project root:

```bash
python main.py
```

The pipeline checks whether the processed θe dataset already exists.

- If it exists, the pipeline loads the existing dataset.
- If it does not exist, the pipeline loads the raw ERA5 data, performs quality control, calculates θe, and saves the result.

The processed dataset is saved to:

```text
data/processed/era5_japan_theta_e3.nc
```

## Visualization

The project also includes three-dimensional and time-dependent visualizations of equivalent potential temperature.

Generated visualizations include:

- Three-dimensional θe distributions.
- Time-dependent θe animations.
- North–south vertical cross-section animations.

Generated HTML files are stored in:

```text
outputs/animations/
```

## Notes

- The project currently focuses on ERA5 pressure-level data over Japan and its surrounding region.
- Raw and processed NetCDF datasets are excluded from Git because of their large file sizes.
- The `notebook/` directory contains the development and analysis notebook.
- The processing pipeline is designed to reuse existing processed data when available, avoiding unnecessary recalculation.