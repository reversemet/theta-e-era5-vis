# ERA5 Equivalent Potential Temperature (θe) Visualization

A Python-based workflow for processing ERA5 pressure-level reanalysis data and calculating equivalent potential temperature (θe).

The project uses **xarray**, **Dask**, and **MetPy** to process multidimensional atmospheric data efficiently, with support for saving processed NetCDF datasets and generating meteorological visualizations.

Install modules in `requirements.txt` before using.

## Data

### Source
- Dataset: ERA5 pressure-level reanalysis
- Provider: Copernicus Climate Change Service (C3S)
- Data format: NetCDF (`.nc`)

### Spatial coverage as an example
- Latitude: 20°N–50°N
- Longitude: 120°E–155°E
- Horizontal resolution: 0.25°
Latitude, longitude, isobar and time range can be changed by editing the fuctions.

### Temporal coverage as an example
- Period: 13–14 August 2026
- Temporal resolution: Hourly
- Number of time steps: 48

### Vertical coverage (isobaric)
- 37 pressure levels
- 1000 hPa to 1 hPa

### Variables
- Temperature (`t`) [K]
- Specific humidity (`q`) [kg kg^-1]
- Geopotential (`z`) [m^2 s^-2]
- U-component of wind (`u`) [m s^-1]
- V-component of wind (`v`) [m s^-1]

## Methodology

### Equivalent Potential Temperature

Equivalent potential temperature (θe, K) is calculated from ERA5 pressure-level temperature and specific humidity.

The processing workflow consists of:

1. Loading ERA5 pressure-level data from NetCDF.
2. Performing quality control on specific humidity.
3. Masking non-positive specific humidity values.
4. Calculating dew-point temperature from pressure and specific humidity using MetPy's [`dewpoint_from_specific_humidity`](https://unidata.github.io/MetPy/latest/api/generated/metpy.calc.dewpoint_from_specific_humidity.html).
5. Calculating equivalent potential temperature using MetPy's [`equivalent_potential_temperature`](https://unidata.github.io/MetPy/latest/api/generated/metpy.calc.equivalent_potential_temperature.html).
6. Saving the resulting θe dataset in NetCDF format.

### Computational approach

- **xarray:** Multidimensional dataset handling.
- **Dask:** Chunk-based processing to manage memory usage.
- **MetPy:** Meteorological calculations and unit handling.
- **Pint:** Physical units and dimensional consistency.

The resulting θe dataset retains the original temporal, vertical, and horizontal dimensions.

### Source Modules

| Module | Responsibility |
|---|---|
| `config.py` | Project paths and configuration |
| `data_loader.py` | Loading raw and processed datasets |
| `quality_control.py` | Specific humidity quality control |
| `thermodynamics.py` | Dew-point and θe calculations |
| `save_results.py` | Saving processed NetCDF data |
| `pipeline.py` | Coordinating the processing workflow |
| `main.py` | Application entry point on data procession |
| `EPT.py` | Visualization from the calculated dataset |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/reversemet/thetae_era5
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

Raw ERA5 data can be retrieved through the Copernicus Climate Data Store (CDS) API using [`cdsapi`](https://github.com/ecmwf/cdsapi).

Configure your CDS API credentials according to the official CDS documentation.

Please copy the API request code from [CDS website](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download) and paste it to `cds_downloader.py`.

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
- If it does not exist, the pipeline loads the raw ERA5 data, performs quality control, calculates θe, and saves the result. (**CDSAPI set up required**)

The processed dataset is saved to:

```text
data/processed/era5_japan_theta_e3.nc
```

## Visualization

The project also includes three-dimensional and time-series visualizations of equivalent potential temperature.

Generated visualizations include in EPT.py:

- Three-dimensional θe distributions.
- Time-dependent θe animations.
- North–south vertical cross-section animations.

Generated HTML files are stored in:

```text
outputs/animations/
outputs/visualizations/
```

with the random-named folder in each directory.

## Notes

- The project currently focuses on ERA5 pressure-level data over Japan and its surrounding region.
    You can change the target area by changing the functions and variables.
- Raw and processed NetCDF datasets are excluded from Git because of their large file sizes.
- The `notebook/` directory contains the visualization file.
- The processing pipeline is designed to reuse existing processed data when available, avoiding unnecessary recalculation.

## Roadmap

- [x] Initial release
- [ ] Implementations for global/regional analysis
- [ ] Interpolations in 3D animations
- [ ] Interactive GUI: Selecting regions, time ranges without changing functions one by one

Comments and issue reports welcomed via [Issues](https://github.com/reversemet/thetae_era5/issues).