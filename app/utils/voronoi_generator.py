import math
import os
import warnings
import pandas as pd
import seaborn
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.colors as mplc
from matplotlib.backends.backend_pdf import PdfPages
import shapely
from shapely.geometry import Point
from shapely.ops import unary_union
from typing import Any, List, Optional

from app.utils.boundary import Boundary, BoundarySpan

levels_pct = [
    -100, -50., -20., -15., -10., -8., -6., -4., -2., 0., 2., 4., 6, 8, 10, 15, 20, 50, 100
]

class CustomNorm(mplc.BoundaryNorm):
    def __call__(self, *args, **kwargs):
        tmp = super().__call__(*args, **kwargs)
        return tmp / self.N

def generate_color_map(levels, c_palette):
    cmap = seaborn.color_palette(c_palette, as_cmap=True)
    norm = CustomNorm(levels, ncolors=len(levels) + 1, extend="both")
    return cmap, norm

def generate_voronoi(
        data_df: pd.DataFrame,
        boundary: Boundary,
        uid: Any,
        value_col: Optional[str] = None,
        levels: Optional[List[float]] = None,
        lat_col: str = "latitude",
        lon_col: str = "longitude",
        c_palette: str = "vlag",
        additional_return_columns: Optional[List[str]] = [],
        buffer_size: float = 1e-5,
        r: float = 3e-3,
        output_pdf_path: Optional[str] = None,
        geojson_path: Optional[str] = None,
        choose_format: str = "both",
        pdf_title: Optional[str] = None,
        show_title: bool = True  # New parameter to control title visibility
):
    if isinstance(boundary, str):
        boundary = Boundary()

    seaborn.set_theme()
    
    return_columns = data_df.columns.tolist() + additional_return_columns

    shapely_boundary = unary_union(boundary.dataframe.geometry)
    if shapely_boundary.geom_type == "MultiPolygon":
        shapely_boundary = shapely_boundary.convex_hull

    locations_df = data_df.dropna(subset=['latitude', 'longitude']).copy()
    if locations_df.empty:
        return None, None, None, None, None

    if value_col is not None and levels is None:
        levels = levels_pct

    cmap, levels_norm = generate_color_map(levels, c_palette)

    if value_col is not None:
        normalized_values = levels_norm(locations_df[value_col])
        tmp = cmap(normalized_values)
        colours = [mplc.to_hex(tmp[i, :]) for i in range(len(tmp))]
    else:
        colours = ['#3c3cff' for _ in range(len(locations_df))]

    locations_df.loc[:, "colour"] = colours

    locs = gpd.GeoDataFrame(
        locations_df[return_columns],
        geometry=[Point(lon, lat) for lon, lat in zip(locations_df[lon_col], locations_df[lat_col])],
        crs=boundary.dataframe.crs
    )

    boundary_buffer = shapely_boundary.buffer(buffer_size)

    idx = locs['geometry'].apply(lambda g: g.intersects(boundary_buffer))
    locs_in = locs[idx]
    locs_out = locs[~idx]

    if not locs_out.empty:
        warnings.warn(f"{len(locs_out)} locations are outside the given boundary.")

    if len(locations_df) <= 5:
        _2020_voters, _2024_voters = data_df['2020'].sum(), data_df['2024'].sum()
        percentage_increase = (_2024_voters - _2020_voters) * 100 / _2020_voters

        v_data = {'geometry': [shapely_boundary], value_col: [percentage_increase]}
        for col in return_columns:
            if col not in v_data:
                v_data[col] = ['']

        voronoi = gpd.GeoDataFrame(v_data, crs=boundary.dataframe.crs)

        return voronoi, locs_in, locs_out, levels, cmap

    done = False
    while not done:
        try:
            poly = gpd.GeoSeries(
                shapely.voronoi_polygons(
                    shapely.MultiPoint(locs_in["geometry"].reset_index(drop=True)),
                    extend_to=shapely_boundary
                ).geoms,
                index=locs_in.index,
                crs=boundary.dataframe.crs
            )
            done = True
        except ValueError:
            for i, index in enumerate(locs_in.index):
                coincident = [j for j in locs_in.index[i + 1:] if locs_in.loc[index, "geometry"] == locs_in.loc[j, "geometry"]]
                if coincident:
                    coincident.append(index)
                    angles = [2 * math.pi / len(coincident) * k for k in range(len(coincident))]
                    for clash, angle in zip(coincident, angles):
                        x, y = locs_in.loc[clash, "geometry"].coords[0]
                        dx, dy = r * math.cos(angle), r * math.sin(angle)
                        locs_in.at[clash, "geometry"] = Point(x + dx, y + dy)
            r /= 2

    poly = poly.intersection(shapely_boundary)

    out = gpd.GeoDataFrame(locs_in[return_columns], geometry=poly, crs=boundary.dataframe.crs)

    output_folder = 'generated_voronoi'
    os.makedirs(output_folder, exist_ok=True)

    # Adjust figure size based on boundary max span
    if boundary.max_span == BoundarySpan.HORIZONTAL:
        landscape = True
        fig_size = (11, 8.5)  # Wide figure for landscape mode
    else:
        landscape = False
        fig_size = (8.5, 11)  # Tall figure for portrait mode

    # Determine the color bar orientation based on the figure's aspect ratio
    cbar_orientation = 'horizontal' if fig_size[0] > fig_size[1] else 'vertical'

    fig, ax = plt.subplots(figsize=fig_size)
    # Plot the Voronoi diagram
    out.plot(column=value_col, ax=ax, cmap=cmap, legend=False)

    # Ensure the grid and scaling are off
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_frame_on(False)
    ax.grid(False)  # No grid will be shown

    # Set the title at the top-center of the entire figure
    if show_title and (pdf_title or output_pdf_path):
        title = pdf_title if pdf_title else os.path.basename(output_pdf_path)
        # Adjust 'y' for vertical position of the title (move it down slightly)
        fig.suptitle(title, fontsize=14, ha="center", y=0.88, weight='bold')

    # Add the color bar with dynamic orientation
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=levels_norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, orientation=cbar_orientation, pad=0.05)
    cbar.set_ticks(levels)

    # Keep the layout adjustments minimal so that page size doesn't change
    plt.subplots_adjust(left=0.1, right=0.9, top=0.8, bottom=0.15)

    if output_pdf_path and choose_format in ["pdf", "both"]:
        with PdfPages(output_pdf_path) as pdf:
            pdf.savefig(fig, bbox_inches='tight')

    if geojson_path and choose_format in ["geojson", "both"]:
        out["uid"] = uid
        out.to_file(geojson_path, driver="GeoJSON")

    return out, locs_in, locs_out, levels, cmap
