from abc import ABC, abstractmethod
from typing import Optional
import re
from src.schema import StatementData


class BaseParser(ABC):
    """Base class for all credit card statement parsers."""

    @classmethod
    @abstractmethod
    def can_handle(cls, text: str) -> bool:
        """
        Check if this parser can handle the given statement text.
        
        Args:
            text (str): Statement text content
            
        Returns:
            bool: True if this parser can handle the text, False otherwise
        """
        pass

    @abstractmethod
    def parse(self, text: str) -> StatementData:
        """
        Parse the statement text and extract required information.
        
        Args:
            text (str): Statement text content
            
        Returns:
            StatementData: Extracted statement information
            
        Raises:
            ValueError: If required data cannot be extracted
        """
        pass

    @staticmethod
    def extract_card_last4(text: str) -> Optional[str]:
        """
        Extract last 4 digits of card number from text.
        
        Args:
            text (str): Text to search in
            
        Returns:
            Optional[str]: Last 4 digits if found, None otherwise
        """
        # Implementation will vary by bank
        pass

    @staticmethod
    def clean_amount(amount_str: str) -> float:
        """
        Clean and convert amount string to float.
        
        Args:
            amount_str (str): Amount string (e.g., "₹1,234.56" or "1,234.56")
            
        Returns:
            float: Cleaned amount
        """
        # Normalize and safely convert various amount formats to float.
        if amount_str is None:
            raise ValueError("Unable to convert None to float")

        s = str(amount_str).strip()
        if s == "":
            raise ValueError("Unable to convert empty string to float")

        # Handle parentheses for negative values: (1,234.56)
        is_negative = False
        if s.startswith('(') and s.endswith(')'):
            is_negative = True
            s = s[1:-1].strip()

        # Remove currency symbols and whitespace
        s = re.sub(r'[₹$€£\s]', '', s)

        # Remove any characters except digits, dot, comma and minus
        s = re.sub(r'[^0-9,\.\-]', '', s)

        # Remove commas used as thousand separators
        s = s.replace(',', '')

        # If the remaining string is just a minus sign or empty, fail
        if s in ('', '-', '.', '-.', '+'):
            raise ValueError(f"Unable to convert '{amount_str}' to float: cleaned to '{s}'")

        # If there's a leading minus, record and strip it
        if s.startswith('-'):
            is_negative = True
            s = s[1:]

        try:
            value = float(s)
        except ValueError as e:
            raise ValueError(f"Unable to convert '{amount_str}' to float: {e}")

        return -value if is_negative else value