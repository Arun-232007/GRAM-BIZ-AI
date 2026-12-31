def _fmt_inr(amount) -> str:
    return f"₹{float(amount or 0):,.2f}"


def generate_advice(result):
    """Generate structured business advice from feasibility analysis results."""
    decision = result.get("decision", "UNKNOWN")
    overall_score = float(result.get("overall_score", 0))
    revenue = float(result.get("monthly_revenue", 0))
    expenses = float(result.get("monthly_expenses", 0))
    emi = float(result.get("monthly_emi", 0))
    cash_after_emi = float(result.get("monthly_profit_after_emi", 0))
    market_status = result.get("market_status", "UNKNOWN")
    risk_status = result.get("risk_status", "UNKNOWN")

    advice = []

    if decision == "HIGHLY FEASIBLE":
        advice.append("The proposed business appears financially and commercially feasible.")
    elif decision == "FEASIBLE WITH MODERATE RISK":
        advice.append("The business may be viable, but the financial and market assumptions should be reviewed carefully.")
    elif decision == "MARGINALLY FEASIBLE":
        advice.append("The business has limited feasibility. Consider reducing costs or increasing expected revenue.")
    else:
        advice.append("The current business plan does not appear financially feasible under the supplied assumptions.")

    if cash_after_emi < 0:
        advice.append("Warning: expected cash flow after loan EMI is negative. The loan structure should be reconsidered.")
    elif cash_after_emi < emi:
        advice.append("Loan repayment capacity is relatively weak. Maintain sufficient working capital.")
    else:
        advice.append("The projected business generates positive cash flow after EMI.")

    advice.append(f"Market assessment: {market_status}.")
    advice.append(f"Risk assessment: {risk_status}.")
    advice.append(f"Projected monthly revenue is {_fmt_inr(revenue)}, while monthly expenses are {_fmt_inr(expenses)}.")
    advice.append(f"Estimated monthly EMI is {_fmt_inr(emi)}.")
    advice.append(f"Overall feasibility score is {overall_score:.2f}/100.")

    return advice


def chatbot_response(result, question):
    """Generate a grounded response using the feasibility (and optional financial) context."""
    q = (question or "").strip().lower()
    advice = generate_advice(result)

    if any(k in q for k in ("feasible", "viable", "decision", "summary", "overall")):
        return f"Decision: {result.get('decision', 'UNKNOWN')}\n\n" + "\n".join(f"• {item}" for item in advice)

    if any(k in q for k in ("break-even", "break even", "breakeven", "payback")):
        break_even = result.get("break_even_revenue")
        payback = result.get("payback_months")
        be_text = _fmt_inr(break_even) if break_even is not None else "not reachable under current margins"
        pb_text = f"{payback:.1f} months" if payback is not None else "not reachable under current cash flow"
        return (
            f"Break-even monthly revenue: {be_text}.\n"
            f"Estimated payback period: {pb_text}."
        )

    if any(k in q for k in ("scenario", "best case", "worst case", "what if", "what-if")):
        scenarios = result.get("scenarios") or {}
        if not scenarios:
            return "Scenario analysis is not available in the current context."
        lines = []
        for label, key in (("Base case", "base_case"), ("Best case (+20% rev / -10% exp)", "best_case"), ("Worst case (-20% rev / +20% exp)", "worst_case")):
            sc = scenarios.get(key)
            if sc:
                lines.append(
                    f"• {label}: Cash after EMI {_fmt_inr(sc.get('cash_after_emi'))} ({sc.get('feasibility', 'UNKNOWN')})"
                )
        return "Here is your scenario comparison:\n\n" + "\n".join(lines)

    if any(k in q for k in ("profit", "margin", "roi", "return", "dscr", "earn")):
        dscr = result.get("dscr")
        dscr_text = f"{dscr:.2f}" if dscr is not None else "N/A"
        return (
            f"Monthly cash after EMI: {_fmt_inr(result.get('monthly_profit_after_emi'))}\n"
            f"Annualized ROI: {float(result.get('roi', 0)):.2f}%\n"
            f"DSCR (debt coverage): {dscr_text}"
        )

    if "revenue" in q or "sales" in q or "income" in q:
        return f"Your projected monthly revenue is {_fmt_inr(result.get('monthly_revenue'))}."

    if "expense" in q or "cost" in q or "spend" in q:
        return f"Your projected monthly expenses are {_fmt_inr(result.get('monthly_expenses'))}."

    if any(k in q for k in ("scheme", "emi", "loan", "borrow", "interest", "repay")):
        lines = [
            f"Estimated monthly EMI: {_fmt_inr(result.get('monthly_emi'))}.",
            f"Cash remaining after EMI: {_fmt_inr(result.get('monthly_profit_after_emi'))}.",
        ]
        if result.get("scheme_name"):
            lines.insert(0, f"Matched scheme: {result['scheme_name']}.")
        if result.get("loan_amount") is not None:
            lines.append(f"Eligible loan amount: {_fmt_inr(result['loan_amount'])}.")
        if result.get("project_cost") is not None:
            lines.append(f"Eligible project cost: {_fmt_inr(result['project_cost'])}.")
        return "\n".join(lines)

    if any(k in q for k in ("warning", "issue", "problem", "alert")):
        warnings = result.get("warnings") or []
        if not warnings:
            return "No financial warnings were recorded for this assessment."
        return "Key warnings:\n\n" + "\n".join(f"• {w}" for w in warnings)

    if any(k in q for k in ("recommend", "next step", "suggest", "advice", "what should i do")):
        rec = result.get("recommendation")
        if rec:
            return f"Recommendation: {rec}"
        return "Here is my advice:\n\n" + "\n".join(f"• {item}" for item in advice)

    if any(k in q for k in ("score", "rating")):
        return (
            f"Overall score: {float(result.get('overall_score', 0)):.1f}/100\n"
            f"• Financial: {float(result.get('financial_score', 0)):.1f}/100\n"
            f"• Market: {float(result.get('market_score', 0)):.1f}/100\n"
            f"• Risk (lower is safer): {float(result.get('risk_score', 0)):.1f}/100"
        )

    if "market" in q or "demand" in q:
        return f"Market assessment: {result.get('market_status', 'UNKNOWN')}."

    if "risk" in q:
        return (
            f"Risk assessment: {result.get('risk_status', 'UNKNOWN')}.\n"
            f"Risk score: {float(result.get('risk_score', 0)):.2f}/100."
        )

    return "Here is the current business assessment:\n\n" + "\n".join(f"• {item}" for item in advice)


def generate_chat_response(user_input):
    """
    Fallback for generic chat when no feasibility context is available yet.
    """
    return (
        "I can answer questions about your business assessment (feasibility, revenue, "
        "expenses, profit/ROI, break-even, EMI/scheme, scenarios, market, or risk) "
        "once you run an assessment. "
        f"You asked: \"{user_input}\" — run an assessment first to unlock tailored numbers."
    )
