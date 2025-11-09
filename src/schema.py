from datetime import date
from pydantic import BaseModel, Field
from typing import Optional


class BillingPeriod(BaseModel):
    """Model for credit card statement billing period."""
    start: date
    end: date


class StatementData(BaseModel):
    """Model for extracted credit card statement data."""
    issuer: str = Field(..., description="Bank/issuer name")
    card_last4: str = Field(..., description="Last 4 digits of card number")
    billing_period: BillingPeriod = Field(..., description="Statement billing period")
    due_date: date = Field(..., description="Payment due date")
    total_due: float = Field(..., description="Total amount due")
    min_due: float = Field(..., description="Minimum amount due")
    statement_date: Optional[date] = Field(None, description="Statement generation date")