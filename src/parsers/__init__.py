"""
Credit card statement parsers module.

This module contains parsers for different bank credit card statements.
Each parser implements the BaseParser interface and can detect and parse
statements from specific banks.
"""

from src.parsers.base_parser import BaseParser
from src.parsers.hdfc_parser import HDFCParser
from src.parsers.axis_bank_parser import AxisBankParser
from src.parsers.sbi_parser import SBIParser
from src.parsers.icici_parser import ICICIParser
from src.parsers.dcb_parser import DCBParser
from src.parsers.generic_parser import GenericParser

__all__ = [
    "BaseParser",
    "HDFCParser",
    "AxisBankParser",
    "SBIParser",
    "ICICIParser",
    "DCBParser",
    "GenericParser",
]

