"""
Output handler module for exporting correction results.

This module provides functions to format and export error corrections
as CSV and Excel files.
"""

import pandas as pd
from io import BytesIO
from typing import List, Dict
import logging
from .prompts import get_error_type_label

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def errors_to_dataframe(errors: List[Dict[str, any]]) -> pd.DataFrame:
    """
    Convert list of errors to pandas DataFrame.
    
    Args:
        errors: List of error dictionaries from LLM analysis
    
    Returns:
        DataFrame with columns: Page, Context, Mistake, Correction, Error Type
    
    Example:
        >>> errors = [{'page': 1, 'context': '...', 'mistake': '...', ...}]
        >>> df = errors_to_dataframe(errors)
        >>> print(df.head())
    """
    if not errors:
        # Return empty DataFrame with correct columns
        return pd.DataFrame(columns=['Page', 'Context', 'Mistake', 'Correction', 'Error Type'])
    
    # Convert to DataFrame
    df = pd.DataFrame(errors)
    
    # Rename columns for better display
    df = df.rename(columns={
        'page': 'Page',
        'context': 'Context',
        'mistake': 'Mistake',
        'correction': 'Correction',
        'error_type': 'Error Type'
    })
    
    # Translate error types to readable labels
    df['Error Type'] = df['Error Type'].apply(get_error_type_label)
    
    # Sort by page number
    df = df.sort_values('Page')
    
    # Reset index
    df = df.reset_index(drop=True)
    
    logger.info(f"Created DataFrame with {len(df)} errors")
    return df


def dataframe_to_csv(df: pd.DataFrame) -> bytes:
    """
    Convert DataFrame to CSV bytes.
    
    Args:
        df: DataFrame with correction data
    
    Returns:
        CSV data as bytes (ready for download)
    
    Example:
        >>> df = errors_to_dataframe(errors)
        >>> csv_data = dataframe_to_csv(df)
        >>> # Can be used with Streamlit download button
    """
    logger.info(f"Converting DataFrame to CSV ({len(df)} rows)")
    return df.to_csv(index=False).encode('utf-8')


def dataframe_to_excel(df: pd.DataFrame) -> bytes:
    """
    Convert DataFrame to Excel bytes with formatting.
    
    Args:
        df: DataFrame with correction data
    
    Returns:
        Excel (XLSX) data as bytes (ready for download)
    
    Example:
        >>> df = errors_to_dataframe(errors)
        >>> excel_data = dataframe_to_excel(df)
        >>> # Can be used with Streamlit download button
    """
    logger.info(f"Converting DataFrame to Excel with formatting ({len(df)} rows)")
    
    # Create a BytesIO buffer
    buffer = BytesIO()
    
    # Create Excel writer
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        # Write DataFrame
        df.to_excel(writer, index=False, sheet_name='Corrections')
        
        # Get workbook and worksheet
        workbook = writer.book
        worksheet = writer.sheets['Corrections']
        
        # Format header row
        from openpyxl.styles import Font, PatternFill, Alignment
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        
        for cell in worksheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if cell.value:
                        cell_length = len(str(cell.value))
                        if cell_length > max_length:
                            max_length = cell_length
                except:
                    pass
            
            # Set width (with some padding)
            adjusted_width = min(max_length + 2, 50)  # Max width of 50
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Freeze top row
        worksheet.freeze_panes = 'A2'
        
        # Apply alternating row colors (zebra striping)
        light_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
        
        for row_idx, row in enumerate(worksheet.iter_rows(min_row=2), start=2):
            if row_idx % 2 == 0:
                for cell in row:
                    cell.fill = light_fill
        
        # Wrap text in Context, Mistake, and Correction columns
        for row in worksheet.iter_rows(min_row=2):
            for cell in row:
                if cell.column in [2, 3, 4]:  # Context, Mistake, Correction columns
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
    
    # Get the value from buffer
    excel_data = buffer.getvalue()
    
    logger.info("Excel file created successfully")
    return excel_data


def generate_summary_stats(df: pd.DataFrame) -> Dict[str, any]:
    """
    Generate summary statistics from error DataFrame.
    
    Args:
        df: DataFrame with correction data
    
    Returns:
        Dictionary with summary statistics:
        - total_errors: Total number of errors
        - errors_by_type: Count of errors by type
        - errors_by_page: Count of errors by page
        - pages_with_errors: Number of pages with errors
        - avg_errors_per_page: Average errors per page (with errors)
    
    Example:
        >>> df = errors_to_dataframe(errors)
        >>> stats = generate_summary_stats(df)
        >>> print(f"Total errors: {stats['total_errors']}")
        >>> print(f"Most common type: {stats['errors_by_type'].most_common(1)}")
    """
    from collections import Counter
    
    if df.empty:
        return {
            'total_errors': 0,
            'errors_by_type': Counter(),
            'errors_by_page': Counter(),
            'pages_with_errors': 0,
            'avg_errors_per_page': 0
        }
    
    total_errors = len(df)
    errors_by_type = Counter(df['Error Type'].tolist())
    errors_by_page = Counter(df['Page'].tolist())
    pages_with_errors = len(errors_by_page)
    avg_errors_per_page = total_errors / pages_with_errors if pages_with_errors > 0 else 0
    
    stats = {
        'total_errors': total_errors,
        'errors_by_type': errors_by_type,
        'errors_by_page': errors_by_page,
        'pages_with_errors': pages_with_errors,
        'avg_errors_per_page': round(avg_errors_per_page, 2)
    }
    
    logger.info(f"Generated summary stats: {total_errors} errors across {pages_with_errors} pages")
    return stats


def format_summary_text(stats: Dict[str, any]) -> str:
    """
    Format summary statistics as readable text.
    
    Args:
        stats: Statistics dictionary from generate_summary_stats()
    
    Returns:
        Formatted summary text in Bahasa Indonesia
    
    Example:
        >>> stats = generate_summary_stats(df)
        >>> summary = format_summary_text(stats)
        >>> print(summary)
    """
    if stats['total_errors'] == 0:
        return "Tidak ditemukan kesalahan dalam dokumen ini."
    
    lines = [
        f"**Ringkasan Analisis**",
        f"",
        f"- Total kesalahan ditemukan: **{stats['total_errors']}**",
        f"- Halaman dengan kesalahan: **{stats['pages_with_errors']}**",
        f"- Rata-rata kesalahan per halaman: **{stats['avg_errors_per_page']}**",
        f"",
        f"**Kesalahan Berdasarkan Jenis:**"
    ]
    
    # Add error types sorted by count
    for error_type, count in stats['errors_by_type'].most_common():
        lines.append(f"- {error_type}: **{count}**")
    
    return "\n".join(lines)


def get_download_filename(base_name: str, extension: str) -> str:
    """
    Generate filename for download.
    
    Args:
        base_name: Base name for the file (e.g., document name)
        extension: File extension ('csv' or 'xlsx')
    
    Returns:
        Formatted filename with timestamp
    
    Example:
        >>> filename = get_download_filename("thesis", "xlsx")
        >>> print(filename)  # "thesis_corrections_2024-01-15.xlsx"
    """
    from datetime import datetime
    
    # Clean base name (remove extension if present)
    if '.' in base_name:
        base_name = base_name.rsplit('.', 1)[0]
    
    # Generate timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d")
    
    # Create filename
    filename = f"{base_name}_corrections_{timestamp}.{extension}"
    
    return filename
