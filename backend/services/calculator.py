"""Deterministic financial illustration; never delegates arithmetic to an LLM."""
def calculate_rental(monthly_rent: float, monthly_contribution: float, duration_months: int, refund_rate: float = 0.5) -> dict:
    if monthly_rent <= 0 or monthly_contribution < 0 or duration_months <= 0 or not 0 <= refund_rate <= 1:
        raise ValueError("Rent and duration must be positive; contribution and refund rate must be non-negative and refund rate at most 100%.")
    rent_total = round(monthly_rent * duration_months, 2)
    contribution_total = round(monthly_contribution * duration_months, 2)
    refund = round(contribution_total * refund_rate, 2)
    return {
        "monthly_total_payment": round(monthly_rent + monthly_contribution, 2),
        "total_rent": rent_total,
        "total_contributions": contribution_total,
        "estimated_refund": refund,
        "retained_contribution": round(contribution_total - refund, 2),
        "total_financial_outflow": round(rent_total + contribution_total - refund, 2),
        "illustrative_only": True,
    }
