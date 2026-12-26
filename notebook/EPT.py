from pathlib import Path
import sys

# Locate the project root containing the src package
project_root = next(
    (path for path in [Path.cwd().resolve(), *Path.cwd().resolve().parents]
     if (path / "src").is_dir()),
    None
)

if project_root is None:
    raise ModuleNotFoundError(
        "Could not find a 'src' directory. Open the notebook from the ERA5 project."
    )

if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.cds_downloader import download_era5

ds, raw_path = download_era5()
print(f"Raw ERA5 dataset: {raw_path}")

## NetCDF inspection
# entire file structure
print(ds)

# individual variables
print(ds.data_vars)
print(ds.coords)

print(ds["t"])
print(ds["q"])

# units
for var in ["t", "q", "z", "u", "v"]:
    print(f"\n{var}")
    print(ds[var].attrs)

print(ds["pressure_level"].attrs)

## Physical units for each parater
# t: temperature [K]
# q: specific humidity [kg kg^-1]
# z: geopotential [m^-2 s^-2]
# u: u-component-of-wind (eastward wind) [m s^-1]
# v: v-component-of-wind (northward wind) [m s^-1]

# data ranges
print(ds["pressure_level"].attrs)

for var in ["t", "q", "z", "u", "v"]:
    print(
        var,
        "min:", float(ds[var].min()),
        "max:", float(ds[var].max())
    )

# negative specific humidity identification
# specific humidity cannot be negative
# q = mv / (mv + md)
# mv: mass of water vapor
# md: mass of dry air
import matplotlib.pyplot as plt

check_ds = run_pipeline()

profile = check_ds["theta_e"].sel(
    valid_time=check_ds["valid_time"].values[0],
    latitude=35.0,
    longitude=140.0,
    method="nearest"
)

profile_pressure = profile["pressure_level"].values
tropospheric_mask = profile_pressure >= 100
theta_e_trop = profile.values[tropospheric_mask]
pressure_trop = profile_pressure[tropospheric_mask]

fig, ax = plt.subplots(figsize=(7, 8))

ax.plot(
    theta_e_trop,
    pressure_trop,
    marker="o"
)

ax.set_yscale("log")
ax.invert_yaxis()

ax.set_xlabel("Equivalent Potential Temperature (K)")
ax.set_ylabel("Pressure (hPa)")
ax.set_title("Vertical Profile of Equivalent Potential Temperature")

ax.grid(True, which="both", linestyle="--", alpha=0.5)

if "visualization_dir" not in globals():

    visualization_dir = Path(VISUALIZATION_DIR)
    visualization_dir.mkdir(parents=True, exist_ok=True)

fig.savefig(
    visualization_dir / "vertical_profile_theta_e.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# equivalent potential temperature calculation for entire hours
point_all = check_ds["theta_e"].sel(
    latitude=35.0,
    longitude=140.0,
    method="nearest"
)

theta_e_850 = point_all.sel(pressure_level=850)

fig, ax = plt.subplots(figsize=(11, 5))

ax.plot(
    check_ds["valid_time"].values,
    theta_e_850.values,
    marker="o"
)

ax.set_xlabel("Time(UTC)")
ax.set_ylabel("Equivalent Potential Temperature at 850 hPa (K)")
ax.set_title(
    f"Time Series of Equivalent Potential Temperature at 850 hPa "
    f"({point_all.latitude.item()}°N, {point_all.longitude.item()}°E)"
)

ax.grid(True, linestyle="--", alpha=0.5)
fig.autofmt_xdate()

fig.savefig(
    visualization_dir / "850hpa_theta_e_time_series.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

from src.pipeline import run_pipeline

check_ds = run_pipeline()

print(check_ds)
print("\nUnits:", check_ds["theta_e"].attrs["units"])
print("Dimensions", check_ds["theta_e"].dims)

## Entire horizontal equivalent potential temperature map
theta_e_850 = check_ds["theta_e"].sel(
    valid_time="2026-08-13T00:00:00",
    pressure_level=850
)

print(theta_e_850)

print("Minimum:", float(theta_e_850.min().compute()), "K")
print("Maximum:", float(theta_e_850.max().compute()), "K")
print("Mean:", float(theta_e_850.mean().compute()), "K")
print("Missing values:", int(theta_e_850.isnull().sum().compute()))

import random
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
from src.config import ANIMATION_DIR, VISUALIZATION_DIR

run_id = f"{random.randint(0, 999999):06d}"
visualization_dir = Path(VISUALIZATION_DIR) / run_id
animation_dir = Path(ANIMATION_DIR) / run_id
visualization_dir.mkdir(parents=True, exist_ok=True)
animation_dir.mkdir(parents=True, exist_ok=True)

print(f"Visualization run: {run_id}")
print(f"Output directory: {visualization_dir}")

print("Cartopy is available.")

import numpy as np

fig, ax = plt.subplots(
    figsize=(12, 8),
    subplot_kw={"projection": ccrs.PlateCarree()}
)

ax.set_extent([120, 155, 20, 50], crs=ccrs.PlateCarree())

lon = check_ds["longitude"].values
lat = check_ds["latitude"].values
data = theta_e_850.values

cf = ax.contourf(
    lon,
    lat,
    data,
    levels=np.arange(312, 360, 2),
    cmap="Spectral_r",
    extend="both",
    transform=ccrs.PlateCarree()
)

ax.coastlines(resolution="50m")

plt.colorbar(cf, ax=ax, label="θe (K)")

fig.savefig(
    visualization_dir / "theta_e_850_map.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# equivalent potential temperature horizontal map with isotherm of EPT
fig, ax = plt.subplots(
    figsize=(12, 8),
    subplot_kw={"projection": ccrs.PlateCarree()}
)

ax.set_extent([120, 155, 20, 50], crs=ccrs.PlateCarree())

levels = np.arange(312, 360, 2)

cf = ax.contourf(
    lon, lat, data,
    levels=levels,
    cmap="Spectral_r",
    extend="both",
    transform=ccrs.PlateCarree()
)

cs = ax.contour(
    lon, lat, data,
    levels=levels,
    colors="black",
    linewidths=0.5,
    alpha=0.6,
    transform=ccrs.PlateCarree()
)

ax.clabel(cs, inline=True, fontsize=8, fmt="%d")

ax.coastlines(resolution="50m", linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linewidth=0.5, linestyle=":")

gl = ax.gridlines(
    draw_labels=True,
    linewidth=0.5,
    linestyle="--",
    alpha=0.5
)

gl.top_labels = False
gl.right_labels = False

cbar = plt.colorbar(cf, ax=ax, pad=0.03)
cbar.set_label("Equivalent Potential Temperature (K)")

ax.set_title(
    "Equivalent Potential Temperature (θe)\n"
    "850 hPa | 2026-08-13 00:00 UTC"
)

fig.savefig(
    visualization_dir / "theta_e_850_contours.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# equivalent potential temperature horizontal map with wind
wind_850 = ds.sel(
    valid_time="2026-08-13T00:00:00",
    pressure_level=850
)[["u", "v"]]

print(wind_850)

# as for wind 0.50 degree is too dense

u = wind_850["u"].values
v = wind_850["v"].values

# Subsample every 5 grid points
skip = 5

lon_sub = lon[::skip]
lat_sub = lat[::skip]

u_sub = u[::skip, ::skip]
v_sub = v[::skip, ::skip]

print("Subsampled wind shape:", u_sub.shape)

fig, ax = plt.subplots(
    figsize=(13, 9),
    subplot_kw={"projection": ccrs.PlateCarree()}
)

ax.set_extent([120, 155, 20, 50], crs=ccrs.PlateCarree())

levels = np.arange(312, 360, 2)

cf = ax.contourf(
    lon, lat, data,
    levels=levels,
    cmap="Spectral_r",
    extend="both",
    transform=ccrs.PlateCarree()
)

cs = ax.contour(
    lon, lat, data,
    levels=levels,
    colors="black",
    linewidths=0.5,
    alpha=0.5,
    transform=ccrs.PlateCarree()
)

q = ax.quiver(
    lon_sub, lat_sub,
    u_sub, v_sub,
    transform=ccrs.PlateCarree(),
    scale=250,
    width=0.002,
    color="black"
)

ax.quiverkey(
    q, X=0.88, Y=1.03, U=10,
    label="10 m/s",
    labelpos="E",
    coordinates="axes"
)

ax.coastlines(resolution="50m", linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linewidth=0.5, linestyle=":")

gl = ax.gridlines(
    draw_labels=True,
    linewidth=0.5,
    linestyle="--",
    alpha=0.5
)
gl.top_labels = False
gl.right_labels = False

cbar = plt.colorbar(cf, ax=ax, pad=0.03)
cbar.set_label("Equivalent Potential Temperature (K)")

ax.set_title(
    "Equivalent Potential Temperature and Wind\n"
    "850 hPa | 2026-08-13 00:00 UTC"
)

fig.savefig(
    visualization_dir / "theta_e_850_wind.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# horizontal EPT gradient map
# formula for TeX:
# |\nabla_h \theta_e| = \sqrt{\left( \frac{\partial \theta_e}{\partial x} \right)^2 + \left( \frac{\partial \theta_e}{\partial y} \right)^2}

# longitude distance 1 degree needs correction using earth radius
import metpy.calc as mpcalc
import metpy.xarray

theta_e_850_geo = theta_e_850.metpy.assign_crs(
    grid_mapping_name="latitude_longitude",
    earth_radius=6371229.0
)

theta_e_850_geo = theta_e_850_geo.metpy.quantify()

print(theta_e_850_geo)

#cauculating zonal gradient (east to west) and meridional gradient (north to south)

# Calculate gradients directly from the latitude/longitude coordinates
dtheta_dy, dtheta_dx = mpcalc.geospatial_gradient(theta_e_850_geo)

print("Zonal gradient:", dtheta_dx.units)
print("Meridional gradient:", dtheta_dy.units)
print("Shapes:", dtheta_dx.shape, dtheta_dy.shape)

print("Zonal gradient:", dtheta_dx.units)
print("Meridional gradient:", dtheta_dy.units)
print("Shapes:", dtheta_dx.shape, dtheta_dy.shape)

import numpy as np

# 1. Calculate magnitude (in K/m or whatever units dtheta_dx has)
gradient_magnitude = np.hypot(dtheta_dx, dtheta_dy)

# 2. Convert to K / km, extract the raw NumPy array (.magnitude), and multiply by 100
gradient_100km = gradient_magnitude.to("kelvin / kilometer").magnitude * 100

# 3. Print summary statistics
print("Minimum:", np.nanmin(gradient_100km))
print("Maximum:", np.nanmax(gradient_100km))
print("Mean:", np.nanmean(gradient_100km))

# Visualization

gradient_data = np.asarray(gradient_100km)

fig, ax = plt.subplots(
    figsize=(12, 8),
    subplot_kw={"projection": ccrs.PlateCarree()}
)

ax.set_extent([120, 155, 20, 50], crs=ccrs.PlateCarree())

levels = np.arange(0, 5.0, 0.25)

cf = ax.contourf(
    lon, lat, gradient_data,
    levels=levels,
    cmap="turbo",
    extend="max",
    transform=ccrs.PlateCarree()
)

ax.coastlines(resolution="50m", linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linewidth=0.5, linestyle=":")

gl = ax.gridlines(
    draw_labels=True,
    linewidth=0.5,
    linestyle="--",
    alpha=0.5
)
gl.top_labels = False
gl.right_labels = False

cbar = plt.colorbar(cf, ax=ax, pad=0.03)
cbar.set_label("Horizontal θe Gradient (K / 100 km)")

ax.set_title(
    "Horizontal Gradient of Equivalent Potential Temperature\n"
    "850 hPa | 2026-08-13 00:00 UTC"
)

fig.savefig(
    visualization_dir / "theta_e_850_gradient.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

## three-dimensional timeseries of EPT
print("Number of timestamps:", check_ds.sizes["valid_time"])
print("Start:", check_ds.valid_time.values[0])
print("End:", check_ds.valid_time.values[-1])
print("Time interval:")
print(np.diff(check_ds.valid_time.values[:3]))

theta_e_850_all = check_ds["theta_e"].sel(
    pressure_level=850
)

print(theta_e_850_all)

theta_min = float(theta_e_850_all.min().compute())
theta_max = float(theta_e_850_all.max().compute())

print("Global minimum:", theta_min, "K")
print("Global maximum:", theta_max, "K")

# theta e animation
theta_e_animation = theta_e_850_all.compute().values

print("Shape:", theta_e_animation.shape)
print("Data type:", theta_e_animation.dtype)

from matplotlib.animation import FuncAnimation
from IPython.display import HTML, display

fig, ax = plt.subplots(
    figsize=(12, 8),
    subplot_kw={"projection": ccrs.PlateCarree()}
)

ax.set_extent([120, 155, 20, 50], crs=ccrs.PlateCarree())

levels = np.arange(300, 372, 2)

def update(frame):

    ax.clear()

    ax.set_extent([120, 155, 20, 50],
                  crs=ccrs.PlateCarree())

    cf = ax.contourf(
        lon,
        lat,
        theta_e_animation[frame],
        levels=levels,
        cmap="Spectral_r",
        extend="both",
        transform=ccrs.PlateCarree()
    )

    ax.coastlines(resolution="50m", linewidth=0.8)
    ax.add_feature(cfeature.BORDERS, linewidth=0.5)

    ax.set_title(
        f"Equivalent Potential Temperature (θe)\n"
        f"850 hPa | {str(check_ds.valid_time.values[frame])[:16]} UTC"
    )

    return ()

# Colorbar
norm = plt.Normalize(vmin=300, vmax=370)
sm = plt.cm.ScalarMappable(cmap="Spectral_r", norm=norm)
sm.set_array([])

cbar = fig.colorbar(sm, ax=ax, pad=0.03)
cbar.set_label("Equivalent Potential Temperature (K)")

ani = FuncAnimation(
    fig,
    update,
    frames=48,
    interval=300,
    blit=False
)

plt.close(fig)

display(HTML(ani.to_jshtml()))

from matplotlib.animation import HTMLWriter

output_html = animation_dir / "era5_japan_theta_e_animation2.html"

writer = HTMLWriter(
    fps=3,
    embed_frames=True
)

ani.save(output_html, writer=writer)

print(f"Animation saved to: {output_html}")

# vertical cross section
theta_e_ns = check_ds["theta_e"].sel(
    valid_time="2026-08-13T00:00:00",
    longitude=140.0,
    method="nearest"
)

print(theta_e_ns)

import numpy as np

lat = theta_e_ns["latitude"].values
pressure = theta_e_ns["pressure_level"].values

theta_e_section = theta_e_ns.sel(
    pressure_level=slice(1000, 100)
).values

print("Latitude shape:", lat.shape)
print("Pressure shape:", pressure[pressure >= 100].shape)
print("Cross-section shape:", theta_e_section.shape)
print("Minimum θe:", np.nanmin(theta_e_section), "K")
print("Maximum θe:", np.nanmax(theta_e_section), "K")

fig, ax = plt.subplots(figsize=(13, 7))

levels = np.arange(320, 410, 2)

cf = ax.contourf(
    lat,
    pressure[pressure >= 100],
    theta_e_section,
    levels=levels,
    cmap="turbo",
    extend="both"
)

cs = ax.contour(
    lat,
    pressure[pressure >= 100],
    theta_e_section,
    levels=levels,
    colors="black",
    linewidths=0.4,
    alpha=0.5
)

ax.clabel(cs, inline=True, fontsize=8, fmt="%d")

ax.set_yscale("log")
ax.invert_yaxis()

ax.set_xlabel("Latitude (°N)")
ax.set_ylabel("Pressure (hPa)")

ax.set_title(
    "North-South Vertical Cross-Section of Equivalent Potential Temperature\n"
    "140°E | 2026-08-13 00:00 UTC"
)

ax.set_xticks(np.arange(20, 51, 5))
ax.grid(True, linestyle="--", alpha=0.3)

cbar = plt.colorbar(cf, ax=ax, pad=0.03)
cbar.set_label("Equivalent Potential Temperature (K)")

plt.tight_layout()
fig.savefig(
    visualization_dir / "theta_e_vertical_cross_section.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# whole time series (48 hrs)
theta_e_ns_all = check_ds["theta_e"].sel(
    longitude=140.0,
    method="nearest"
)

theta_e_ns_all = theta_e_ns_all.sel(
    pressure_level=slice(1000, 100)
)

print(theta_e_ns_all)

theta_e_ns_animation = theta_e_ns_all.compute().values

print("Shape:", theta_e_ns_animation.shape)
print("Minimum:", np.nanmin(theta_e_ns_animation), "K")
print("Maximum:", np.nanmax(theta_e_ns_animation), "K")

from matplotlib.animation import FuncAnimation, HTMLWriter
from matplotlib.colors import Normalize

lat = theta_e_ns_all["latitude"].values
pressure_ns = theta_e_ns_all["pressure_level"].values
times = theta_e_ns_all["valid_time"].values

vmin = np.nanmin(theta_e_ns_animation)
vmax = np.nanmax(theta_e_ns_animation)

levels = np.arange(
    np.floor(vmin / 2) * 2,
    np.ceil(vmax / 2) * 2 + 2,
    2
)

fig, ax = plt.subplots(figsize=(13, 7))

def update(frame):
    ax.clear()

    ax.contourf(
        lat,
        pressure_ns,
        theta_e_ns_animation[frame],
        levels=levels,
        cmap="turbo",
        extend="both"
    )

    ax.set_yscale("log")
    ax.invert_yaxis()
    ax.set_xlim(20, 50)
    ax.set_ylim(1000, 100)

    ax.set_xlabel("Latitude (°N)")
    ax.set_ylabel("Pressure (hPa)")
    ax.set_xticks(np.arange(20, 51, 5))
    ax.grid(True, linestyle="--", alpha=0.3)

    ax.set_title(
        "North-South Vertical Cross-Section of θe\n"
        f"140°E | {str(times[frame])[:16]} UTC"
    )

    return ()

sm = plt.cm.ScalarMappable(
    cmap="turbo",
    norm=Normalize(vmin=levels[0], vmax=levels[-1])
)
sm.set_array([])

cbar = fig.colorbar(sm, ax=ax, pad=0.03)
cbar.set_label("Equivalent Potential Temperature (K)")

ani_ns = FuncAnimation(
    fig,
    update,
    frames=len(times),
    interval=333,
    blit=False
)

output_html = animation_dir / "era5_japan_theta_e_ns_animation.html"

writer = HTMLWriter(fps=3, embed_frames=True)
ani_ns.save(output_html, writer=writer)

plt.close(fig)

print("Saved:", output_html)

theta_e_3d = check_ds["theta_e"].sel(
    pressure_level=slice(1000, 100)
)

print(theta_e_3d)

theta_e_3d_frame = theta_e_3d.sel(
    valid_time="2026-08-13T00:00:00"
).compute()

print("Shape:", theta_e_3d_frame.shape)
print("Dimensions:", theta_e_3d_frame.dims)
print(
    "Range:",
    float(theta_e_3d_frame.min()),
    "–",
    float(theta_e_3d_frame.max()),
    "K"
)

import numpy as np

lon_3d = theta_e_3d_frame["longitude"].values
lat_3d = theta_e_3d_frame["latitude"].values
p_3d = theta_e_3d_frame["pressure_level"].values

LON, LAT, PRES = np.meshgrid(
    lon_3d,
    lat_3d,
    p_3d,
    indexing="xy"
)

theta_values = theta_e_3d_frame.transpose(
    "latitude",
    "longitude",
    "pressure_level"
).values

print("Coordinate grid:", LON.shape)
print("θe array:", theta_values.shape)

theta_e_full_frame = theta_e_3d.isel(
    valid_time=0
).compute()

print("Shape:", theta_e_full_frame.shape)
print("Grid points:", theta_e_full_frame.size)

import plotly.graph_objects as go

fig = go.Figure()

lon = theta_e_full_frame.longitude.values
lat = theta_e_full_frame.latitude.values

for p in theta_e_full_frame.pressure_level.values:

    field = theta_e_full_frame.sel(
        pressure_level=p
    ).values

    fig.add_trace(
        go.Surface(
            x=lon,
            y=lat,
            z=np.full(field.shape, p),
            surfacecolor=field,
            colorscale="Turbo",
            cmin=300,
            cmax=430,
            showscale=bool(p == 1000),
            colorbar=dict(title="θe (K)") if p == 1000 else None,
            opacity=0.85,
            name=f"{p} hPa"
        )
    )

fig.update_layout(
    title="3D Equivalent Potential Temperature | 2026-08-13 00:00 UTC",
    scene=dict(
        xaxis_title="Longitude (°E)",
        yaxis_title="Latitude (°N)",
        zaxis_title="Pressure (hPa)",
        zaxis=dict(autorange="reversed"),
        aspectmode="manual",
        aspectratio=dict(x=1.3, y=1, z=0.8)
    ),
    width=1000,
    height=750
)

fig.show()

output_html = animation_dir / "era5_japan_theta_e_3d_model.html"

fig.write_html(
    output_html,
    full_html=True,
    include_plotlyjs=True,
    auto_open=False
)

print("Saved:", output_html)

print("Time steps:", theta_e_3d.sizes["valid_time"])
print("Pressure levels:", theta_e_3d.sizes["pressure_level"])
print("Latitude points:", theta_e_3d.sizes["latitude"])
print("Longitude points:", theta_e_3d.sizes["longitude"])

print("First time:", theta_e_3d.valid_time.values[0])
print("Last time:", theta_e_3d.valid_time.values[-1])

theta_min_3d = float(theta_e_3d.min().compute())
theta_max_3d = float(theta_e_3d.max().compute())

print("Global minimum:", theta_min_3d, "K")
print("Global maximum:", theta_max_3d, "K")

times_3d = theta_e_3d["valid_time"].values
pressure_levels_3d = theta_e_3d["pressure_level"].values

print("Frames:", len(times_3d))
print("Pressure levels:", pressure_levels_3d)

# Extract the second timestamp only
test_frame = theta_e_3d.isel(
    valid_time=1
).compute()

# Check the data for each pressure surface
for i, p in enumerate(pressure_levels_3d):

    field = test_frame.sel(
        pressure_level=p
    ).values

    assert field.shape == (121, 141)

print("All 27 pressure surfaces are ready.")
print("Frame time:", test_frame.valid_time.values)

for i, p in enumerate(pressure_levels_3d):

    field = test_frame.sel(
        pressure_level=p
    ).values

    fig.data[i].surfacecolor = field

fig.update_layout(
    title="3D Equivalent Potential Temperature<br>"
          "2026-08-13 01:00 UTC"
)

fig.show()

frames_test = []

for t in range(3):

    frame_ds = theta_e_3d.isel(
        valid_time=t
    ).compute()

    surface_updates = [
        go.Surface(
            surfacecolor=frame_ds.sel(
                pressure_level=p
            ).values
        )
        for p in pressure_levels_3d
    ]

    frames_test.append(
        go.Frame(
            data=surface_updates,
            traces=list(range(len(pressure_levels_3d))),
            name=str(t)
        )
    )

print("Test frames created:", len(frames_test))

frames_3d = []

for t in range(len(times_3d)):

    frame_ds = theta_e_3d.isel(
        valid_time=t
    ).compute()

    surface_updates = [
        go.Surface(
            surfacecolor=frame_ds.sel(
                pressure_level=p
            ).values,
            cmin=300,
            cmax=425,
            colorscale="Turbo",
            showscale=False
        )
        for p in pressure_levels_3d
    ]

    frames_3d.append(
        go.Frame(
            data=surface_updates,
            traces=list(range(len(pressure_levels_3d))),
            name=str(t)
        )
    )

    if (t + 1) % 6 == 0:
        print(f"Completed {t + 1}/{len(times_3d)} frames")

print("Total frames:", len(frames_3d))

fig_3d_animation = go.Figure(
    data=fig.data,
    frames=frames_3d
)

fig_3d_animation.update_layout(
    title="3D Equivalent Potential Temperature | ERA5<br>"
          "2026-08-13 to 2026-08-14",
    scene=dict(
        xaxis_title="Longitude (°E)",
        yaxis_title="Latitude (°N)",
        zaxis=dict(
            title="Pressure (hPa)",
            range=[1000, 100],
            autorange=False
        ),
        aspectmode="manual",
        aspectratio=dict(x=1.3, y=1, z=0.8)
    ),
    width=1000,
    height=750,
    updatemenus=[
        dict(
            type="buttons",
            buttons=[
                dict(
                    label="▶ Play",
                    method="animate",
                    args=[
                        None,
                        {
                            "frame": {
                                "duration": 700,
                                "redraw": True
                            },
                            "transition": {"duration": 0},
                            "fromcurrent": True
                        }
                    ]
                ),
                dict(
                    label="⏸ Pause",
                    method="animate",
                    args=[
                        [None],
                        {
                            "frame": {"duration": 0},
                            "mode": "immediate"
                        }
                    ]
                )
            ]
        )
    ],
    sliders=[
        dict(
            steps=[
                dict(
                    method="animate",
                    args=[
                        [str(i)],
                        {
                            "mode": "immediate",
                            "frame": {"duration": 0, "redraw": True},
                            "transition": {"duration": 0}
                        }
                    ],
                    label=str(times_3d[i])[11:16]
                )
                for i in range(len(times_3d))
            ],
            active=0,
            currentvalue={"prefix": "UTC: "},
            pad={"t": 50}
        )
    ]
)

print("Animation assembled:", len(fig_3d_animation.frames), "frames")

fig_3d_animation.show()

output_html = animation_dir / "era5_japan_theta_e_3d_animation.html"

fig_3d_animation.write_html(
    output_html,
    full_html=True,
    include_plotlyjs=True,
    auto_open=False
)

print("Saved:", output_html)