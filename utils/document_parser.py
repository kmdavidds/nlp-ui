"""
Document parser module for extracting text from PDF and DOCX files.

This module provides functions to parse thesis documents and extract text
with page number metadata for analysis.
"""

from typing import List, Dict, Optional
import pdfplumber
from docx import Document
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentParsingError(Exception):
    """Custom exception for document parsing errors."""
    pass


def parse_pdf(file_path: str = None, file_obj=None) -> List[Dict[str, any]]:
    """
    Parse a PDF file and extract text with page numbers.
    
    Args:
        file_path: Path to the PDF file (optional if file_obj is provided)
        file_obj: File-like object (e.g., from Streamlit uploader)
    
    Returns:
        List of dictionaries with format: [{'page': int, 'text': str}, ...]
    
    Raises:
        DocumentParsingError: If the PDF cannot be parsed
    
    Example:
        >>> pages = parse_pdf(file_path='thesis.pdf')
        >>> print(f"Found {len(pages)} pages")
        >>> print(f"First page: {pages[0]['text'][:100]}...")
    """
    pages_data = []
    
    try:
        # Open PDF using either file path or file object
        pdf_file = file_obj if file_obj else file_path
        
        with pdfplumber.open(pdf_file) as pdf:
            total_pages = len(pdf.pages)
            logger.info(f"Parsing PDF with {total_pages} pages")
            
            for page_num, page in enumerate(pdf.pages, start=1):
                # Extract text from page
                text = page.extract_text()
                
                # Check if text was extracted
                if text is None or text.strip() == "":
                    logger.warning(f"Page {page_num} appears to be empty or contains no text")
                    text = ""  # Use empty string instead of None
                
                pages_data.append({
                    'page': page_num,
                    'text': text.strip()
                })
                
                logger.debug(f"Extracted {len(text)} characters from page {page_num}")
        
        logger.info(f"Successfully parsed {len(pages_data)} pages from PDF")
        return pages_data
    
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
        raise DocumentParsingError(
            f"Unable to parse PDF file. Error: {str(e)}. "
            "Please ensure the file is not corrupted, password-protected, or scanned."
        )


def parse_docx(file_path: str = None, file_obj=None) -> List[Dict[str, any]]:
    """
    Parse a DOCX file and extract text with page numbers.
    
    Note: DOCX files don't have explicit page boundaries like PDFs.
    This function estimates pages based on content length and paragraph breaks.
    
    Args:
        file_path: Path to the DOCX file (optional if file_obj is provided)
        file_obj: File-like object (e.g., from Streamlit uploader)
    
    Returns:
        List of dictionaries with format: [{'page': int, 'text': str}, ...]
    
    Raises:
        DocumentParsingError: If the DOCX cannot be parsed
    
    Example:
        >>> pages = parse_docx(file_path='thesis.docx')
        >>> print(f"Found {len(pages)} estimated pages")
    """
    pages_data = []
    
    try:
        # Open DOCX using either file path or file object
        doc_file = file_obj if file_obj else file_path
        doc = Document(doc_file)
        
        # Extract all paragraphs
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        
        if not paragraphs:
            logger.warning("DOCX file contains no text")
            return [{'page': 1, 'text': ''}]
        
        # Estimate page breaks (approximately 500 words or 3000 characters per page)
        # This is a rough estimate as DOCX doesn't have explicit page info
        chars_per_page = 3000
        current_page_text = []
        current_page_chars = 0
        page_num = 1
        
        for para in paragraphs:
            para_length = len(para)
            
            # If adding this paragraph exceeds page limit, start new page
            if current_page_chars + para_length > chars_per_page and current_page_text:
                pages_data.append({
                    'page': page_num,
                    'text': '\n'.join(current_page_text)
                })
                current_page_text = [para]
                current_page_chars = para_length
                page_num += 1
            else:
                current_page_text.append(para)
                current_page_chars += para_length
        
        # Add the last page
        if current_page_text:
            pages_data.append({
                'page': page_num,
                'text': '\n'.join(current_page_text)
            })
        
        logger.info(f"Successfully parsed DOCX into {len(pages_data)} estimated pages")
        return pages_data
    
    except Exception as e:
        logger.error(f"Error parsing DOCX: {str(e)}")
        raise DocumentParsingError(
            f"Unable to parse DOCX file. Error: {str(e)}. "
            "Please ensure the file is not corrupted or password-protected."
        )


def parse_document(file_path: str = None, file_obj=None, file_type: str = None) -> List[Dict[str, any]]:
    """
    Parse a document (PDF or DOCX) and extract text with page numbers.
    
    This is a convenience function that automatically detects the file type
    and calls the appropriate parser.
    
    Args:
        file_path: Path to the document file
        file_obj: File-like object (e.g., from Streamlit uploader)
        file_type: File type ('pdf' or 'docx'). If not provided, inferred from file_path
    
    Returns:
        List of dictionaries with format: [{'page': int, 'text': str}, ...]
    
    Raises:
        DocumentParsingError: If the file type is unsupported or parsing fails
        ValueError: If neither file_path nor file_type is provided
    
    Example:
        >>> # With file path
        >>> pages = parse_document(file_path='thesis.pdf')
        >>> 
        >>> # With file object (e.g., from Streamlit)
        >>> uploaded_file = st.file_uploader("Upload file")
        >>> pages = parse_document(file_obj=uploaded_file, file_type='pdf')
    """
    # Determine file type
    if file_type is None:
        if file_path is None:
            raise ValueError("Either file_path or file_type must be provided")
        file_type = file_path.lower().split('.')[-1]
    
    file_type = file_type.lower().replace('.', '')
    
    logger.info(f"Parsing document of type: {file_type}")
    
    # Call appropriate parser
    if file_type == 'pdf':
        return parse_pdf(file_path=file_path, file_obj=file_obj)
    elif file_type in ['docx', 'doc']:
        return parse_docx(file_path=file_path, file_obj=file_obj)
    else:
        raise DocumentParsingError(
            f"Unsupported file type: {file_type}. "
            "Please upload a PDF or DOCX file."
        )


def get_document_info(pages_data: List[Dict[str, any]]) -> Dict[str, any]:
    """
    Get summary information about parsed document.
    
    Args:
        pages_data: List of page dictionaries from parse_document()
    
    Returns:
        Dictionary with document statistics:
        - total_pages: Number of pages
        - total_chars: Total character count
        - total_words: Estimated word count
        - avg_chars_per_page: Average characters per page
        - empty_pages: List of page numbers with no text
    
    Example:
        >>> pages = parse_document(file_path='thesis.pdf')
        >>> info = get_document_info(pages)
        >>> print(f"Document has {info['total_pages']} pages")
    """
    total_pages = len(pages_data)
    total_chars = sum(len(page['text']) for page in pages_data)
    total_words = sum(len(page['text'].split()) for page in pages_data)
    avg_chars = total_chars // total_pages if total_pages > 0 else 0
    empty_pages = [page['page'] for page in pages_data if not page['text'].strip()]
    
    return {
        'total_pages': total_pages,
        'total_chars': total_chars,
        'total_words': total_words,
        'avg_chars_per_page': avg_chars,
        'empty_pages': empty_pages
    }


def chunk_pages(pages_data: List[Dict[str, any]], chunk_size: int = 5) -> List[List[Dict[str, any]]]:
    """
    Split pages into chunks for processing.
    
    Args:
        pages_data: List of page dictionaries from parse_document()
        chunk_size: Number of pages per chunk (default: 5)
    
    Returns:
        List of chunks, where each chunk is a list of page dictionaries
    
    Example:
        >>> pages = parse_document(file_path='thesis.pdf')
        >>> chunks = chunk_pages(pages, chunk_size=5)
        >>> print(f"Split into {len(chunks)} chunks")
        >>> for i, chunk in enumerate(chunks):
        ...     print(f"Chunk {i+1}: pages {chunk[0]['page']}-{chunk[-1]['page']}")
    """
    chunks = []
    for i in range(0, len(pages_data), chunk_size):
        chunk = pages_data[i:i + chunk_size]
        chunks.append(chunk)
    
    logger.info(f"Split {len(pages_data)} pages into {len(chunks)} chunks of {chunk_size} pages")
    return chunks


def get_chunk_text(chunk: List[Dict[str, any]]) -> str:
    """
    Combine text from multiple pages in a chunk.
    
    Args:
        chunk: List of page dictionaries (a chunk from chunk_pages())
    
    Returns:
        Combined text from all pages in the chunk, with page markers
    
    Example:
        >>> chunks = chunk_pages(pages, chunk_size=5)
        >>> text = get_chunk_text(chunks[0])
        >>> print(text)
    """
    combined_text = []
    for page in chunk:
        # Add page marker for context
        combined_text.append(f"\n--- Halaman {page['page']} ---\n{page['text']}")
    
    return '\n'.join(combined_text)
