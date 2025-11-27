import os
from app.utils.file_handler import read_file
from app.utils.pdf_generator import generate_pdf
from reportlab.pdfgen import canvas
from app.config import PDF_PAGE_SIZE, PDF_FONT, PDF_FONT_SIZE

# PDF generation logic
def generate_pdf_from_data(data, output_file):
    c = canvas.Canvas(output_file, pagesize=PDF_PAGE_SIZE)
    c.setFont(PDF_FONT, PDF_FONT_SIZE)

# Async PDF processing
async def process_pdf(file, selected_columns=None, pdf_title: str = None, show_title: bool = True):
    try:
        data = read_file(file)

        # Validate data
        if data.empty:
            raise ValueError("The uploaded file is empty.")

        # Filter columns if specified
        if selected_columns:
            missing_cols = [col for col in selected_columns if col not in data.columns]
            if missing_cols:
                raise ValueError(f"Columns not found: {', '.join(missing_cols)}")
            data = data[selected_columns]

        # Define output path based on the input file's name
        output_path = f"generated_pdfs/{file.filename.replace('.csv', '').replace('.xlsx', '')}.pdf"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Generate PDF
        generate_pdf(data, output_path, pdf_title=pdf_title, show_title=show_title)

        return output_path  # Return only the path as a string
    except Exception as e:
        raise ValueError(f"Failed to generate PDF: {str(e)}")
