import argparse
import json
import os
import sys

# When this module is executed directly as a script (python src/main.py),
# ensure the project root is on sys.path so imports like `from src...`
# work correctly. This makes both `python -m src.main` and
# `python src/main.py` usable.
if __name__ == "__main__" and __package__ is None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

from typing import List, Type
from pathlib import Path
import pandas as pd

from src.schema import StatementData
from src.parsers.base_parser import BaseParser
from src.parsers.hdfc_parser import HDFCParser
from src.parsers.axis_bank_parser import AxisBankParser
from src.parsers.sbi_parser import SBIParser
from src.parsers.icici_parser import ICICIParser
from src.parsers.dcb_parser import DCBParser
from src.parsers.generic_parser import GenericParser
from src.utils.pdf_utils import PDFUtils


class StatementProcessor:
    """Main class for processing credit card statements."""
    
    # Bank name to parser class mapping
    BANK_PARSERS = {
        'HDFC': HDFCParser,
        'AXIS': AxisBankParser,  # Also handles Flipkart Axis Bank
        'FLIPKART_AXIS': AxisBankParser,  # Alias for Flipkart Axis
        'SBI': SBIParser,
        'ICICI': ICICIParser,
        'DCB': DCBParser,
        'AUTO': None,  # Auto-detect
    }
    
    def __init__(self):
        # Register all parsers here
        # Order matters: specific parsers first, then generic fallback
        # Keep annotations simple to avoid evaluation issues at import-time
        self.parsers = [
            HDFCParser,
            AxisBankParser,  # Handles both Axis and Flipkart Axis
            SBIParser,
            ICICIParser,
            DCBParser,
            GenericParser,
        ]

    def process_file(self, file_path: str, use_ocr: bool = False, bank: str = None) -> StatementData:
        """
        Process a single statement file.
        
        Args:
            file_path (str): Path to the PDF file
            use_ocr (bool): Whether to use OCR if text extraction fails
            bank (str, optional): Bank name to force use specific parser. 
                                  Options: 'HDFC', 'AXIS', 'FLIPKART_AXIS', 'SBI', 'ICICI', 'DCB', or None for auto-detect
            
        Returns:
            StatementData: Extracted statement information
        """
        # Extract text from PDF
        text = PDFUtils.extract_text_from_pdf(file_path, use_ocr)
        
        # Find appropriate parser
        if bank and bank.upper() in self.BANK_PARSERS:
            bank_upper = bank.upper()
            if bank_upper == 'AUTO':
                parser_class = self._get_parser(text)
            else:
                parser_class = self.BANK_PARSERS[bank_upper]
                # For FLIPKART_AXIS, it uses the same parser as AXIS, so we don't need to verify
                # But for other banks, verify the parser can handle this statement
                if bank_upper not in ['FLIPKART_AXIS'] and not parser_class.can_handle(text):
                    raise ValueError(
                        f"Selected bank parser ({bank_upper}) cannot handle this statement. "
                        f"Try using 'AUTO' to auto-detect the bank."
                    )
        else:
            parser_class = self._get_parser(text)
        
        if not parser_class:
            raise ValueError(
                f"No suitable parser found for {file_path}. "
                f"Supported banks: {', '.join([k for k in self.BANK_PARSERS.keys() if k != 'AUTO'])}"
            )
        
        # Parse the statement
        parser = parser_class()
        return parser.parse(text)

    def _get_parser(self, text: str):
        """Find the appropriate parser for the statement text."""
        for parser_class in self.parsers:
            if parser_class.can_handle(text):
                return parser_class
        return None
    
    @classmethod
    def get_supported_banks(cls):
        """Get list of supported bank names."""
        # Exclude AUTO and FLIPKART_AXIS (which is just an alias for AXIS)
        return [k for k in cls.BANK_PARSERS.keys() if k not in ['AUTO', 'FLIPKART_AXIS']]


def main():
    try:
        from src.utils.pdf_utils import check_dependencies, DependencyError
        
        parser = argparse.ArgumentParser(description='Credit Card Statement Parser')
        parser.add_argument('--input', required=True, help='Input directory containing PDF statements')
        parser.add_argument('--out', required=True, help='Output directory for results')
        parser.add_argument('--export', nargs='+', choices=['json', 'csv'], 
                           default=['json'], help='Export formats')
        parser.add_argument('--ocr', action='store_true', 
                           help='Use OCR if text extraction fails')
        parser.add_argument('--bank', type=str, choices=['HDFC', 'AXIS', 'FLIPKART_AXIS', 'SBI', 'ICICI', 'DCB', 'AUTO'],
                           default='AUTO', help='Bank name to use specific parser (default: AUTO)')
        
        args = parser.parse_args()
        
        # Create output directory if it doesn't exist
        os.makedirs(args.out, exist_ok=True)
        
        # Check dependencies early
        check_dependencies()
        
        processor = StatementProcessor()
        results = []
    
    except DependencyError as e:
        print("\nDEPENDENCY ERROR:")
        print(str(e))
        print("\nPlease install the required dependencies and try again.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)
    
    # Process all PDF files in input directory
    pdf_files = list(Path(args.input).glob('*.pdf'))
    if not pdf_files:
        print(f"No PDF files found in {args.input}")
        sys.exit(1)
    
    print(f"Found {len(pdf_files)} PDF file(s) to process\n")
    
    for file_path in pdf_files:
        try:
            print(f"Processing {file_path.name}...", end=" ")
            result = processor.process_file(str(file_path), args.ocr, args.bank)
            results.append(result.model_dump())
            print(f"✓ Success (Bank: {result.issuer})")
        except Exception as e:
            print(f"✗ Failed: {str(e)}")
    
    # Export results
    if 'json' in args.export:
        json_path = os.path.join(args.out, 'statements.json')
        with open(json_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"Exported JSON to {json_path}")
    
    if 'csv' in args.export:
        csv_path = os.path.join(args.out, 'statements.csv')
        df = pd.json_normalize(results)
        df.to_csv(csv_path, index=False)
        print(f"Exported CSV to {csv_path}")


if __name__ == '__main__':
    main()