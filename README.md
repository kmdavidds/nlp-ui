# Thesis Correction Tool

Alat analisis kesalahan wacana dan koherensi untuk tesis berbahasa Indonesia menggunakan LLM (Large Language Model) melalui OpenRouter API.

## Fitur Utama

- **Upload Dokumen**: Mendukung format PDF dan DOCX
- **Analisis Otomatis**: Mendeteksi 5 kategori kesalahan wacana dan koherensi
- **Mode Pemrosesan Fleksibel**: Pilih antara full document atau chunked processing
- **Progress Tracking**: Indikator progres real-time untuk dokumen besar
- **Export Hasil**: Download hasil analisis dalam format CSV atau XLSX
- **UI Intuitif**: Antarmuka berbahasa Indonesia yang mudah digunakan

## Jenis Kesalahan yang Terdeteksi

1. **Kesalahan Struktur Paragraf**
   - Kalimat topik tidak jelas
   - Paragraf tanpa kalimat utama

2. **Lompatan Logika Antarkalimat**
   - Transisi yang terputus
   - Missing connections

3. **Kalimat Tidak Padu/Logis**
   - Kontradiksi
   - Referensi tidak jelas

4. **Kesalahan Perangkaian Kalimat**
   - Konjungsi tidak tepat
   - Kalimat bertele-tele atau terfragmentasi

5. **Inkonsistensi Penomoran dan Sistematika**
   - Penomoran tidak konsisten
   - Heading levels tidak sesuai

## Instalasi

### Persyaratan

- Python 3.8 atau lebih tinggi
- Conda (opsional, direkomendasikan)
- OpenRouter API key

### Langkah Instalasi

1. **Clone repository atau download source code**

```bash
cd nlp-ui
```

2. **Buat virtual environment (menggunakan Conda)**

```bash
conda create -n thesis-correction python=3.11
conda activate thesis-correction
```

Atau menggunakan venv:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

atau menggunakan conda:

```bash
conda install streamlit pandas requests openpyxl python-dotenv
pip install pdfplumber python-docx
```

## Konfigurasi

### Mendapatkan OpenRouter API Key

1. Kunjungi [OpenRouter](https://openrouter.ai/)
2. Buat akun atau login
3. Pergi ke [API Keys](https://openrouter.ai/keys)
4. Generate API key baru
5. Simpan API key dengan aman

### Environment Variables (Opsional)

Copy file `.env.example` menjadi `.env`:

```bash
cp .env.example .env
```

Edit `.env` dan masukkan konfigurasi Anda (opsional):

```env
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=tngtech/deepseek-r1t2-chimera:free
CHUNK_SIZE=5
API_DELAY_SECONDS=2.5
MAX_RETRIES=3
MAX_FILE_SIZE_MB=50
```

**Note**: API key juga bisa diinput langsung di UI aplikasi.

## Cara Penggunaan

### Menjalankan Aplikasi

```bash
streamlit run app.py
```

Aplikasi akan terbuka di browser pada `http://localhost:8501`

### Workflow Analisis

1. **Masukkan API Key**
   - Di sidebar, masukkan OpenRouter API key Anda
   - Key tidak akan disimpan secara permanen

2. **Pilih Mode Pemrosesan**
   - **Chunked**: Untuk dokumen besar (>50 halaman)
     - Memproses 5 halaman per bagian
     - Menampilkan progress bar
   - **Full Document**: Untuk dokumen kecil (<50 halaman)
     - Memproses seluruh dokumen sekaligus
     - Lebih cepat tapi risiko token limit

3. **Upload Dokumen**
   - Klik "Browse files" atau drag & drop
   - Format: PDF atau DOCX
   - Maksimal: 50MB

4. **Parse Dokumen**
   - Klik "📖 Parse Dokumen"
   - Aplikasi akan mengekstrak teks dengan metadata halaman
   - Informasi dokumen akan ditampilkan

5. **Analisis**
   - Klik "🔍 Analisis Dokumen"
   - Tunggu proses analisis selesai
   - Progress akan ditampilkan (mode chunked)

6. **Review Hasil**
   - Lihat ringkasan kesalahan
   - Browse tabel hasil analisis
   - Statistik kesalahan per jenis

7. **Download Hasil**
   - **CSV**: Format sederhana untuk spreadsheet
   - **XLSX**: Format Excel dengan formatting (bold header, zebra striping, dll)

## Struktur Output

### Format Tabel

| Column | Deskripsi |
|--------|-----------|
| Page | Nomor halaman tempat kesalahan ditemukan |
| Context | Konteks sekitar kesalahan (max 100 karakter) |
| Mistake | Teks yang salah |
| Correction | Saran perbaikan |
| Error Type | Kategori kesalahan |

### Contoh Output

```
Page | Context                          | Mistake                 | Correction              | Error Type
-----|----------------------------------|-------------------------|-------------------------|---------------------------
5    | ...penelitian ini bertujuan...  | Penelitian ini penting. | Penelitian ini penting  | Kesalahan Struktur Paragraf
                                                                    karena X, Y, dan Z.
12   | ...hasil menunjukkan bahwa...   | Data dianalisis.        | Data dianalisis dan     | Lompatan Logika Antarkalimat
                                        Hasilnya signifikan.     hasilnya menunjukkan...
```

## Troubleshooting

### Error: "Invalid API key"

- Pastikan API key benar
- Cek apakah key masih aktif di OpenRouter
- Pastikan tidak ada spasi di awal/akhir key

### Error: "Rate limit exceeded"

- Aplikasi akan otomatis retry dengan delay
- Gunakan mode chunked untuk mengurangi beban
- Tunggu beberapa menit sebelum retry

### Error: "Failed to parse PDF"

- Pastikan PDF bukan hasil scan (harus memiliki text layer)
- Cek apakah PDF tidak terproteksi password
- Coba convert ke DOCX jika masalah berlanjut

### Error: "LLM returned invalid format"

- Model mungkin overloaded, coba lagi
- Dokumen terlalu kompleks, coba mode chunked
- Gunakan chunk size lebih kecil

### Dokumen Terlalu Lambat Diproses

- Gunakan mode **Chunked** untuk dokumen >50 halaman
- Estimasi: ~2-3 detik per chunk (5 halaman)
- Dokumen 100 halaman ≈ 3-4 menit

## Keamanan dan Privasi

- **API Key**: Disimpan hanya di session state (tidak persisten)
- **Dokumen**: Diproses di memori, tidak disimpan ke disk
- **Data**: Dikirim ke OpenRouter API untuk analisis
- **Logging**: Tidak ada logging konten dokumen

**Peringatan**: Data dokumen akan dikirim ke OpenRouter API. Jangan upload dokumen yang sangat sensitif atau rahasia.

## Teknologi yang Digunakan

- **Frontend**: Streamlit
- **Document Parsing**: pdfplumber, python-docx
- **LLM**: OpenRouter API (model: tngtech/deepseek-r1t2-chimera:free)
- **Data Processing**: pandas
- **Export**: openpyxl (Excel formatting)

## Batasan

- Maksimal ukuran file: 50MB
- Model gratis memiliki rate limiting
- Akurasi deteksi tergantung pada kualitas model LLM
- DOCX tidak memiliki page breaks eksplisit (estimasi berdasarkan karakter)

## Development

### Struktur Project

```
nlp-ui/
├── app.py                      # Main Streamlit app
├── utils/
│   ├── __init__.py
│   ├── document_parser.py      # PDF/DOCX parsing
│   ├── llm_client.py           # OpenRouter integration
│   ├── output_handler.py       # CSV/XLSX export
│   └── prompts.py              # LLM prompts
├── requirements.txt
├── .env.example
├── .gitignore
├── PLAN.md                     # Project plan
└── README.md                   # This file
```

### Running Tests

```bash
pytest tests/
```

### Code Style

```bash
# Format code
black .

# Lint code
flake8 .
```

## Roadmap

- [ ] Batch processing multiple files
- [ ] Interactive correction acceptance/rejection
- [ ] Export with tracked changes (Word)
- [ ] Multi-language support
- [ ] Correction history
- [ ] Advanced statistics and visualizations

## Kontribusi

Kontribusi sangat diterima! Silakan:

1. Fork repository
2. Buat branch untuk fitur baru (`git checkout -b feature/AmazingFeature`)
3. Commit perubahan (`git commit -m 'Add some AmazingFeature'`)
4. Push ke branch (`git push origin feature/AmazingFeature`)
5. Buat Pull Request

## Lisensi

Project ini dibuat untuk keperluan akademis.

## Support

Jika ada masalah atau pertanyaan:

1. Check [PLAN.md](PLAN.md) untuk detail implementasi
2. Review error messages di aplikasi
3. Hubungi developer

## Acknowledgments

- [Streamlit](https://streamlit.io/) untuk framework web app
- [OpenRouter](https://openrouter.ai/) untuk akses LLM API
- DeepSeek untuk model R1-T2-Chimera

---

**Version**: 0.1.0  
**Last Updated**: December 2024
