from reportlab.lib.pagesizes import landscape, A2
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from datetime import datetime
from reportlab.lib.units import inch
import pandas as pd
import os

def calculate_column_widths(data, available_width):
    max_lengths = [max(len(str(row[i])) + 2 for row in data) for i in range(len(data[0]))]
    total_required_width = sum(max_lengths)

    if total_required_width < available_width:
        extra_space = available_width - total_required_width
        col_widths = [max_length + (extra_space * max_length / total_required_width) for max_length in max_lengths]
    else:
        scaling_factor = available_width / total_required_width
        col_widths = [max_length * scaling_factor for max_length in max_lengths]

    return col_widths

def generate_pdf(data: pd.DataFrame, output_path: str, pdf_title: str = None, show_title: bool = True):
    # Create a PDF document in landscape mode with reduced margins
    pdf = SimpleDocTemplate(
        output_path,
        pagesize=landscape(A2),
        leftMargin=30,
        rightMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    # Add row numbers as a new column at the beginning of the DataFrame
    data.insert(0, 'Row Number', range(1, len(data) + 1))

    # Convert DataFrame to list of lists (including headers)
    data_list = [data.columns.tolist()] + data.fillna('').values.tolist()

    # Calculate available width and column widths
    available_width = pdf.width - pdf.leftMargin - pdf.rightMargin
    col_widths = calculate_column_widths(data_list, available_width)

    # Create table
    table = Table(
        data_list,
        colWidths=col_widths,
        hAlign='CENTER',
        rowHeights=15
    )

    # Apply table styles
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),  # Header background color
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),  # Header text color
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 6.5),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    # Heading style
    heading_style = ParagraphStyle(
        name='Heading',
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=12,
        alignment=1,  # Center-aligned
        textColor=colors.black,
        spaceAfter=10
    )

    # Centered italic style for footer
    centered_italic_style = ParagraphStyle(
        name='CenteredItalic',
        parent=getSampleStyleSheet()['Normal'],
        alignment=1,
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=12
    )

    # Use provided title or fallback to file name without extension
    if not pdf_title:
        # Remove file extension from the output path and use the filename as the title
        pdf_title = os.path.splitext(os.path.basename(output_path))[0]
    
    heading = [Paragraph(pdf_title, heading_style)]

    # Optionally add the title, or skip if show_title is False
    elements = heading if show_title else []
    elements += [Spacer(1, 0.2 * inch), table]

    # Build PDF content
    pdf.build(elements)

    return output_path
