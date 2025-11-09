import re
from typing import Optional
from datetime import datetime
from dateutil.parser import parse as parse_date
from src.parsers.base_parser import BaseParser
from src.schema import StatementData, BillingPeriod


class DCBParser(BaseParser):
    """Parser for DCB (Dhanlaxmi Bank) credit card statements."""

    ISSUER_PATTERNS = [
        r"DCB\s+Bank",
        r"Dhanlaxmi\s+Bank",
        r"DCB\s+Credit\s+Card",
        r"DCB\s+Card",
        r"Dhanlaxmi\s+Bank\s+Credit\s+Card"
    ]

    @classmethod
    def can_handle(cls, text: str) -> bool:
        """Check if this is a DCB Bank statement."""
        if not text or len(text) < 20:
            return False
        return any(re.search(pattern, text, re.IGNORECASE) for pattern in cls.ISSUER_PATTERNS)

    def parse(self, text: str) -> StatementData:
        """Parse DCB credit card statement."""
        if not self.can_handle(text):
            raise ValueError("This statement does not appear to be from DCB Bank")

        issuer = self._detect_issuer(text)
        card_last4 = self._extract_card_last4(text)
        billing_period = self._extract_billing_period(text)
        due_date = self._extract_due_date(text)
        total_due = self._extract_total_due(text)
        min_due = self._extract_min_due(text)

        return StatementData(
            issuer=issuer,
            card_last4=card_last4 or "",
            billing_period=billing_period,
            due_date=due_date,
            total_due=total_due if total_due is not None else 0.0,
            min_due=min_due if min_due is not None else 0.0,
        )

    def _detect_issuer(self, text: str) -> str:
        """Detect the issuer name from the statement."""
        if re.search(r"Dhanlaxmi\s+Bank", text, re.IGNORECASE):
            return "DCB (Dhanlaxmi Bank)"
        if re.search(r"DCB\s+Bank", text, re.IGNORECASE):
            return "DCB BANK"
        return "DCB"

    def _extract_card_last4(self, text: str) -> Optional[str]:
        """Extract last 4 digits of card number."""
        patterns = [
            r"Card\s+No[:\s]*[X\*\d\s-]*(\d{4})",
            r"Card\s+Number[:\s]*[X\*\d\s-]*(\d{4})",
            r"(?:X{4}\s*){3}(\d{4})",
            r"(?:\*{4}\s*){3}(\d{4})",
            r"(?:\d{6})[*X]+(\d{4})",
            r"(?:\d{4}\s*){3}(\d{4})",  # Pattern like 1234 5678 9012 3456
            r"Card[:\s]*[\dX\*\s-]*(\d{4})",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        return None

    def _extract_billing_period(self, text: str) -> BillingPeriod:
        """Extract billing period from statement."""
        patterns = [
            r"Statement\s+Period[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*(?:to|-)\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Billing\s+Period[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*(?:to|-)\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Period[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*to\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"From[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*To[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Statement\s+Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*to\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    start = parse_date(match.group(1), dayfirst=True).date()
                    end = parse_date(match.group(2), dayfirst=True).date()
                    return BillingPeriod(start=start, end=end)
                except (ValueError, TypeError):
                    continue
        
        # Fallback: find two consecutive dates
        dates = re.findall(r"([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})", text)
        if len(dates) >= 2:
            try:
                start = parse_date(dates[0], dayfirst=True).date()
                end = parse_date(dates[1], dayfirst=True).date()
                return BillingPeriod(start=start, end=end)
            except (ValueError, TypeError):
                pass
        
        raise ValueError("Could not extract billing period from DCB statement")

    def _extract_due_date(self, text: str):
        """Extract payment due date."""
        patterns = [
            r"Payment\s+Due\s+Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Due\s+Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Last\s+Date\s+for\s+Payment[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Pay\s+By[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Payment\s+Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return parse_date(match.group(1), dayfirst=True).date()
                except (ValueError, TypeError):
                    continue
        
        # Fallback: find date after billing period
        dates = re.findall(r"([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})", text)
        if dates and len(dates) >= 3:
            try:
                return parse_date(dates[2], dayfirst=True).date()
            except (ValueError, TypeError):
                pass
        
        if dates:
            try:
                return parse_date(dates[-1], dayfirst=True).date()
            except (ValueError, TypeError):
                pass
        
        raise ValueError("Could not extract due date from DCB statement")

    def _extract_total_due(self, text: str) -> Optional[float]:
        """Extract total amount due."""
        patterns = [
            r"Total\s+Amount\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Total\s+Payment\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Total\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Outstanding\s+Amount[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Amount\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Total\s+Outstanding[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return self.clean_amount(match.group(1))
                except ValueError:
                    continue
        
        return None

    def _extract_min_due(self, text: str) -> Optional[float]:
        """Extract minimum amount due."""
        patterns = [
            r"Minimum\s+Amount\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Minimum\s+Payment\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Minimum\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
            r"Min\s+Due[:\s]*(?:Rs\.|₹|INR)?\s*([0-9,.]+)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return self.clean_amount(match.group(1))
                except ValueError:
                    continue
        
        return None


__all__ = ["DCBParser"]

