# Thesis Correction Streamlit Application - Project Plan

## 1. Project Overview

**Purpose**: A Streamlit web application that analyzes Indonesian thesis documents (PDF/DOCX) for discourse and coherence errors using LLM, then presents corrections in a downloadable table format.

**Target Users**: Indonesian academic writers, thesis supervisors, students

**Tech Stack**: Python, Streamlit, OpenRouter API, pandas, document parsing libraries

---

## 2. Project Structure

```
nlp-ui/
├── app.py                      # Main Streamlit application
├── utils/
│   ├── __init__.py
│   ├── document_parser.py      # PDF/DOCX parsing with page tagging
│   ├── llm_client.py           # OpenRouter API integration
│   ├── output_handler.py       # CSV/XLSX export functionality
│   └── prompts.py              # LLM prompts (Bahasa Indonesia focused)
├── requirements.txt            # Python dependencies
├── .env.example               # Example environment variables
├── .gitignore                 # Git ignore file
├── README.md                  # Project documentation
└── PLAN.md                    # This plan document
```

---

## 3. Core Features

### 3.1 Document Upload & Parsing
- **Supported Formats**: PDF, DOCX
- **Parser Requirements**:
  - Extract text page-by-page
  - Maintain page number metadata
  - Handle multi-column layouts (if possible)
  - Preserve paragraph structure
  - Output format: `[{page: int, text: str}, ...]`

**Libraries**:
- PDF: `pdfplumber` (preferred for better text extraction)
- DOCX: `python-docx`

### 3.2 LLM Integration (OpenRouter)
- **Model**: `tngtech/deepseek-r1t2-chimera:free`
- **API Endpoint**: `https://openrouter.ai/api/v1/chat/completions`
- **Rate Limiting**: 2-3 second delay between API calls
- **Error Handling**: 
  - Network errors → show error message with retry button
  - Parsing errors → show error message with retry button
  - Token limits → inform user and suggest chunked processing

### 3.3 Processing Modes
**Option 1: Full Document**
- Send entire document text to LLM in one request
- Faster for small documents
- Risk: May hit token limits on large documents

**Option 2: Chunked Processing**
- Split document into 5-page chunks
- Process each chunk sequentially with delays
- Progress indicator shows "Processing pages X-Y of Z"
- Aggregate results from all chunks

### 3.4 Error Detection Focus (Bahasa Indonesia Only)

**Error Categories**:
1. **Kesalahan Struktur Paragraf** (Paragraph Structure Errors)
   - Kalimat topik tidak jelas (Unclear topic sentences)
   - Paragraf tanpa kalimat utama (Paragraphs without main sentences)

2. **Lompatan Logika Antarkalimat** (Logical Jumps Between Sentences)
   - Missing transitions
   - Non-sequitur statements

3. **Kalimat Tidak Padu/Logis** (Incoherent/Illogical Sentences)
   - Contradictory statements
   - Unclear references (pronouns without antecedents)

4. **Kesalahan Perangkaian Kalimat** (Sentence Linking Errors)
   - Improper conjunctions
   - Run-on sentences
   - Fragmented sentences

5. **Inkonsistensi Penomoran dan Sistematika** (Numbering Inconsistencies)
   - Skipped numbers in lists
   - Inconsistent heading levels
   - Mixed numbering systems

### 3.5 Output Format

**Table Columns**:
```
| Page | Context | Mistake | Correction | Error Type |
```

- **Page**: Integer (page number where error was found)
- **Context**: Brief surrounding text (~50-100 characters) to locate the mistake
- **Mistake**: The specific problematic text
- **Correction**: Suggested correction
- **Error Type**: Category from the 5 types above

**Export Formats**:
- CSV: Simple comma-separated values
- XLSX: Formatted Excel with:
  - Bold headers
  - Auto-fit columns
  - Alternating row colors
  - Freeze top row

---

## 4. UI/UX Design

### 4.1 Layout Structure

**Sidebar**:
- OpenRouter API Key input (password field, session state)
- Processing mode selector (radio buttons)
  - ○ Full Document
  - ○ Chunked (5 pages per chunk)

**Main Area**:
```
┌─────────────────────────────────────────────┐
│  Thesis Correction Tool                     │
│  (Alat Koreksi Tesis - Bahasa Indonesia)   │
├─────────────────────────────────────────────┤
│                                             │
│  📄 Upload Thesis (PDF or DOCX)            │
│  [Browse Files]                             │
│                                             │
│  ✓ document.pdf uploaded (1.2 MB, 45 pages)│
│                                             │
│  [🔍 Analyze Document]                      │
│                                             │
├─────────────────────────────────────────────┤
│  ⏳ Processing Progress                     │
│  ████████░░░░░░░░░░ 40% (Page 18/45)       │
│                                             │
├─────────────────────────────────────────────┤
│  📊 Results (12 errors found)               │
│  ┌───────────────────────────────────────┐ │
│  │ Page │ Context │ Mistake │ Correction │ │
│  ├──────┼─────────┼─────────┼───────────┤ │
│  │  5   │ ...text │ error   │ fix       │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  [⬇️ Download CSV] [⬇️ Download XLSX]       │
│                                             │
└─────────────────────────────────────────────┘
```

### 4.2 User Flow

1. User opens app
2. User enters OpenRouter API key in sidebar
3. User selects processing mode (full/chunked)
4. User uploads PDF or DOCX file
5. App shows file info (name, size, page count)
6. User clicks "Analyze Document" button
7. Progress bar appears (if chunked mode)
8. Results table displays when complete
9. User reviews corrections
10. User downloads as CSV or XLSX

### 4.3 Progress Indicators

**Full Document Mode**:
- Spinner with text: "🔍 Analyzing document... This may take 1-2 minutes"

**Chunked Mode**:
- Progress bar: `st.progress()`
- Status text: "Processing pages 11-15 of 45 (Chunk 3/9)"
- ETA estimate (optional, based on average chunk processing time)

---

## 5. LLM Prompt Design

### 5.1 System Prompt (Bahasa Indonesia)

```
Anda adalah asisten ahli dalam menganalisis kesalahan wacana dan koherensi dalam penulisan akademik Bahasa Indonesia, khususnya tesis.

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
```

### 5.2 User Prompt Template

```
Analisis teks berikut dari halaman {page_start} hingga {page_end}:

{text}

Identifikasi semua kesalahan wacana dan koherensi, kemudian kembalikan hasilnya dalam format JSON array.
```

### 5.3 Response Parsing

- Expected format: JSON array of error objects
- Fallback: If JSON parsing fails, attempt to extract structured data using regex
- Error handling: If extraction fails, log error and prompt user to retry

---

## 6. Implementation Phases

### Phase 1: Project Setup (1 day)
- [x] Create project structure
- [ ] Set up virtual environment
- [ ] Install dependencies
- [x] Create `.gitignore` and `.env.example`
- [ ] Initialize git repository

### Phase 2: Document Parsing (2-3 days)
- [ ] Implement PDF parser (`pdfplumber`)
- [ ] Implement DOCX parser (`python-docx`)
- [ ] Create page-tagged data structure
- [ ] Test with sample files (various sizes/formats)
- [ ] Handle edge cases (scanned PDFs, password-protected files)

### Phase 3: LLM Integration (2-3 days)
- [ ] Create OpenRouter client class
- [ ] Implement API request/response handling
- [ ] Add rate limiting (2-3 second delays)
- [ ] Implement retry logic with user-facing errors
- [ ] Parse LLM JSON responses
- [ ] Test with sample text chunks

### Phase 4: UI Development (3-4 days)
- [ ] Create basic Streamlit layout
- [ ] Add sidebar with API key input and mode selector
- [ ] Implement file uploader
- [ ] Add processing button and logic
- [ ] Implement progress indicators
- [ ] Display results table
- [ ] Style with custom CSS (optional)

### Phase 5: Output Handling (1-2 days)
- [ ] Aggregate corrections into pandas DataFrame
- [ ] Implement CSV export
- [ ] Implement XLSX export with formatting
- [ ] Add download buttons
- [ ] Test with various result sizes

### Phase 6: Testing & Refinement (2-3 days)
- [ ] End-to-end testing with real thesis documents
- [ ] Test edge cases (empty documents, no errors found, API failures)
- [ ] Performance testing (large documents, 100+ pages)
- [ ] UI/UX improvements based on testing
- [ ] Error message refinement
- [ ] Documentation (README, code comments)

### Phase 7: Deployment Preparation (1 day)
- [ ] Create comprehensive README
- [ ] Add usage instructions
- [ ] Document API key setup
- [ ] Create example screenshots
- [ ] Prepare deployment guide (Streamlit Cloud, local)

**Total Estimated Time**: 12-17 days

---

## 7. Dependencies

### 7.1 Core Dependencies

```txt
streamlit>=1.28.0
pdfplumber>=0.10.0
python-docx>=1.0.0
requests>=2.31.0
pandas>=2.0.0
openpyxl>=3.1.0
python-dotenv>=1.0.0
```

### 7.2 Development Dependencies

```txt
pytest>=7.4.0
black>=23.0.0
flake8>=6.0.0
```

### 7.3 Installation

```bash
pip install -r requirements.txt
```

---

## 8. Error Handling Strategy

### 8.1 Document Parsing Errors

**Scenarios**:
- Corrupted file
- Unsupported format
- Scanned PDF (no text layer)
- Password-protected file

**Solution**:
- Use `try-except` blocks around parsing logic
- Display friendly error messages with suggestions:
  - "Unable to parse PDF. Please ensure it's not scanned or password-protected."
- Log technical errors for debugging

### 8.2 API Errors

**Scenarios**:
- Invalid API key
- Network timeout
- Rate limiting (429 error)
- Model unavailable
- Unexpected response format

**Solution**:
```python
try:
    response = call_openrouter_api(text)
except InvalidAPIKeyError:
    st.error("❌ Invalid API key. Please check your OpenRouter API key.")
except NetworkError as e:
    st.error(f"❌ Network error: {e}. Please check your connection.")
    if st.button("🔄 Retry"):
        # Retry logic
except RateLimitError:
    st.warning("⚠️ Rate limit reached. Waiting 10 seconds...")
    time.sleep(10)
    # Retry automatically
except Exception as e:
    st.error(f"❌ Unexpected error: {e}")
    if st.button("🔄 Retry"):
        # Retry logic
```

### 8.3 Response Parsing Errors

**Scenarios**:
- LLM returns non-JSON response
- JSON missing required fields
- Malformed data

**Solution**:
```python
try:
    errors = json.loads(response_text)
    validate_error_structure(errors)
except json.JSONDecodeError:
    st.error("❌ LLM returned invalid format. Please try again.")
    if st.button("🔄 Retry"):
        # Retry logic
except ValidationError as e:
    st.warning(f"⚠️ Some results may be incomplete: {e}")
    # Continue with partial results
```

---

## 9. Configuration Management

### 9.1 Environment Variables

**`.env.example`**:
```env
# OpenRouter API Configuration
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=tngtech/deepseek-r1t2-chimera:free

# Processing Configuration
CHUNK_SIZE=5
API_DELAY_SECONDS=2.5
MAX_RETRIES=3
```

### 9.2 Session State Management

Store in `st.session_state`:
- `api_key`: User's OpenRouter API key
- `processing_mode`: "full" or "chunked"
- `uploaded_file`: File object
- `parsed_document`: Parsed text with page tags
- `corrections`: DataFrame of results
- `is_processing`: Boolean flag

---

## 10. Performance Considerations

### 10.1 Large Documents

**Problem**: 100+ page documents may take 5-10 minutes in chunked mode

**Solutions**:
- Default to chunked mode for documents > 50 pages
- Show estimated processing time based on page count
- Allow users to cancel processing
- Cache parsed documents to avoid re-parsing on retry

### 10.2 API Rate Limits

**Problem**: Free tier models may have strict rate limits

**Solutions**:
- 2.5 second delay between chunks (24 chunks/minute)
- Exponential backoff on rate limit errors
- Display rate limit info to users

### 10.3 Memory Usage

**Problem**: Loading large PDFs into memory

**Solutions**:
- Stream process pages instead of loading entire file
- Clear processed chunks from memory
- Use generators for page iteration

---

## 11. Testing Strategy

### 11.1 Unit Tests

**Components to test**:
- Document parsers (PDF/DOCX)
- LLM client (mock API responses)
- Output handlers (CSV/XLSX generation)
- Prompt templates

### 11.2 Integration Tests

**Scenarios**:
- End-to-end processing with sample documents
- API error handling with mocked failures
- Progress indicator updates

### 11.3 Manual Testing

**Test cases**:
- Upload various file formats (PDF, DOCX)
- Test with documents of different sizes (5, 20, 50, 100 pages)
- Test with documents containing no errors
- Test with invalid API keys
- Test network interruptions
- Test both processing modes

---

## 12. Security Considerations

### 12.1 API Key Handling

- Store API key only in session state (not persisted)
- Use `type="password"` for input field
- Never log API keys
- Clear API key on app restart

### 12.2 File Upload Security

- Validate file extensions (`.pdf`, `.docx` only)
- Check file size limits (e.g., max 50MB)
- Sanitize filenames before displaying
- Don't persist uploaded files to disk (use in-memory processing)

### 12.3 Data Privacy

- Process documents in memory only
- Don't log document content
- Warn users about sending data to external API
- Add privacy disclaimer in UI

---

## 13. Future Enhancements (Post-MVP)

### 13.1 Batch Processing
- Upload multiple thesis files
- Process in parallel or sequentially
- Combined results export

### 13.2 Correction History
- Save previous analyses
- Compare corrections over time
- Track improvement metrics

### 13.3 Interactive Corrections
- Accept/reject individual corrections
- Edit corrections before exporting
- Highlight corrections in original document

### 13.4 Additional Error Types
- Citation format errors
- Reference consistency
- Terminology consistency
- Formatting issues

### 13.5 Multi-language Support
- English discourse analysis
- Other languages

### 13.6 Advanced Export Options
- Word document with tracked changes
- PDF with annotations
- HTML report with statistics

---

## 14. Success Metrics

**MVP Completion Criteria**:
- [x] Successfully parses PDF and DOCX files
- [x] Extracts text with page numbers
- [x] Connects to OpenRouter API
- [x] Detects 5 categories of discourse errors
- [x] Displays results in table format
- [x] Exports to CSV and XLSX
- [x] Handles errors gracefully with retry options
- [x] Shows progress indicators
- [x] Works with documents up to 100 pages

**Quality Metrics**:
- Processing time < 3 minutes for 50-page document
- Error detection accuracy > 80% (requires manual validation)
- No crashes on valid file inputs
- Clear error messages for all failure scenarios

---

## 15. Documentation Requirements

### 15.1 README.md Structure

1. **Project Title & Description**
2. **Features**
3. **Installation**
   - Prerequisites
   - Dependencies
   - Setup steps
4. **Usage**
   - Getting OpenRouter API key
   - Running the app
   - Uploading documents
   - Understanding results
5. **Error Types Explained** (in Bahasa Indonesia)
6. **Troubleshooting**
7. **Contributing**
8. **License**

### 15.2 Code Documentation

- Docstrings for all functions and classes
- Inline comments for complex logic
- Type hints where appropriate
- Example usage in function docstrings

---

## 16. Deployment Options

### 16.1 Local Deployment

```bash
streamlit run app.py
```

**Pros**: Full control, no hosting costs
**Cons**: Requires Python environment, not accessible to non-technical users

### 16.2 Streamlit Cloud

**Pros**: Free hosting, easy deployment, shareable URL
**Cons**: Limited resources, API key management challenges

**Setup**:
1. Push code to GitHub
2. Connect Streamlit Cloud to repository
3. Configure secrets for API key (optional)
4. Deploy

### 16.3 Docker Deployment

**Pros**: Consistent environment, portable
**Cons**: Requires Docker knowledge

**Dockerfile**:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

---

## 17. Risk Assessment & Mitigation

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| OpenRouter API downtime | High | Low | Show clear error, save progress |
| Token limit exceeded | Medium | Medium | Force chunked mode for large docs |
| Poor error detection accuracy | High | Medium | Refine prompts through testing |
| Slow processing (large docs) | Medium | High | Set expectations, show progress |
| User uploads scanned PDF | Low | Medium | Detect and inform user |
| API key leakage | High | Low | Never log/persist keys |

---

## 18. Configuration Details

### 18.1 Processing Configuration
- **Chunk Size**: 5 pages per chunk
- **API Delay**: 2.5 seconds between requests
- **Max File Size**: 50MB recommended
- **Supported Extensions**: `.pdf`, `.docx`

### 18.2 LLM Configuration
- **Model**: `tngtech/deepseek-r1t2-chimera:free`
- **Temperature**: 0.3 (for consistency)
- **Max Tokens**: 4096 (adjust based on testing)

---

This plan serves as the blueprint for the Thesis Correction Streamlit Application. All implementation should follow this structure and adhere to the specified requirements.
