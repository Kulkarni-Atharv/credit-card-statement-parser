import re
from typing import Optional
from dateutil.parser import parse as parse_date
from rapidfuzz import fuzz
from src.parsers.base_parser import BaseParser
from src.schema import StatementData, BillingPeriod


class GenericParser(BaseParser):
    """A generic parser that attempts to extract key fields from many issuers.

    It uses fuzzy matching to detect issuer names and flexible regex patterns
    to extract card last4, billing period, due date, total and minimum amounts.
    """

    KNOWN_ISSUERS = ["ICICI", "SBI", "American Express", "AXIS BANK", "HDFC BANK", "Flipkart Axis Bank"]

    @classmethod
    def can_handle(cls, text: str) -> bool:
        # If any known issuer appears (fuzzy) or generic "Credit Card" phrase exists,
        # this parser can attempt to handle the document.
        if not text or len(text) < 20:
            return False

        # Quick check for "credit card" phrase
        if re.search(r"credit card", text, re.IGNORECASE):
            return True

        # Fuzzy match issuer names
        for issuer in cls.KNOWN_ISSUERS:
            score = fuzz.partial_ratio(issuer.lower(), text.lower())
            if score > 60:
                return True

        return False

    def parse(self, text: str) -> StatementData:
        issuer = self._detect_issuer(text)
        card_last4 = self._extract_card_last4(text)
        billing_period = self._extract_billing_period(text)
        due_date = self._extract_due_date(text)
        total_due = self._extract_amount(text, [r"Total Payment Due", r"Total Amount Due", r"Total Due", r"Amount Due", r"Total Outstanding"]) 
        
        # First try to get minimum amount from the payment summary section
        min_due = None
        payment_section = re.search(r'PAYMENT\s+SUMMARY.*?(?=\n\n|\Z)', text, re.DOTALL | re.IGNORECASE)
        if payment_section:
            section_text = payment_section.group(0)
            min_pattern = r'(?:Minimum\s+Payment\s+Due|Minimum\s+Due)\s*(\d{1,3}(?:,\d{3})*\.?\d{0,2})\s*Dr'
            min_match = re.search(min_pattern, section_text, re.IGNORECASE)
            if min_match:
                try:
                    min_due = self.clean_amount(min_match.group(1))
                except ValueError:
                    pass
        
        # If we couldn't find it in the payment summary, try the regular method
        if min_due is None:
            min_due = self._extract_amount(text, [r"Minimum Payment Due", r"Minimum Amount Due", r"Minimum Due", r"Min Due"])

        return StatementData(
            issuer=issuer,
            card_last4=card_last4 or "",
            billing_period=billing_period,
            due_date=due_date,
            total_due=total_due if total_due is not None else 0.0,
            min_due=min_due if min_due is not None else 0.0,
        )

    def _detect_issuer(self, text: str) -> str:
        # First try to find exact matches with common bank header patterns
        header_patterns = [
            r"(Flipkart\s+Axis\s+Bank)\s+Credit\s+Card",
            r"(AXIS\s+BANK)\s+Credit\s+Card",
            r"(HDFC\s+BANK)\s+Credit\s+Card",
            r"(ICICI\s+BANK)\s+Credit\s+Card",
            r"(SBI\s+CARD)",
        ]
        
        for pattern in header_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip().upper()

        # If no exact match, try fuzzy matching
        best = ("Unknown", 0)
        for issuer in self.KNOWN_ISSUERS:
            # Try both partial and token set ratio to improve matching
            partial_score = fuzz.partial_ratio(issuer.lower(), text.lower())
            token_score = fuzz.token_set_ratio(issuer.lower(), text.lower())
            score = max(partial_score, token_score)
            
            if score > best[1]:
                best = (issuer, score)

        # Return the best match only if confidence is high enough
        if best[1] >= 75:  # Increased threshold for more accuracy
            return best[0]
        
        # If we see "credit card" but couldn't determine issuer
        if re.search(r"credit card", text, re.IGNORECASE):
            return "Unknown Credit Card"
            
        return "Unknown"

    def _extract_card_last4(self, text: str) -> Optional[str]:
        # Look for patterns like XXXX XXXX XXXX 1234 or ****1234
        patterns = [
            r"card\s*(?:no|number)[:\s]*[\dX\*\s-]*(\d{4})",
            r"(?:X{4}\s*){3}(\d{4})",
            r"(?:\d{6})[*X]+(\d{4})",
            r"(?:\*{6})[*X]+(\d{4})",
            r"(\d{4})\s*\*{6}",
            r"(?:X|x|\*|#){2,}\s*(\d{4})",
            r"(\d{4})\s*$"
        ]

        for p in patterns:
            m = re.search(p, text, re.IGNORECASE | re.MULTILINE)
            if m:
                return m.group(1)
        return None

    def _extract_billing_period(self, text: str) -> BillingPeriod:
        # Try several common patterns
        patterns = [
            r"Statement Period[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*(?:to|-)\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Period\s*[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})\s*to\s*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
            r"Statement Period[:\s]*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})\s*-\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})",
            r"Payment\s+Summary.*?Period\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})\s*-\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})",
        ]

        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                start = parse_date(m.group(1), dayfirst=True).date()
                end = parse_date(m.group(2), dayfirst=True).date()
                return BillingPeriod(start=start, end=end)

        # Fallback: try to find two dates near each other
        dates = re.findall(r"([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})", text)
        if len(dates) >= 2:
            start = parse_date(dates[0], dayfirst=True).date()
            end = parse_date(dates[1], dayfirst=True).date()
            return BillingPeriod(start=start, end=end)

        raise ValueError("Could not extract billing period")

    def _extract_due_date(self, text: str):
        patterns = [r"Payment Due Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
                    r"Due Date[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
                    r"Last Date of Payment[:\s]*([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})"]

        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return parse_date(m.group(1), dayfirst=True).date()

        # fallback: find any date after billing period end
        dates = re.findall(r"([0-9]{1,2}[/\-][0-9]{1,2}[/\-][0-9]{2,4})", text)
        if dates:
            return parse_date(dates[-1], dayfirst=True).date()

        raise ValueError("Could not extract due date")

    def _extract_amount(self, text: str, label_patterns: list) -> Optional[float]:
        # Look in payment summary section first
        payment_section = re.search(r'PAYMENT\s+SUMMARY.*?(?=\n\n|\Z)', text, re.DOTALL | re.IGNORECASE)
        if payment_section:
            section_text = payment_section.group(0)
            for label in label_patterns:
                patterns = [
                    rf"{label}\s*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr",
                    rf"{label}[:\s]*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr"
                ]
                for pattern in patterns:
                    match = re.search(pattern, section_text, re.IGNORECASE)
                    if match:
                        try:
                            return self.clean_amount(match.group(1))
                        except ValueError:
                            continue

        # Try general document if not found in payment summary
        for label in label_patterns:
            patterns = [
                rf"{label}\s*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr",
                rf"{label}[:\s]*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr",
                rf"{label}[:\s]*₹\s*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})"
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    try:
                        return self.clean_amount(match.group(1))
                    except ValueError:
                        continue

        # For total amount and other patterns
        for label in label_patterns:
            patterns = [
                # Exact match with decimal
                rf"{label}[:\s]*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr",
                # With currency symbol
                rf"{label}[:\s]*₹\s*(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr",
                # General pattern
                rf"{label}[:\s]*.*?(\d{{1,3}}(?:,\d{{3}})*\.?\d{{0,2}})\s*Dr"
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    try:
                        return self.clean_amount(match.group(1))
                    except ValueError:
                        continue

        return None

