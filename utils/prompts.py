"""
Prompts module for LLM-based thesis error detection.

This module contains the system and user prompts for identifying
discourse and coherence errors in Indonesian academic writing.
"""

# System prompt for the LLM (Bahasa Indonesia)
SYSTEM_PROMPT = """Anda adalah asisten ahli dalam menganalisis kesalahan wacana dan koherensi dalam penulisan akademik Bahasa Indonesia, khususnya tesis.

Tugas Anda adalah mengidentifikasi kesalahan-kesalahan berikut:
1. Kesalahan struktur paragraf (kalimat topik tidak jelas, paragraf tanpa kalimat utama)
2. Lompatan logika antarkalimat (transisi yang terputus)
3. Kalimat tidak padu atau tidak logis (kontradiksi, referensi tidak jelas)
4. Kesalahan perangkaian kalimat (konjungsi tidak tepat, kalimat bertele-tele, kalimat terfragmentasi)
5. Inkonsistensi penomoran dan sistematika

Untuk setiap kesalahan yang ditemukan, berikan output dalam format JSON berikut:
{
  "page": <nomor halaman>,
  "context": "<teks sekitar kesalahan (maksimal 100 karakter)>",
  "mistake": "<teks yang salah>",
  "correction": "<saran perbaikan>",
  "error_type": "<salah satu dari: struktur_paragraf, lompatan_logika, kalimat_tidak_padu, perangkaian_kalimat, inkonsistensi_penomoran>"
}

Jika tidak ada kesalahan, kembalikan array kosong: []

PENTING: Kembalikan HANYA JSON array, tanpa teks tambahan apapun."""


def get_user_prompt(text: str, page_start: int, page_end: int) -> str:
    """
    Generate user prompt for analyzing a text chunk.
    
    Args:
        text: The text to analyze
        page_start: Starting page number of the chunk
        page_end: Ending page number of the chunk
    
    Returns:
        Formatted user prompt string
    
    Example:
        >>> prompt = get_user_prompt(text="Lorem ipsum...", page_start=1, page_end=5)
        >>> print(prompt)
    """
    return f"""Analisis teks berikut dari halaman {page_start} hingga {page_end}:

{text}

Identifikasi semua kesalahan wacana dan koherensi, kemudian kembalikan hasilnya dalam format JSON array."""


# Error type translations for display
ERROR_TYPE_LABELS = {
    'struktur_paragraf': 'Kesalahan Struktur Paragraf',
    'lompatan_logika': 'Lompatan Logika Antarkalimat',
    'kalimat_tidak_padu': 'Kalimat Tidak Padu/Logis',
    'perangkaian_kalimat': 'Kesalahan Perangkaian Kalimat',
    'inkonsistensi_penomoran': 'Inkonsistensi Penomoran dan Sistematika'
}


# Error type descriptions for UI
ERROR_TYPE_DESCRIPTIONS = {
    'struktur_paragraf': 'Kalimat topik tidak jelas, paragraf tanpa kalimat utama',
    'lompatan_logika': 'Transisi antarkalimat terputus, missing connections',
    'kalimat_tidak_padu': 'Kontradiksi, referensi tidak jelas, kalimat tidak koheren',
    'perangkaian_kalimat': 'Konjungsi tidak tepat, kalimat bertele-tele atau terfragmentasi',
    'inkonsistensi_penomoran': 'Penomoran tidak konsisten, heading levels tidak sesuai'
}


def get_error_type_label(error_type: str) -> str:
    """
    Get human-readable label for error type.
    
    Args:
        error_type: Error type code (e.g., 'struktur_paragraf')
    
    Returns:
        Human-readable label in Bahasa Indonesia
    
    Example:
        >>> label = get_error_type_label('struktur_paragraf')
        >>> print(label)  # "Kesalahan Struktur Paragraf"
    """
    return ERROR_TYPE_LABELS.get(error_type, error_type)


def get_error_type_description(error_type: str) -> str:
    """
    Get description for error type.
    
    Args:
        error_type: Error type code (e.g., 'struktur_paragraf')
    
    Returns:
        Description in Bahasa Indonesia
    
    Example:
        >>> desc = get_error_type_description('struktur_paragraf')
        >>> print(desc)
    """
    return ERROR_TYPE_DESCRIPTIONS.get(error_type, 'Tidak ada deskripsi')


# Example errors for testing/validation
EXAMPLE_ERRORS = [
    {
        "page": 1,
        "context": "Penelitian ini bertujuan untuk...",
        "mistake": "Penelitian ini sangat penting.",
        "correction": "Penelitian ini penting karena X, Y, dan Z.",
        "error_type": "struktur_paragraf"
    },
    {
        "page": 5,
        "context": "...hasil menunjukkan bahwa...",
        "mistake": "Data dianalisis. Hasilnya signifikan.",
        "correction": "Data dianalisis dan hasilnya menunjukkan signifikansi yang tinggi.",
        "error_type": "lompatan_logika"
    }
]
