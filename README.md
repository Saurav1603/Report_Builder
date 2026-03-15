# DDR Report Builder - AI-Powered Detailed Diagnostic Report Generation

An intelligent system that converts technical inspection and thermal reports into structured, client-ready Detailed Diagnostic Reports (DDR).

## Features

- **AI-Powered Extraction**: Uses OpenAI GPT models to intelligently extract and structure information from inspection documents
- **Multi-Format Support**: Processes PDF, TXT, CSV, Excel, DOCX, and image files
- **Image Extraction**: Automatically extracts images from PDFs and matches them to relevant observations
- **Intelligent Synthesis**: Combines inspection and thermal data, handles conflicts, and identifies missing information
- **Structured Output**: Generates comprehensive DDR reports with all required sections:
  1. Property Issue Summary
  2. Area-wise Observations (with supporting images)
  3. Probable Root Cause
  4. Severity Assessment
  5. Recommended Actions
  6. Additional Notes
  7. Missing or Unclear Information

## Requirements

- Python 3.9+
- OpenAI API key (set as `OPENAI_API_KEY` environment variable or pass via `--api-key`)
- Tesseract OCR (for scanned documents) - [Download for Windows](https://github.com/tesseract-ocr/tesseract)
- See `requirements.txt` for Python dependencies

## Installation

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Set up OpenAI API key:

```powershell
# Option 1: Environment variable (recommended)
$env:OPENAI_API_KEY = "your-api-key-here"

# Option 2: Pass via command line (see usage below)
```

## Usage

### Web dashboard (easiest)

Run the Flask app and open the dashboard in your browser:

```powershell
pip install flask
python app.py
```

Then go to **http://127.0.0.1:5000**. You can either:
- Check **Use project folder files** and click **Generate report** (uses `Main DDR.pdf`, `Sample Report.pdf`, `Thermal Images.pdf` in the project folder), or
- Upload three PDFs (Main DDR, Sample Report, Thermal Images) and click **Generate report**.

When done, use the **Download PDF** link to get the generated report.

### Basic Usage (CLI)

```powershell
python -m src.report_builder.runner --inputs "inspection.pdf" "thermal.pdf" --out report.md
```

### With Custom Metadata

```powershell
python -m src.report_builder.runner `
  --inputs "inspection.pdf" "thermal.pdf" `
  --out "Site_A_DDR.md" `
  --title "Site Inspection DDR" `
  --site "Building A - Floor 3"
```

### With API Key

```powershell
python -m src.report_builder.runner `
  --inputs "inspection.pdf" "thermal.pdf" `
  --out report.md `
  --api-key "your-api-key-here"
```

### Advanced Options

```powershell
python -m src.report_builder.runner `
  --inputs "inspection.pdf" "thermal.csv" `
  --out report.md `
  --model "gpt-4o" `
  --output-dir "./reports" `
  --no-images
```

### Command Line Arguments

- `--inputs`, `-i`: Input files (required) - inspection and thermal reports
- `--out`, `-o`: Output markdown file path (default: `report.md`)
- `--title`: Report title (default: "Detailed Diagnostic Report (DDR)")
- `--site`: Site name/location (default: "Site")
- `--api-key`: OpenAI API key (or set `OPENAI_API_KEY` env var)
- `--model`: OpenAI model to use (default: `gpt-4o-mini`)
- `--no-images`: Skip image extraction from PDFs
- `--output-dir`: Directory to save report and images

## Output Structure

The generated DDR report includes:

1. **Property Issue Summary**: Overview with severity counts
2. **Area-wise Observations**: Detailed observations grouped by area/location, with supporting images
3. **Probable Root Cause**: Analysis of likely causes for identified issues
4. **Severity Assessment**: Severity ratings with reasoning
5. **Recommended Actions**: Prioritized action items with timelines
6. **Additional Notes**: Any supplementary information
7. **Missing or Unclear Information**: Explicitly lists unavailable data

## How It Works

1. **Ingestion**: Extracts text, tables, and images from input documents
2. **AI Extraction**: Uses GPT models to structure information and identify:
   - Property issues and locations
   - Area-wise observations
   - Thermal readings and anomalies
   - Root causes and severity
3. **Synthesis**: Generates recommendations, assessments, and identifies conflicts/missing data
4. **Image Matching**: Matches extracted images to relevant observations
5. **Report Generation**: Creates a well-formatted Markdown report with embedded images

## Important Guidelines

The system follows strict rules:
- **No invention**: Never creates facts not present in source documents
- **Conflict handling**: Explicitly mentions conflicting information
- **Missing data**: Uses "Not Available" format for missing information
- **Client-friendly**: Uses simple language, avoids unnecessary jargon
- **Generalizable**: Works on similar inspection reports, not just specific files

## File Structure

```
Report_Builder/
├── src/
│   └── report_builder/
│       ├── __init__.py
│       ├── ingest.py          # Document ingestion and image extraction
│       ├── ai_processor.py     # AI-powered extraction and synthesis
│       ├── generate.py         # DDR report generation
│       ├── runner.py           # Main entry point
│       ├── extract.py          # Fallback extraction (rule-based)
│       └── utils.py            # Utility functions
├── tests/
│   └── test_pipeline.py
├── requirements.txt
└── README.md
```

## Notes

- **OCR**: Tesseract is required for scanned PDFs and images. Install from [GitHub](https://github.com/tesseract-ocr/tesseract)
- **API Costs**: Uses `gpt-4o-mini` by default for cost efficiency. Can be changed to `gpt-4o` for better quality
- **Image Handling**: Images are extracted to an `images/` subdirectory relative to the output file
- **Error Handling**: Falls back gracefully if AI processing fails

## Troubleshooting

**"OpenAI API key required" error:**
- Set `OPENAI_API_KEY` environment variable, or
- Use `--api-key` command line argument

**OCR not working:**
- Ensure Tesseract is installed and on PATH
- On Windows, add Tesseract installation directory to PATH

**Images not appearing:**
- Check that images were extracted (see console output)
- Ensure image paths in markdown are relative to the report file
- Images are saved in `images/` subdirectory

## License

This is a prototype system for evaluation purposes.
