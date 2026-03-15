# DDR Report Builder - System Overview

## Architecture

The DDR Report Builder is an AI-powered system that converts technical inspection and thermal reports into structured Detailed Diagnostic Reports (DDR).

### Components

1. **Ingestion Module** (`ingest.py`)
   - Extracts text from PDFs, images, CSV, Excel, and text files
   - Extracts images from PDF documents using PyMuPDF
   - Performs OCR on scanned documents using Tesseract
   - Returns structured data: texts, tables, and images

2. **AI Processor** (`ai_processor.py`)
   - Uses OpenAI GPT models for intelligent extraction
   - Structures information into property issues, area observations, thermal readings
   - Synthesizes complete DDR structure with recommendations
   - Matches images to relevant observations
   - Includes fallback methods for when AI is unavailable

3. **Report Generator** (`generate.py`)
   - Creates Markdown-formatted DDR reports
   - Implements all 7 required sections:
     1. Property Issue Summary
     2. Area-wise Observations (with embedded images)
     3. Probable Root Cause
     4. Severity Assessment
     5. Recommended Actions
     6. Additional Notes
     7. Missing or Unclear Information
   - Handles image embedding with correct relative paths

4. **Runner** (`runner.py`)
   - Main entry point and workflow orchestrator
   - Handles command-line arguments
   - Manages the complete pipeline: ingestion → AI processing → report generation
   - Supports both AI and rule-based (fallback) modes

5. **Extraction Module** (`extract.py`)
   - Rule-based fallback extraction
   - Keyword-based observation detection
   - Location inference from text patterns

## Workflow

```
Input Documents (PDF, CSV, Images)
    ↓
[Ingestion]
    ├─ Text Extraction (PDF, OCR)
    ├─ Table Parsing (CSV, Excel)
    └─ Image Extraction (PDF)
    ↓
[AI Processing]
    ├─ Extract & Structure Information
    ├─ Synthesize DDR Structure
    └─ Match Images to Observations
    ↓
[Report Generation]
    ├─ Format Markdown
    ├─ Embed Images
    └─ Generate All Sections
    ↓
Output: DDR Report (Markdown)
```

## Key Features

### AI-Powered Intelligence
- Understands context and relationships between inspection and thermal data
- Identifies conflicts and missing information
- Generates client-friendly recommendations
- Handles ambiguous or incomplete data gracefully

### Image Handling
- Extracts images directly from PDF documents
- Matches images to relevant observations
- Embeds images in appropriate sections of the report
- Maintains proper relative paths for markdown rendering

### Robustness
- Fallback mode when AI is unavailable
- Error handling at each stage
- Handles missing or conflicting information explicitly
- Works with various document formats

### Compliance
- Never invents facts not in source documents
- Explicitly mentions conflicts
- Uses "Not Available" for missing information
- Client-friendly language
- Generalizable to similar reports

## Usage Modes

### AI Mode (Default)
Requires OpenAI API key. Provides highest quality extraction and synthesis.

```powershell
python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md
```

### Fallback Mode
Uses rule-based extraction when AI is unavailable.

```powershell
python -m src.report_builder.runner --inputs inspection.pdf thermal.pdf --out report.md --no-ai
```

## Output Format

The generated DDR report is a Markdown file with:

- **Structured sections** matching the required format
- **Embedded images** in relevant observation sections
- **Tables** for severity counts and assessments
- **Clear formatting** for client readability
- **Metadata** including site, date, and generation timestamp

Images are saved in an `images/` subdirectory relative to the report file, with proper relative paths in the markdown.

## Dependencies

- **OpenAI**: For AI-powered extraction and synthesis
- **PyMuPDF (fitz)**: For PDF image extraction
- **pdfminer.six**: For PDF text extraction
- **pytesseract**: For OCR on scanned documents
- **Pillow**: For image processing
- **pandas**: For table data handling
- **openpyxl**: For Excel file support

## Error Handling

The system includes multiple layers of error handling:

1. **Ingestion errors**: Falls back to OCR if text extraction fails
2. **AI errors**: Falls back to rule-based extraction
3. **Image errors**: Continues without images if extraction fails
4. **Missing data**: Explicitly marked as "Not Available"

## Extensibility

The system is designed to be extensible:

- Easy to add new document formats in `ingest.py`
- AI prompts can be customized in `ai_processor.py`
- Report format can be modified in `generate.py`
- New extraction rules can be added to `extract.py`

## Testing

Basic tests are included in `tests/test_pipeline.py`. The system can be tested with sample documents to verify end-to-end functionality.
