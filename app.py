import streamlit as st
import numpy as np
import pandas as pd
import json
import math

# Page configuration
st.set_page_config(
    layout="wide",
    page_title="CVL - AI Business Helper (NUR-2)",
    page_icon="🏥"
)

# -------------------------------------------------------------
# 1. CONSTANTS & DEFAULT FIXTURES (Page 83-85)
# -------------------------------------------------------------
D0 = 80
BASE_PRICE = 25.0
FIXED_COST = 700.0
VAR_COST_PER_UNIT = 5.0  # Educator $2 + Materials $2 + Cleaning $1

# -------------------------------------------------------------
# 2. STATE INITIALIZATION
# -------------------------------------------------------------
if "team_id" not in st.session_state:
    st.session_state.update({
        "team_id": "CVL-NUR-01",
        "course": "Precalculus",
        "pathway_id": "NUR-2",
        "level": "Advanced",
        "state_version": 1,
        "simulation_month": 1,
        "price": 25.0,
        "staff_hours": 30.0,
        "hours_per_unit": 0.5,
        "venue_seats": 60,
        "no_show_rate": 0.0,
        "capital": 6000.0,
        "cash": 4000.0,
        "equipment_assets": 1500.0,
        "pre_opening_expense": 500.0,
        "ledger": [
            {"month": "Startup", "type": "Capital", "amount": 6000.0, "desc": "Owner contribution"},
            {"month": "Startup", "type": "Asset", "amount": -1500.0, "desc": "Equipment"},
            {"month": "Startup", "type": "Expense", "amount": -500.0, "desc": "Pre-opening setup"}
        ],
        "disruption_active": False,
        "review_status": "PENDING STUDENT REVIEW",
        "decision_memo": "",
        "campaign_cost": 0.0,
        "campaigns": []
    })

# -------------------------------------------------------------
# 3. SIDEBAR NAVIGATION & CONTROLS
# -------------------------------------------------------------
with st.sidebar:
    st.subheader("🏫 CVL Simulation Controls")
    st.text_input("Team ID", value=st.session_state.team_id, key="team_id")
    
    level_choice = st.selectbox("Course Challenge Level", ["Foundation", "Applied", "Advanced"], index=2)
    st.session_state.level = level_choice
    
    st.divider()
    st.metric("Spendable Cash Reserve", f"${st.session_state.cash:,.2f}")
    st.metric("Equipment Assets", f"${st.session_state.equipment_assets:,.2f}")
    st.metric("Current Month", f"Month {st.session_state.simulation_month}")

    st.divider()
    st.subheader("⚠️ Simulated Disruptions")
    disrupt = st.checkbox("Venue Availability drops 20%", value=st.session_state.disruption_active)
    st.session_state.disruption_active = disrupt
    if disrupt:
        st.session_state.venue_seats = 48
        st.error("🚨 DISRUPTION: Venue capacity cut by 20% to 48 seats!")
    else:
        st.session_state.venue_seats = 60

    st.divider()
    st.subheader("💾 Snapshot Export")
    snapshot_data = {
        "team_id": st.session_state.team_id,
        "course": st.session_state.course,
        "pathway_id": st.session_state.pathway_id,
        "level": st.session_state.level,
        "state_version": st.session_state.state_version,
        "simulation_month": st.session_state.simulation_month,
        "cash": st.session_state.cash,
        "price": st.session_state.price,
        "venue_seats": st.session_state.venue_seats,
        "ledger": st.session_state.ledger
    }
    json_snapshot = json.dumps(snapshot_data, indent=2)
    st.download_button("Export Snapshot (JSON)", json_snapshot, "cvl_snapshot.json", "application/json")

# -------------------------------------------------------------
# 4. MAIN DASHBOARD HEADER
# -------------------------------------------------------------
st.title("🏥 AI Business Helper — Nurse-Led Health Education")
st.caption("Career Venture Lab • Precalculus • Advanced Level • Simulation ID: NUR-2")

t = st.session_state.simulation_month
if st.session_state.level == "Advanced":
    seasonal_demand = int(round(D0 * (1 + 0.20 * math.sin(2 * math.pi * (t - 1) / 12))))
else:
    seasonal_demand = D0

capacity_limit = min(math.floor(st.session_state.staff_hours / st.session_state.hours_per_unit), st.session_state.venue_seats)
sold_units = min(seasonal_demand, capacity_limit)
revenue = sold_units * st.session_state.price
variable_cost = VAR_COST_PER_UNIT * sold_units
total_monthly_cost = FIXED_COST + variable_cost + st.session_state.campaign_cost
net_profit = revenue - total_monthly_cost

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric("Price per Seat (p)", f"${st.session_state.price:,.2f}")
with c2:
    st.metric("Current Demand D(t)", f"{seasonal_demand} seats", f"Base D₀: {D0}")
with c3:
    st.metric("Fulfillment Capacity", f"{capacity_limit} seats", f"Venue limit: {st.session_state.venue_seats}")
with c4:
    st.metric("Projected Monthly Profit", f"${net_profit:,.2f}", f"Sold: {sold_units}")
with c5:
    st.metric("Approval Status", st.session_state.review_status)

st.divider()

# -------------------------------------------------------------
# 5. TABS
# -------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📐 Math Skills (Precalculus Advanced)",
    "📊 Report Center",
    "🤖 AI Departmental Assistants",
    "📢 Marketing Studio",
    "📝 Decision Memo & Advance"
])

with tab1:
    st.header("📐 Advanced Precalculus: Trigonometric Seasonal Model")
    st.info(
        "**Mathematical Equation**: "
        r"$D(t) = 80 \cdot \left[1 + 0.20 \cdot \sin\left(\frac{2\pi(t - 1)}{12}\right)\right]$"
        "\n\n**Average Cost**: "
        r"$A(s) = \frac{700}{s} + 5$"
    )
    
    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown("### 📈 Demand Curve vs. Capacity Cap ($t = 1 \\dots 12$)")
        m_range = np.arange(1, 13)
        demands_plot = [int(round(D0 * (1 + 0.20 * np.sin(2 * np.pi * (m - 1) / 12)))) for m in m_range]
        sales_plot = [min(d, capacity_limit) for d in demands_plot]
        
        df_plot = pd.DataFrame({
            "Month": m_range,
            "Demand D(t)": demands_plot,
            "Realized Sales": sales_plot,
            "Capacity Cap": [capacity_limit] * 12
        }).set_index("Month")
        st.line_chart(df_plot)
        st.caption("Month 4 (Peak): 96 seats (unserved demand!). Month 10 (Trough): 64 seats.")

    with col_m2:
        st.markdown("### 📉 Average Cost Curve: $A(q) = \\frac{700}{q} + 5$")
        q_range = np.arange(1, 61)
        ac_plot = [(FIXED_COST / q) + VAR_COST_PER_UNIT for q in q_range]
        df_ac = pd.DataFrame({"Completed Seats (q)": q_range, "Average Cost ($)": ac_plot}).set_index("Completed Seats (q)")
        st.line_chart(df_ac)
        st.caption(f"At capacity q={capacity_limit}, average cost reaches minimum ${FIXED_COST/capacity_limit + VAR_COST_PER_UNIT:.2f}/seat.")

with tab2:
    st.header("📊 Report Center — Month " + str(st.session_state.simulation_month))
    r_col1, r_col2 = st.columns(2)
    with r_col1:
        st.markdown("### Income Statement")
        st.table(pd.DataFrame({
            "Item": ["Gross Revenue", "Variable Costs ($5/seat)", "Fixed Overhead", "Campaign Costs", "Net Operating Profit"],
            "Amount": [f"${revenue:,.2f}", f"${variable_cost:,.2f}", f"${FIXED_COST:,.2f}", f"${st.session_state.campaign_cost:,.2f}", f"${net_profit:,.2f}"]
        }))
    with r_col2:
        st.markdown("### Cash Flow Reconciliation")
        st.table(pd.DataFrame({
            "Line": ["Beginning Cash", "Operating Cash Inflow", "Closing Cash Balance"],
            "Amount": [f"${st.session_state.cash:,.2f}", f"${net_profit:,.2f}", f"${st.session_state.cash + net_profit:,.2f}"]
        }))

with tab3:
    st.header("🤖 AI Departmental Assistants (Snapshot Analysis)")
    a_col1, a_col2 = st.columns(2)
    with a_col1:
        st.markdown("#### 💵 Finance Specialist")
        st.success(f"**Recommendation**: Baseline price $25.00 yields ${net_profit:,.2f} profit. Average cost per seat: ${total_monthly_cost/max(1, sold_units):,.2f}.")
    with a_col2:
        st.markdown("#### ⚙️ Operations Planner")
        if sold_units < seasonal_demand:
            st.warning(f"**Capacity Bottleneck**: Lost {seasonal_demand - sold_units} seats of demand due to capacity cap ({capacity_limit} seats).")
        else:
            st.success("All requested demand served.")

with tab4:
    st.header("📢 Marketing Studio")
    ad_budget = st.number_input("Campaign Budget ($)", min_value=0.0, max_value=500.0, value=0.0, step=50.0)
    if st.button("Configure Campaign"):
        st.session_state.campaign_cost = ad_budget
        st.success(f"Configured campaign for ${ad_budget:,.2f}.")

with tab5:
    st.header("📝 Student Decision Memo & Verification")
    memo = st.text_area("Why are you approving this round? (Precalculus justification):", value=st.session_state.decision_memo)
    if st.button("Approve Decision & Advance Month"):
        st.session_state.cash += net_profit
        st.session_state.simulation_month += 1
        st.session_state.state_version += 1
        st.session_state.review_status = "APPROVED"
        st.session_state.decision_memo = memo
        st.success(f"Advanced to Month {st.session_state.simulation_month}! New Cash Balance: ${st.session_state.cash:,.2f}")
