from fastapi import UploadFile, Form
import os
from app.utils.file_handler import read_file
from app.utils.voronoi_generator import generate_voronoi
from app.utils.boundary import Boundary

# Update the function to handle choose_format and optional pdf_title
async def process_voronoi(file: UploadFile, choose_format: str, pdf_title: str = None, show_title: bool = True):
    try:
        data = read_file(file)

        if 'latitude' not in data.columns or 'longitude' not in data.columns:
            raise ValueError("The file must contain 'latitude' and 'longitude' columns.")

        if len(data[['latitude', 'longitude']].drop_duplicates()) < 3:
            raise ValueError("At least three unique coordinates are required to generate a Voronoi diagram.")

        base_filename = file.filename.replace('.csv', '').replace('.xlsx', '')
        output_pdf_path = f"generated_voronoi/{base_filename}.pdf"
        output_geojson_path = f"generated_voronoi/{base_filename}.geojson"
        os.makedirs(os.path.dirname(output_pdf_path), exist_ok=True)

        boundary = Boundary()

        voronoi_df, _, _, _, _ = generate_voronoi(
            data,
            boundary=boundary,
            uid="id",
            value_col="interest_column",
            output_pdf_path=output_pdf_path,
            geojson_path=output_geojson_path,
            choose_format=choose_format,
            pdf_title=pdf_title or base_filename,  # Use provided title or fallback to filename
            show_title=show_title  # Pass show_title to control title visibility
        )

        if voronoi_df is None:
            raise ValueError("Failed to generate Voronoi diagram due to insufficient data.")

        return {"pdf_path": output_pdf_path, "geojson_path": output_geojson_path}
    
    except Exception as e:
        raise ValueError(f"Failed to generate Voronoi diagram: {str(e)}")
