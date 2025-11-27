import geopandas as gpd
from pathlib import Path
from matplotlib import pyplot as plt
from shapely.ops import unary_union

# Define the path to the GeoJSON file
GEOJSON_PATH = Path(__file__).resolve().parent.parent / "files" / "Sagnarigu.geojson"


class BoundarySpan:
    VERTICAL = 'vertical'
    HORIZONTAL = 'horizontal'


class Boundary:
    def __init__(self):
        # Load the GeoJSON file into a GeoDataFrame
        if not GEOJSON_PATH.exists():
            raise FileNotFoundError(f"GeoJSON file not found at {GEOJSON_PATH}")

        self.dataframe = gpd.read_file(GEOJSON_PATH)

        if self.dataframe.empty:
            raise ValueError("Loaded GeoJSON file is empty or invalid.")

        # Combine all geometries into one
        self.combined_geometry = unary_union(self.dataframe.geometry)

        # Get boundary box (min_x, min_y, max_x, max_y)
        self.min_x, self.min_y, self.max_x, self.max_y = self.combined_geometry.bounds

        # Compute the span
        x_span = self.max_x - self.min_x
        y_span = self.max_y - self.min_y
        self.max_span = BoundarySpan.VERTICAL if abs(y_span) / abs(x_span) > 0.8 else BoundarySpan.HORIZONTAL

    def display(self, fill_color='green', edge_color='white', line_width=1):
        """Displays the boundary using matplotlib."""
        fig, ax = plt.subplots(figsize=(10, 10))
        ax.axis('off')

        if self.dataframe.empty:
            print("No geometries to display.")
            return

        # Plot using GeoDataFrame
        self.dataframe.plot(ax=ax, color=fill_color, edgecolor=edge_color, linewidth=line_width)

        # Hide spines
        for spine in ax.spines.values():
            spine.set_visible(False)

        plt.show()
