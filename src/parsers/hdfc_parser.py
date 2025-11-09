import re
from dateutil.parser import parse as parse_date
from src.parsers.base_parser import BaseParser
from src.schema import StatementData, BillingPeriod


class HDFCParser(BaseParser):
    """Parser for HDFC Bank credit card statements."""

    ISSUER_PATTERNS = [
        r"HDFC Bank",
        r"HDFC Credit Card",
        r"HDFC Card Services"
    ]

    @classmethod
    def can_handle(cls, text: str) -> bool:
        return any(re.search(pattern, text, re.IGNORECASE) for pattern in cls.ISSUER_PATTERNS)

    def parse(self, text: str) -> StatementData:
        if not self.can_handle(text):
            raise ValueError("This statement does not appear to be from HDFC Bank")

        # Extract card number
        card_last4 = self._extract_card_last4(text)
        if not card_last4:
            raise ValueError("Could not find card number")

        # Extract dates
        billing_period = self._extract_billing_period(text)
        due_date = self._extract_due_date(text)
        
        # Extract amounts
        total_due = self._extract_total_due(text)
        min_due = self._extract_min_due(text)

        return StatementData(
            issuer="HDFC",
            card_last4=card_last4,
            billing_period=billing_period,
            due_date=due_date,
            total_due=total_due,
            min_due=min_due
        )

    def _extract_card_last4(self, text: str) -> str:
        patterns = [
            r"Card Number:\s*(?:XXXX\s*){3}(\d{4})",
            r"Card Number[:\s]*[X\*]+(\d{4})",
            r"Card No[:\s]*[X\*]+(\d{4})",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        raise ValueError("Could not extract card number")

    def _extract_billing_period(self, text: str) -> BillingPeriod:
        """Extract billing period from statement."""
        pattern = r"Statement Period[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*to\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})"
        match = re.search(pattern, text, re.IGNORECASE)
        
        if not match:
            raise ValueError("Could not extract billing period from HDFC statement")
        
        try:
            # Parse dates in DD/MM/YYYY format using dateutil for consistency
            start_date = parse_date(match.group(1), dayfirst=True).date()
            end_date = parse_date(match.group(2), dayfirst=True).date()
            
            return BillingPeriod(
                start=start_date,
                end=end_date
            )
        except (ValueError, TypeError) as e:
            raise ValueError(f"Could not parse billing period dates from HDFC statement: {e}")

    def _extract_due_date(self, text: str):
        """Extract payment due date."""
        pattern = r"Payment Due Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})"
        match = re.search(pattern, text, re.IGNORECASE)
        
        if not match:
            raise ValueError("Could not extract due date from HDFC statement")
        
        try:
            return parse_date(match.group(1), dayfirst=True).date()
        except (ValueError, TypeError) as e:
            raise ValueError(f"Could not parse due date from HDFC statement: {e}")

    def _extract_total_due(self, text: str) -> float:
        """Extract total amount due."""
        pattern = r"Total Amount Due[:\s]*(?:Rs\.|₹)?[\s]*([0-9,.]+)"
        match = re.search(pattern, text, re.IGNORECASE)
        
        if not match:
            raise ValueError("Could not extract total amount due from HDFC statement")

        candidate = match.group(1).strip()
        try:
            return self.clean_amount(candidate)
        except ValueError as e:
            # Include candidate in error for debugging
            raise ValueError(f"Could not convert total amount '{candidate}' from HDFC statement: {e}")

    def _extract_min_due(self, text: str) -> float:
        """Extract minimum amount due."""
        pattern = r"Minimum Amount Due[:\s]*(?:Rs\.|₹)?[\s]*([0-9,.]+)"
        match = re.search(pattern, text, re.IGNORECASE)
        
        if not match:
            raise ValueError("Could not extract minimum amount due from HDFC statement")

        candidate = match.group(1).strip()
        try:
            return self.clean_amount(candidate)
        except ValueError as e:
            raise ValueError(f"Could not convert minimum amount '{candidate}' from HDFC statement: {e}")