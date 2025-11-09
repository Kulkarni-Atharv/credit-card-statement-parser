from typing import Optional
import re
from dateutil.parser import parse as parse_date
from src.parsers.base_parser import BaseParser
from src.schema import StatementData, BillingPeriod


class AxisBankParser(BaseParser):
    """Parser for Axis Bank credit card statements."""

    # Compiled regex patterns for better performance
    _PAYMENT_SECTION_PATTERN = re.compile(r'PAYMENT\s+SUMMARY.*?(?=\n\n|\Z)', re.DOTALL | re.IGNORECASE)
    _DATE_RANGE_PATTERN = re.compile(r'(\d{1,2}/\d{1,2}/\d{4})\s*-\s*(\d{1,2}/\d{1,2}/\d{4})')
    _SINGLE_DATE_PATTERN = re.compile(r'\d{1,2}/\d{1,2}/\d{4}')
    _DUE_DATE_PATTERN = re.compile(r'Payment\s+Due\s+Date\s*[:\-\s]*?(\d{1,2}/\d{1,2}/\d{4})', re.IGNORECASE)
    _AMOUNT_PATTERN = re.compile(r'\d{1,3}(?:,\d{3})*(?:\.\d{2})?')

    @classmethod
    def can_handle(cls, text: str) -> bool:
        """Check if this is an Axis Bank statement."""
        if not text or len(text) < 20:
            return False
        return bool(re.search(r"(?:Flipkart\s+)?Axis\s+Bank.*Credit\s+Card", text, re.IGNORECASE))

    def parse(self, text: str) -> StatementData:
        """Parse Axis Bank credit card statement."""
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
        if re.search(r"Flipkart\s+Axis\s+Bank", text, re.IGNORECASE):
            return "FLIPKART AXIS BANK"
        return "AXIS BANK"

    def _extract_card_last4(self, text: str) -> Optional[str]:
        """Extract last 4 digits of card number."""
        patterns = [
            r"Card\s+No:\s*\d{6}[*]+(\d{4})",
            r"Card\s+Number\s*:\s*\d{6}[*]+(\d{4})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        return None

    def _get_payment_section(self, text: str) -> str:
        """Extract payment summary section from text."""
        payment_section = self._PAYMENT_SECTION_PATTERN.search(text)
        return payment_section.group(0) if payment_section else text

    def _extract_billing_period(self, text: str) -> BillingPeriod:
        """Extract billing period from statement."""
        section = self._get_payment_section(text)

        # Look for explicit range like DD/MM/YYYY - DD/MM/YYYY
        range_match = self._DATE_RANGE_PATTERN.search(section)
        if range_match:
            start = parse_date(range_match.group(1), dayfirst=True).date()
            end = parse_date(range_match.group(2), dayfirst=True).date()
            return BillingPeriod(start=start, end=end)

        # Fallback: take first two dates found in the payment section
        dates = self._SINGLE_DATE_PATTERN.findall(section)
        if len(dates) >= 2:
            start = parse_date(dates[0], dayfirst=True).date()
            end = parse_date(dates[1], dayfirst=True).date()
            return BillingPeriod(start=start, end=end)

        raise ValueError("Could not extract billing period from Axis Bank statement")

    def _extract_due_date(self, text: str):
        """Extract payment due date."""
        section = self._get_payment_section(text)

        # Look for 'Payment Due Date' label
        match = self._DUE_DATE_PATTERN.search(section)
        if match:
            return parse_date(match.group(1), dayfirst=True).date()

        # If there is a range, take the date immediately following the range in the section
        range_match = self._DATE_RANGE_PATTERN.search(section)
        if range_match:
            # Find all dates and pick the one after the end date if present
            all_dates = self._SINGLE_DATE_PATTERN.findall(section)
            for i, d in enumerate(all_dates[:-1]):
                if d == range_match.group(2) and i + 1 < len(all_dates):
                    return parse_date(all_dates[i + 1], dayfirst=True).date()

        # Fallback: find the first date that looks like a due date (after billing period)
        all_dates = self._SINGLE_DATE_PATTERN.findall(text)
        if all_dates:
            # If there are 3 dates, often ordering is: start, end, due_date
            if len(all_dates) >= 3:
                return parse_date(all_dates[2], dayfirst=True).date()
            # Otherwise return the last found date
            return parse_date(all_dates[-1], dayfirst=True).date()

        raise ValueError("Could not extract due date from Axis Bank statement")

    def _extract_total_due(self, text: str) -> Optional[float]:
        """Extract total amount due."""
        section = self._get_payment_section(text)

        # Extract monetary amounts from the payment section (first occurrence is usually total, second is minimum)
        amounts = self._AMOUNT_PATTERN.findall(section)
        if amounts and len(amounts) >= 1:
            return self.clean_amount(amounts[0])
        return None

    def _extract_min_due(self, text: str) -> Optional[float]:
        """Extract minimum amount due."""
        section = self._get_payment_section(text)

        amounts = self._AMOUNT_PATTERN.findall(section)
        if amounts and len(amounts) >= 2:
            return self.clean_amount(amounts[1])
        return None

__all__ = ["AxisBankParser"]
