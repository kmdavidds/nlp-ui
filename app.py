"""
Thesis Correction Tool - Main Streamlit Application

A web application for analyzing Indonesian thesis documents for discourse
and coherence errors using LLM.
"""

import streamlit as st
import time
from utils.document_parser import parse_document, get_document_info, DocumentParsingError
from utils.llm_client import (
    analyze_document, 
    InvalidAPIKeyError, 
    NetworkError, 
    RateLimitError, 
    ResponseParsingError,
    LLMError
)
from utils.output_handler import (
    errors_to_dataframe,
    dataframe_to_csv,
    dataframe_to_excel,
    generate_summary_stats,
    format_summary_text,
    get_download_filename
)
from utils.prompts import ERROR_TYPE_DESCRIPTIONS

# Page configuration
st.set_page_config(
    page_title="Thesis Correction Tool",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'parsed_document' not in st.session_state:
    st.session_state.parsed_document = None
if 'document_info' not in st.session_state:
    st.session_state.document_info = None
if 'corrections' not in st.session_state:
    st.session_state.corrections = None
if 'processing' not in st.session_state:
    st.session_state.processing = False
if 'uploaded_filename' not in st.session_state:
    st.session_state.uploaded_filename = None


def reset_state():
    """Reset all session state variables."""
    st.session_state.parsed_document = None
    st.session_state.document_info = None
    st.session_state.corrections = None
    st.session_state.processing = False
    st.session_state.uploaded_filename = None


# Sidebar
with st.sidebar:
    st.header("⚙️ Pengaturan")
    
    # API Key input
    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        help="Masukkan API key dari OpenRouter. Dapatkan di https://openrouter.ai/keys"
    )
    
    st.markdown("---")
    
    # Processing mode selection
    st.subheader("Mode Pemrosesan")
    processing_mode = st.radio(
        "Pilih mode:",
        options=["chunked", "full"],
        format_func=lambda x: "Chunked (5 halaman per bagian)" if x == "chunked" else "Full Document (seluruh dokumen)",
        help="Chunked mode direkomendasikan untuk dokumen besar (>50 halaman)"
    )
    
    st.markdown("---")
    
    # Information about error types
    st.subheader("ℹ️ Jenis Kesalahan")
    with st.expander("Lihat detail jenis kesalahan"):
        for error_type, description in ERROR_TYPE_DESCRIPTIONS.items():
            st.markdown(f"**{error_type.replace('_', ' ').title()}**")
            st.markdown(f"_{description}_")
            st.markdown("")
    
    st.markdown("---")
    
    # Privacy notice
    with st.expander("🔒 Privasi & Keamanan"):
        st.markdown("""
        - API key tidak disimpan secara permanen
        - Dokumen diproses di memori
        - Data dikirim ke OpenRouter API
        - Tidak ada data yang disimpan di server
        """)

# Main content
st.markdown('<div class="main-header">📄 Thesis Correction Tool</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Alat Koreksi Tesis - Analisis Kesalahan Wacana dan Koherensi (Bahasa Indonesia)</div>', unsafe_allow_html=True)

# File upload section
st.subheader("1️⃣ Upload Dokumen Tesis")

uploaded_file = st.file_uploader(
    "Pilih file PDF atau DOCX",
    type=['pdf', 'docx'],
    help="Upload dokumen tesis dalam format PDF atau DOCX (maksimal 50MB)",
    on_change=reset_state
)

if uploaded_file is not None:
    # Store filename
    st.session_state.uploaded_filename = uploaded_file.name
    
    # Show file info
    file_size_mb = uploaded_file.size / (1024 * 1024)
    file_type = uploaded_file.name.split('.')[-1].upper()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Nama File", uploaded_file.name)
    with col2:
        st.metric("Ukuran", f"{file_size_mb:.2f} MB")
    with col3:
        st.metric("Tipe", file_type)
    
    # Check file size
    if file_size_mb > 50:
        st.error("⚠️ Ukuran file terlalu besar. Maksimal 50MB.")
        st.stop()
    
    # Parse document button
    if st.session_state.parsed_document is None:
        if st.button("📖 Parse Dokumen"):
            with st.spinner("Parsing dokumen... Mohon tunggu."):
                try:
                    # Parse document
                    pages_data = parse_document(
                        file_obj=uploaded_file,
                        file_type=file_type.lower()
                    )
                    
                    # Get document info
                    doc_info = get_document_info(pages_data)
                    
                    # Store in session state
                    st.session_state.parsed_document = pages_data
                    st.session_state.document_info = doc_info
                    
                    st.success(f"✅ Dokumen berhasil diparsing! Ditemukan {doc_info['total_pages']} halaman.")
                    st.rerun()
                
                except DocumentParsingError as e:
                    st.error(f"❌ Gagal parsing dokumen: {str(e)}")
                except Exception as e:
                    st.error(f"❌ Error tidak terduga: {str(e)}")
    
    # Show document info if parsed
    if st.session_state.parsed_document is not None:
        st.success(f"✅ Dokumen siap dianalisis ({st.session_state.document_info['total_pages']} halaman)")
        
        # Show document statistics
        with st.expander("📊 Informasi Dokumen"):
            info = st.session_state.document_info
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Halaman", info['total_pages'])
            with col2:
                st.metric("Total Kata", f"{info['total_words']:,}")
            with col3:
                st.metric("Total Karakter", f"{info['total_chars']:,}")
            with col4:
                st.metric("Halaman Kosong", len(info['empty_pages']))
            
            if info['empty_pages']:
                st.warning(f"⚠️ Halaman kosong terdeteksi: {', '.join(map(str, info['empty_pages']))}")
        
        st.markdown("---")
        
        # Analysis section
        st.subheader("2️⃣ Analisis Dokumen")
        
        # Check if API key is provided
        if not api_key or not api_key.strip():
            st.warning("⚠️ Masukkan OpenRouter API key di sidebar untuk melanjutkan.")
        else:
            # Analyze button
            analyze_button = st.button(
                "🔍 Analisis Dokumen",
                disabled=st.session_state.processing,
                help="Klik untuk memulai analisis kesalahan wacana dan koherensi"
            )
            
            if analyze_button:
                st.session_state.processing = True
                
                # Progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def update_progress(current, total):
                    """Callback for progress updates."""
                    progress = (current / total) if total > 0 else 0
                    progress_bar.progress(progress)
                    
                    if processing_mode == "chunked":
                        status_text.text(f"Memproses chunk {current}/{total}...")
                    else:
                        status_text.text(f"Menganalisis dokumen...")
                
                try:
                    # Analyze document
                    start_time = time.time()
                    
                    errors = analyze_document(
                        api_key=api_key,
                        pages_data=st.session_state.parsed_document,
                        processing_mode=processing_mode,
                        chunk_size=5,
                        progress_callback=update_progress
                    )
                    
                    elapsed_time = time.time() - start_time
                    
                    # Convert to DataFrame
                    df = errors_to_dataframe(errors)
                    st.session_state.corrections = df
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()
                    
                    # Show success message
                    if len(errors) > 0:
                        st.success(f"✅ Analisis selesai! Ditemukan {len(errors)} kesalahan dalam {elapsed_time:.1f} detik.")
                    else:
                        st.info("ℹ️ Tidak ditemukan kesalahan dalam dokumen ini.")
                    
                    st.session_state.processing = False
                    st.rerun()
                
                except InvalidAPIKeyError as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ {str(e)}")
                    if st.button("🔄 Coba Lagi"):
                        st.session_state.processing = False
                        st.rerun()
                    st.session_state.processing = False
                
                except RateLimitError as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ {str(e)}")
                    if st.button("🔄 Coba Lagi"):
                        st.session_state.processing = False
                        st.rerun()
                    st.session_state.processing = False
                
                except NetworkError as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ {str(e)}")
                    if st.button("🔄 Coba Lagi"):
                        st.session_state.processing = False
                        st.rerun()
                    st.session_state.processing = False
                
                except ResponseParsingError as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ {str(e)}")
                    if st.button("🔄 Coba Lagi"):
                        st.session_state.processing = False
                        st.rerun()
                    st.session_state.processing = False
                
                except LLMError as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ Error LLM: {str(e)}")
                    if st.button("🔄 Coba Lagi"):
                        st.session_state.processing = False
                        st.rerun()
                    st.session_state.processing = False
                
                except Exception as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ Error tidak terduga: {str(e)}")
                    if st.button("🔄 Coba Lagi"):
                        st.session_state.processing = False
                        st.rerun()
                    st.session_state.processing = False

# Results section
if st.session_state.corrections is not None:
    st.markdown("---")
    st.subheader("3️⃣ Hasil Analisis")
    
    df = st.session_state.corrections
    
    # Generate and display summary
    stats = generate_summary_stats(df)
    summary_text = format_summary_text(stats)
    
    st.markdown(summary_text)
    
    if not df.empty:
        st.markdown("---")
        
        # Display results table
        st.subheader("📋 Tabel Kesalahan")
        st.dataframe(
            df,
            width='stretch',
            height=400
        )
        
        st.markdown("---")
        
        # Download section
        st.subheader("4️⃣ Download Hasil")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV download
            csv_data = dataframe_to_csv(df)
            csv_filename = get_download_filename(st.session_state.uploaded_filename, 'csv')
            
            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data,
                file_name=csv_filename,
                mime="text/csv",
                help="Download hasil analisis dalam format CSV"
            )
        
        with col2:
            # Excel download
            excel_data = dataframe_to_excel(df)
            excel_filename = get_download_filename(st.session_state.uploaded_filename, 'xlsx')
            
            st.download_button(
                label="⬇️ Download XLSX",
                data=excel_data,
                file_name=excel_filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                help="Download hasil analisis dalam format Excel dengan formatting"
            )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p>Thesis Correction Tool v0.1.0</p>
    <p>Menggunakan OpenRouter API dengan model tngtech/deepseek-r1t2-chimera:free</p>
    <p>Untuk masalah atau saran, hubungi developer Anda.</p>
</div>
""", unsafe_allow_html=True)
