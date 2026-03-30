"""
ROI Calculator for Main Street, Ellicott City, MD Properties
=============================================================
Calculates cash-on-cash return, cap rate, monthly cash flow,
and total annual cost of ownership for investment properties.

Pre-loaded with Ellicott City defaults (tax rates, insurance, etc.)
"""

# ── Ellicott City Defaults ──────────────────────────────────────────────
DEFAULTS = {
    "property_tax_rate": 1.442,       # per $100 assessed value (Howard County FY2026)
    "homeowners_insurance": 816,      # $/year (avg Ellicott City)
    "flood_insurance": 1200,          # $/year (Main St Zone AE estimate)
    "trash_services": 391,            # $/year (Howard County)
    "vacancy_rate": 8,                # % (Main St elevated vacancy)
    "maintenance_pct": 1.0,           # % of property value per year
    "mgmt_fee_pct": 10,              # % of gross rent (if using property manager)
    "closing_cost_pct": 3.0,         # % of purchase price
    "mortgage_rate": 6.75,           # % (current avg 30yr fixed)
    "mortgage_term": 30,             # years
}


def calculate_roi(
    purchase_price: float,
    down_payment_pct: float = 20.0,
    rehab_cost: float = 0.0,
    monthly_residential_rent: float = 0.0,
    monthly_commercial_rent: float = 0.0,
    assessed_value: float = None,
    property_tax_rate: float = DEFAULTS["property_tax_rate"],
    homeowners_insurance: float = DEFAULTS["homeowners_insurance"],
    flood_insurance: float = DEFAULTS["flood_insurance"],
    trash_services: float = DEFAULTS["trash_services"],
    vacancy_rate: float = DEFAULTS["vacancy_rate"],
    maintenance_pct: float = DEFAULTS["maintenance_pct"],
    mgmt_fee_pct: float = DEFAULTS["mgmt_fee_pct"],
    closing_cost_pct: float = DEFAULTS["closing_cost_pct"],
    mortgage_rate: float = DEFAULTS["mortgage_rate"],
    mortgage_term: int = DEFAULTS["mortgage_term"],
    use_property_manager: bool = False,
):
    """Run full ROI analysis and return a results dict."""

    if assessed_value is None:
        assessed_value = purchase_price  # conservative assumption

    # ── Up-front costs ──────────────────────────────────────────────────
    down_payment = purchase_price * (down_payment_pct / 100)
    closing_costs = purchase_price * (closing_cost_pct / 100)
    total_cash_invested = down_payment + closing_costs + rehab_cost

    # ── Mortgage ────────────────────────────────────────────────────────
    loan_amount = purchase_price - down_payment
    monthly_rate = (mortgage_rate / 100) / 12
    n_payments = mortgage_term * 12
    if loan_amount > 0 and monthly_rate > 0:
        monthly_mortgage = loan_amount * (monthly_rate * (1 + monthly_rate) ** n_payments) / \
                           ((1 + monthly_rate) ** n_payments - 1)
    else:
        monthly_mortgage = 0
    annual_mortgage = monthly_mortgage * 12

    # ── Annual income ───────────────────────────────────────────────────
    gross_monthly_rent = monthly_residential_rent + monthly_commercial_rent
    gross_annual_rent = gross_monthly_rent * 12
    effective_annual_rent = gross_annual_rent * (1 - vacancy_rate / 100)

    # ── Annual expenses ─────────────────────────────────────────────────
    property_tax = (assessed_value / 100) * property_tax_rate
    maintenance = purchase_price * (maintenance_pct / 100)
    mgmt_fee = effective_annual_rent * (mgmt_fee_pct / 100) if use_property_manager else 0

    total_annual_expenses = (
        property_tax
        + homeowners_insurance
        + flood_insurance
        + trash_services
        + maintenance
        + mgmt_fee
    )

    # ── Returns ─────────────────────────────────────────────────────────
    noi = effective_annual_rent - total_annual_expenses  # net operating income
    annual_cash_flow = noi - annual_mortgage
    monthly_cash_flow = annual_cash_flow / 12
    cap_rate = (noi / purchase_price) * 100 if purchase_price else 0
    cash_on_cash = (annual_cash_flow / total_cash_invested) * 100 if total_cash_invested else 0

    return {
        "purchase_price": purchase_price,
        "rehab_cost": rehab_cost,
        "down_payment": down_payment,
        "closing_costs": closing_costs,
        "total_cash_invested": total_cash_invested,
        "loan_amount": loan_amount,
        "monthly_mortgage": monthly_mortgage,
        "annual_mortgage": annual_mortgage,
        "gross_monthly_rent": gross_monthly_rent,
        "gross_annual_rent": gross_annual_rent,
        "effective_annual_rent": effective_annual_rent,
        "property_tax": property_tax,
        "homeowners_insurance": homeowners_insurance,
        "flood_insurance": flood_insurance,
        "trash_services": trash_services,
        "maintenance": maintenance,
        "mgmt_fee": mgmt_fee,
        "total_annual_expenses": total_annual_expenses,
        "noi": noi,
        "annual_cash_flow": annual_cash_flow,
        "monthly_cash_flow": monthly_cash_flow,
        "cap_rate": cap_rate,
        "cash_on_cash": cash_on_cash,
    }


def print_report(r: dict, label: str = ""):
    """Pretty-print an ROI report."""
    sep = "=" * 60
    print(f"\n{sep}")
    print(f"  ROI ANALYSIS{f': {label}' if label else ''}")
    print(sep)

    print(f"\n  PURCHASE")
    print(f"    Purchase Price:        ${r['purchase_price']:>12,.0f}")
    print(f"    Rehab Cost:            ${r['rehab_cost']:>12,.0f}")
    print(f"    Down Payment:          ${r['down_payment']:>12,.0f}")
    print(f"    Closing Costs:         ${r['closing_costs']:>12,.0f}")
    print(f"    Total Cash Invested:   ${r['total_cash_invested']:>12,.0f}")

    print(f"\n  FINANCING")
    print(f"    Loan Amount:           ${r['loan_amount']:>12,.0f}")
    print(f"    Monthly Mortgage:      ${r['monthly_mortgage']:>12,.2f}")
    print(f"    Annual Debt Service:   ${r['annual_mortgage']:>12,.2f}")

    print(f"\n  INCOME")
    print(f"    Gross Monthly Rent:    ${r['gross_monthly_rent']:>12,.0f}")
    print(f"    Gross Annual Rent:     ${r['gross_annual_rent']:>12,.0f}")
    print(f"    Effective Annual Rent: ${r['effective_annual_rent']:>12,.0f}  (after vacancy)")

    print(f"\n  EXPENSES (annual)")
    print(f"    Property Tax:          ${r['property_tax']:>12,.0f}")
    print(f"    Homeowners Insurance:  ${r['homeowners_insurance']:>12,.0f}")
    print(f"    Flood Insurance:       ${r['flood_insurance']:>12,.0f}")
    print(f"    Trash Services:        ${r['trash_services']:>12,.0f}")
    print(f"    Maintenance:           ${r['maintenance']:>12,.0f}")
    print(f"    Mgmt Fee:              ${r['mgmt_fee']:>12,.0f}")
    print(f"    ─────────────────────────────────────")
    print(f"    Total Expenses:        ${r['total_annual_expenses']:>12,.0f}")

    print(f"\n  RETURNS")
    print(f"    NOI:                   ${r['noi']:>12,.0f}")
    print(f"    Annual Cash Flow:      ${r['annual_cash_flow']:>12,.0f}")
    print(f"    Monthly Cash Flow:     ${r['monthly_cash_flow']:>12,.2f}")
    print(f"    Cap Rate:                    {r['cap_rate']:>6.2f}%")
    print(f"    Cash-on-Cash Return:         {r['cash_on_cash']:>6.2f}%")
    print(sep)


# ── Example: 8120 Main St ──────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "~" * 60)
    print("  MAIN STREET, ELLICOTT CITY — ROI CALCULATOR")
    print("  Pre-loaded with Howard County FY2026 defaults")
    print("~" * 60)

    # Scenario 1: 8120 Main St — mixed-use, buy & rent both levels
    r1 = calculate_roi(
        purchase_price=599_900,
        down_payment_pct=20,
        rehab_cost=50_000,
        monthly_residential_rent=2_000,   # 2BR apartment (level 3)
        monthly_commercial_rent=1_500,    # retail storefront (level 1+2)
    )
    print_report(r1, "8120 Main St — Mixed-Use (retail + 2BR apt)")

    # Scenario 2: 8024 Main St — if it came back on market at last sale price
    r2 = calculate_roi(
        purchase_price=500_000,
        down_payment_pct=20,
        rehab_cost=25_000,
        monthly_residential_rent=2_495,   # current asking rent
        monthly_commercial_rent=1_200,    # current retail tenant
    )
    print_report(r2, "8024 Main St — Townhouse + Retail (hypothetical)")

    # Scenario 3: 8120 Main St — 50% down
    r3 = calculate_roi(
        purchase_price=599_900,
        down_payment_pct=50,
        rehab_cost=50_000,
        monthly_residential_rent=2_000,
        monthly_commercial_rent=1_500,
    )
    print_report(r3, "8120 Main St — 50% Down")

    # Scenario 4: 8120 Main St — All cash
    r4 = calculate_roi(
        purchase_price=599_900,
        down_payment_pct=100,
        rehab_cost=50_000,
        monthly_residential_rent=2_000,
        monthly_commercial_rent=1_500,
    )
    print_report(r4, "8120 Main St — All Cash (COCR: {:.2f}%)".format(
        r4["cash_on_cash"]))

    # Scenario 5: 8473 Main St — residential only, $389K
    r5 = calculate_roi(
        purchase_price=389_000,
        down_payment_pct=20,
        rehab_cost=15_000,
        monthly_residential_rent=2_200,   # 3BR historic home estimate
        monthly_commercial_rent=0,
    )
    print_report(r5, "8473 Main St — 3BR Residential ($389K)")

    # Scenario 6: 8473 Main St — all cash
    r6 = calculate_roi(
        purchase_price=389_000,
        down_payment_pct=100,
        rehab_cost=15_000,
        monthly_residential_rent=2_200,
        monthly_commercial_rent=0,
    )
    print_report(r6, "8473 Main St — All Cash (COCR: {:.2f}%)".format(
        r6["cash_on_cash"]))
