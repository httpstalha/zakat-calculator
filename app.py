"""Streamlit dashboard for the Zakat Calculator."""
from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import streamlit as st  # noqa: E402

from zakatcalc.analytics import breakdown_percentages, sensitivity  # noqa: E402
from zakatcalc.calculator import DISCLAIMER, ZakatInput, calculate_zakat  # noqa: E402
from zakatcalc.messages import roman_urdu_summary  # noqa: E402
from zakatcalc.models import Assets, Liabilities, MetalRates  # noqa: E402
from zakatcalc.nisab import nisab_report  # noqa: E402
from zakatcalc.planner import plan_instalments  # noqa: E402
from zakatcalc.ushr import calculate_ushr  # noqa: E402

st.set_page_config(page_title="Zakat Calculator", layout="wide")
st.title("Zakat Calculator")
st.caption(DISCLAIMER)

with st.sidebar:
    st.header("Metal rates (PKR per gram)")
    gold_rate = st.number_input("Gold rate / gram", min_value=1.0, value=24000.0)
    silver_rate = st.number_input("Silver rate / gram", min_value=1.0, value=320.0)
    basis = st.radio("Nisab basis", ["silver", "gold"], index=0)
    hawl = st.checkbox("Hawl complete (wealth held one lunar year)", value=True)
    rates = MetalRates(Decimal(str(gold_rate)), Decimal(str(silver_rate)))
    report = nisab_report(rates)
    st.metric("Silver nisab", f"PKR {report['silver_nisab_pkr']:,.2f}")
    st.metric("Gold nisab", f"PKR {report['gold_nisab_pkr']:,.2f}")
    st.caption(report["note"])

tab_money, tab_ushr, tab_plan = st.tabs(["Monetary zakat", "Ushr (produce)", "Payment plan"])

with tab_money:
    col1, col2 = st.columns(2)
    with col1:
        cash = st.number_input("Cash (PKR)", min_value=0.0, value=85000.0)
        bank = st.number_input("Bank balances (PKR)", min_value=0.0, value=640000.0)
        gold_grams = st.number_input("Gold (grams)", min_value=0.0, value=58.32)
        karat = st.selectbox("Gold karat", [24, 22, 21, 18], index=1)
        silver_grams = st.number_input("Silver (grams)", min_value=0.0, value=0.0)
        inventory = st.number_input("Business inventory (PKR)", min_value=0.0, value=0.0)
    with col2:
        receivables = st.number_input("Receivables / udhaar (PKR)", min_value=0.0, value=0.0)
        recv_frac = st.slider("Collectible fraction", 0.0, 1.0, 1.0)
        investments = st.number_input("Investments / shares (PKR)", min_value=0.0, value=0.0)
        inv_frac = st.slider("Zakatable fraction of investments", 0.0, 1.0, 1.0)
        rental = st.number_input("Rental income held (PKR)", min_value=0.0, value=0.0)
        debts = st.number_input("Immediate debts (PKR)", min_value=0.0, value=0.0)
        long_term = st.number_input("Long-term loans (PKR)", min_value=0.0, value=0.0)
        include_long = st.checkbox("Deduct long-term loans too", value=False)

    zakat_input = ZakatInput(
        assets=Assets(
            cash=Decimal(str(cash)), bank_balances=Decimal(str(bank)),
            gold_grams=Decimal(str(gold_grams)), gold_karat=int(karat),
            silver_grams=Decimal(str(silver_grams)),
            business_inventory=Decimal(str(inventory)),
            receivables=Decimal(str(receivables)),
            receivables_collectible_fraction=Decimal(str(recv_frac)),
            investments=Decimal(str(investments)),
            investments_zakatable_fraction=Decimal(str(inv_frac)),
            rental_income_held=Decimal(str(rental)),
        ),
        liabilities=Liabilities(
            immediate_debts=Decimal(str(debts)),
            long_term_loans=Decimal(str(long_term)),
            include_long_term_loans=include_long,
        ),
        rates=rates, nisab_basis=basis, hawl_completed=hawl,
    )
    result = calculate_zakat(zakat_input)
    m1, m2, m3 = st.columns(3)
    m1.metric("Net wealth", f"PKR {float(result.net_wealth):,.2f}")
    m2.metric("Nisab", f"PKR {float(result.nisab_pkr):,.2f}")
    m3.metric("Zakat due (2.5%)", f"PKR {float(result.zakat_due):,.2f}")
    st.write(result.reason)
    st.bar_chart(breakdown_percentages(result))
    st.subheader("Sensitivity to metal rates")
    st.table(sensitivity(zakat_input))
    st.subheader("Roman Urdu summary")
    st.code(roman_urdu_summary(result))

with tab_ushr:
    kg = st.number_input("Produce (kg)", min_value=0.0, value=2000.0)
    irrigation = st.selectbox("Irrigation", ["rain_fed", "irrigated", "mixed"])
    price = st.number_input("Price per kg (PKR)", min_value=0.0, value=120.0)
    ushr = calculate_ushr(Decimal(str(kg)), irrigation, price_per_kg=Decimal(str(price)))
    st.write(ushr.reason)
    st.metric("Ushr due", f"{ushr.ushr_kg} kg")

with tab_plan:
    due = st.number_input("Zakat due (PKR)", min_value=0.0, value=float(result.zakat_due))
    months = st.slider("Instalments (months)", 1, 24, 12)
    paid = st.number_input("Already paid (PKR)", min_value=0.0, value=0.0)
    if paid <= due:
        plan = plan_instalments(Decimal(str(due)), months=months, already_paid=Decimal(str(paid)))
        st.write(f"Remaining PKR {float(plan.remaining):,.2f} "
                 f"({plan.progress_pct}% paid)")
        st.table({"Instalment (PKR)": [float(i) for i in plan.instalments]})
        st.caption(plan.categories_note)
    else:
        st.error("Already paid cannot exceed zakat due.")
