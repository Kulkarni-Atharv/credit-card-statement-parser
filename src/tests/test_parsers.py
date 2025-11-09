import sys
import os
import pytest
from datetime import date

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.parsers.hdfc_parser import HDFCParser
from src.schema import StatementData, BillingPeriod


@pytest.fixture
def sample_hdfc_statement():
    return """
    HDFC Bank Credit Card Statement
    Card Number: XXXX XXXX XXXX 1234
    Statement Period: 01/09/2025 to 30/09/2025
    Payment Due Date: 15/10/2025
    
    Total Amount Due: ₹15,432.75
    Minimum Amount Due: ₹1,200.00
    """


def test_hdfc_parser_can_handle(sample_hdfc_statement):
    parser = HDFCParser()
    assert HDFCParser.can_handle(sample_hdfc_statement) is True
    assert HDFCParser.can_handle("SBI Credit Card Statement") is False


def test_hdfc_parser_parse(sample_hdfc_statement):
    parser = HDFCParser()
    result = parser.parse(sample_hdfc_statement)
    
    assert isinstance(result, StatementData)
    assert result.issuer == "HDFC"
    assert result.card_last4 == "1234"
    
    expected_period = BillingPeriod(
        start=date(2025, 9, 1),
        end=date(2025, 9, 30)
    )
    print(f"\nExpected period: {expected_period}")
    print(f"Actual period: {result.billing_period}")
    
    assert result.billing_period == expected_period
    assert result.due_date == date(2025, 10, 15)
    assert result.total_due == 15432.75
    assert result.min_due == 1200.00


def test_hdfc_parser_invalid_text():
    parser = HDFCParser()
    with pytest.raises(ValueError):
        parser.parse("Invalid statement text")