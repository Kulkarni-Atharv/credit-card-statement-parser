# Credit Card Statement Parser

A Python-based tool for extracting key financial data from PDF credit card statements of multiple banks.

## Features

- Supports multiple bank statement formats:
  - **Axis Bank** (including Flipkart Axis Bank)
  - **HDFC Bank**
  - **SBI** (State Bank of India)
  - **ICICI Bank**
  - **DCB** (Dhanlaxmi Bank)
  - **Generic Parser** (for other banks with fuzzy matching)
- **Automatic bank detection** - No need to manually select the bank
- Extracts key information:
  - Card last 4 digits
  - Billing cycle dates
  - Payment due date
  - Total amount due
  - Minimum amount due
- Handles both text-based and scanned PDFs (with OCR)
- Exports data to JSON and CSV formats
- Modern Streamlit web interface with dark theme and glassmorphism design

## Requirements

- Python 3.10+
- Required Python packages (see requirements.txt)

### Basic Installation (Recommended)

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd credit-card-parser
   ```

2. Install basic Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

This will install the core functionality which supports:
- Text-based PDF parsing
- Multiple parsing methods for better compatibility
- Export to JSON/CSV
- Web interface

### Enhanced OCR Support (Optional)

For better support with scanned or image-based PDFs, you can install additional OCR capabilities:

1. Install OCR Python packages:
   ```bash
   pip install pytesseract pdf2image
   ```

2. Install Tesseract OCR (Optional):
   - Windows: Download and install from [Tesseract GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - Linux: `sudo apt-get install tesseract-ocr`
   - macOS: `brew install tesseract`

The application will work without OCR support but may have reduced capability with scanned documents.

## Usage

### Command Line Interface

Process statements using the CLI. Use module mode so Python recognizes the `src` package
and relative imports work correctly.

```powershell
python -m src.main --input .\samples --out .\output --export json csv --ocr
```

Options:
- `--input`: Directory containing PDF statements
- `--out`: Output directory for results
- `--export`: Export formats (json and/or csv)
- `--ocr`: Enable OCR for scanned PDFs (if OCR components are installed)
- `--bank`: Bank name to use specific parser (HDFC, AXIS, FLIPKART_AXIS, SBI, ICICI, DCB, AUTO). Default: AUTO (auto-detect)

Quick Windows helper: double-click `run_cli.bat` (it uses `python -m src.main`).

### Streamlit Web Interface

Run the modern web interface:

```bash
streamlit run demo_streamlit.py
```

Then open your browser and navigate to the displayed URL (usually http://localhost:8501).

**Features:**
- **Automatic bank detection** - Simply upload your PDF statement
- Modern dark theme UI with glassmorphism design
- Real-time processing with visual feedback
- Debug information panel for troubleshooting
- Displays extracted data in an organized, readable format

## Project Structure

```
credit_card_parser/
├── src/
│   ├── main.py             # Main processing script
│   ├── schema.py           # Data models (StatementData, BillingPeriod)
│   ├── utils/
│   │   └── pdf_utils.py    # PDF processing utilities (text extraction, OCR)
│   ├── parsers/
│   │   ├── base_parser.py  # Base parser class (abstract)
│   │   ├── hdfc_parser.py  # HDFC Bank parser
│   │   ├── axis_bank_parser.py  # Axis Bank parser (handles Flipkart Axis)
│   │   ├── sbi_parser.py   # SBI parser
│   │   ├── icici_parser.py # ICICI Bank parser
│   │   ├── dcb_parser.py   # DCB Bank parser
│   │   ├── generic_parser.py  # Generic fallback parser
│   │   └── __init__.py     # Parser exports
│   └── tests/
│       └── test_parsers.py
├── requirements.txt
├── README.md
└── demo_streamlit.py       # Streamlit web interface
```

## Testing

Run tests using pytest:

```bash
pytest src/tests/
```

## Limitations

- OCR accuracy depends on the quality of scanned PDFs
- Statement format variations from the same bank may require parser adjustments
- Generic parser uses fuzzy matching and may be less accurate than bank-specific parsers
- Some statement formats may not be fully supported if they differ significantly from expected patterns

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a new Pull Request
