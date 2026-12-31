import json
from app import config
from app.services.ai_engine.loan_engine import calculate_loan_details


def _load_schemes():
    path = config.DATA_DIR / "schemes.json"
    with open(path, "r", encoding="utf-8") as f:
        schemes = json.load(f)
    return sorted(schemes, key=lambda s: float(s["max_project_cost"]))


_SCHEMES = _load_schemes()


def get_schemes():
    """Return configured government financing schemes from schemes.json."""
    return [dict(scheme) for scheme in _SCHEMES]


def _select_scheme(calculated_project_cost):
    for scheme in _SCHEMES:
        if (
            float(scheme["min_project_cost"])
            <= calculated_project_cost
            <= float(scheme["max_project_cost"])
        ):
            return scheme
    return None


def calculate_financial_structure(margin_capital):
    """
    Calculate project cost, loan amount and applicable government
    financing scheme based on available margin capital.

    Scheme thresholds, rates, tenures and moratoriums are loaded from
    app/data/schemes.json as the single source of truth.
    """
    margin_capital = float(margin_capital)
    if margin_capital <= 0:
        raise ValueError("Margin capital must be greater than zero.")

    margin_percentage = 0.10
    loan_percentage = 0.90

    calculated_project_cost = margin_capital / margin_percentage
    matched_scheme = _select_scheme(calculated_project_cost)

    if matched_scheme is not None:
        scheme = matched_scheme["scheme_name"]
        interest_rate = float(matched_scheme["interest_rate_pct"])
        tenure_years = int(matched_scheme["tenure_years"])
        moratorium_months = int(matched_scheme["moratorium_months"])
        maximum_project_cost = float(matched_scheme["max_project_cost"])
        maximum_loan = float(matched_scheme["max_loan_amount"])
        loan_percentage = float(matched_scheme.get("max_loan_pct", 0.90))
    else:
        highest = _SCHEMES[-1]
        scheme = "Above Scheme Limit"
        interest_rate = None
        tenure_years = None
        moratorium_months = None
        maximum_project_cost = float(highest["max_project_cost"])
        maximum_loan = float(highest["max_loan_amount"])

    eligible_project_cost = min(calculated_project_cost, maximum_project_cost)
    calculated_loan = eligible_project_cost * loan_percentage
    eligible_loan = min(calculated_loan, maximum_loan)

    result = {
        "available_margin": round(margin_capital, 2),
        "calculated_project_cost": round(calculated_project_cost, 2),
        "project_cost": round(eligible_project_cost, 2),
        "loan_amount": round(eligible_loan, 2),
        "scheme_name": scheme,
        "interest_rate": interest_rate,
        "tenure_years": tenure_years,
        "moratorium_months": moratorium_months,
        "emi": 0.0,
        "total_interest": 0.0,
        "total_repayment": 0.0,
    }

    if eligible_loan > 0 and interest_rate is not None:
        loan_details = calculate_loan_details(
            eligible_loan, interest_rate, tenure_years, moratorium_months
        )
        result["emi"] = loan_details["emi"]
        result["total_interest"] = loan_details["total_interest"]
        result["total_repayment"] = loan_details["total_repayment"]

    return result
