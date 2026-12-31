from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class ProductItem(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    quantity_per_month: float = Field(ge=0)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Product name cannot be blank.")
        return stripped


class ExpenseItem(BaseModel):
    name: str = Field(min_length=1)
    amount: float = Field(ge=0)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Expense name cannot be blank.")
        return stripped


class BusinessRequest(BaseModel):
    location: str = Field(min_length=1)
    business_category: str = Field(min_length=1)
    margin_capital: float = Field(gt=0)
    language: str = "en"

    # Optional revenue/expense breakdown (from AI module).
    # If omitted, monthly_revenue / monthly_expenses are used directly.
    products: List[ProductItem] = Field(default_factory=list)
    expenses: List[ExpenseItem] = Field(default_factory=list)
    monthly_revenue: float = Field(default=0, ge=0)
    monthly_expenses: float = Field(default=0, ge=0)

    # Market inputs. Leave these as None to auto-resolve from the mapping
    # dataset (app/data/*.json) based on location + business_category.
    # Pass an explicit value to override the looked-up data.
    demand_level: Optional[str] = None      # HIGH / MEDIUM / LOW
    competitors: Optional[int] = Field(default=None, ge=0)
    estimated_customers: Optional[int] = Field(default=None, ge=0)

    # Risk inputs (0-100 scale, sensible moderate defaults).
    seasonal_risk: float = Field(default=30, ge=0, le=100)
    supply_risk: float = Field(default=30, ge=0, le=100)
    customer_risk: float = Field(default=30, ge=0, le=100)
    financial_risk: float = Field(default=30, ge=0, le=100)

    @field_validator("location", "business_category")
    @classmethod
    def required_text_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field cannot be blank.")
        return stripped

    @field_validator("demand_level")
    @classmethod
    def validate_demand_level(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip().upper()
        if normalized not in {"HIGH", "MEDIUM", "LOW"}:
            raise ValueError("demand_level must be HIGH, MEDIUM, or LOW.")
        return normalized


class ChatbotRequest(BaseModel):
    message: str = Field(min_length=1)
    # Pass the "assessment.feasibility" object returned by /assessment/ here
    # so the chatbot can answer with real context. Optional - falls back to a
    # generic reply if omitted.
    context: Optional[dict] = None

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message cannot be blank.")
        return stripped
