import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import (init_db, init_customers, init_bookings, init_trips,
                      init_finance, init_mileage, get_stats, get_finance_totals,
                      get_profit_by_truck, get_bookings, get_trips, get_report,
                      get_avg_mileage)

COMPANY = "AKT TRANSPORT"

MODULES = [
    ("🚚", "Truck", "#1E3A5F"), ("👥", "Customer", "#00838F"),
    ("📦", "Booking", "#F57C00"), ("🧭", "Trip", "#6A1B9A"),
    ("💰", "Finance", "#2E7D32"), ("🧾", "Invoice", "#E65100"),
    ("📊", "Reports", "#C62828"), ("⛽", "Mileage", "#455A64"),
]

def go(page):
    st.session_state.menu = page

def kpi(title, value, icon, color, sub=""):
    st.markdown(
        f'<div style="background:#fff;border-radius:16px;padding:16px 18px;'
        f'margin-bottom:14px;border-top:4px solid {color};'
        f'box-shadow:0 2px 10px rgba(0,0,0,0.08)">'
        f'<div style="display:flex;justify-content:space-between;align-items:center">'
        f'<div style="color:#6B7280;font-size:12px;font-weight:600;'
        f'text-transform:uppercase">{title}</div>'
        f'<div style="font-size:22px">{icon}</div></div>'
        f'<div style="font-size:30px;font-weight:700;color:{color};margin-top:6px">{value}</div>'
        f'<div style="color:#9CA3AF;font-size:12px;margin-top:2px">{sub}</div></div>',
        unsafe_allow_html=True)

def dashboard_page():
    init_db()
    init_customers()
    init_bookings()
    init_trips()
    init_finance()
    init_mileage()

    info = st.session_state.get("info") or {}
    name = info.get("name", "PANDIYARAJ")
    phone = info.get("phone", "")

    s = get_stats()
    income, expense, profit = get_finance_totals()
    avg_mileage = get_avg_mileage()

    css = ("<style>div.stButton > button{height:70px;font-size:16px;"
           "border-radius:14px;border:none;color:#fff}")
    for _, mname, color in MODULES:
        css += f".st-key-go_{mname} button{{background:{color};color:#fff}}"
    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)

    # ---------- WELCOME BANNER ----------
    today = date.today().strftime("%A, %d %B %Y")
    st.markdown(
        '<div style="background:linear-gradient(135deg,#F57C00,#FF9800);'
        'border-radius:18px;padding:22px 26px;color:#fff;margin-bottom:18px">'
        f'<div style="font-size:15px;font-weight:700;letter-spacing:0.5px">{COMPANY}</div>'
        f'<div style="font-size:13px;opacity:0.85;margin-top:10px">{today}</div>'
        '<div style="font-size:26px;font-weight:700;margin-top:6px">Welcome back 👋</div>'
        f'<div style="font-size:22px;font-weight:600;margin-top:2px">{name}</div>'
        f'<div style="font-size:14px;opacity:0.9;margin-top:4px">📞 {phone}</div>'
        f'<div style="font-size:13px;opacity:0.85;margin-top:8px">'
        f'{s["on_way"]} trip on the way · {s["pending"]} pending booking · '
        f'{s["free"]} free truck</div></div>',
        unsafe_allow_html=True)

    # ---------- KPI CARDS ----------
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Total Trucks", s["trucks"], "🚚", "#1E3A5F", "In your fleet")
    with c2:
        kpi("Free Trucks", s["free"], "🟢", "#2E7D32", "Ready for booking")
    with c3:
        kpi("Busy Trucks", s["busy"], "🔴", "#C62828", "On duty")
    with c4:
        kpi("Customers", s["customers"], "👥", "#00838F", "Registered")

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        kpi("Pending Bookings", s["pending"], "⏳", "#F57C00", "Waiting for trip")
    with c6:
        kpi("Trips On the Way", s["on_way"], "🧭", "#6A1B9A", "Running now")
    with c7:
        kpi("Completed Trips", s["completed"], "✅", "#2E7D32", "Delivered")
    with c8:
        kpi("Avg Mileage", f"{avg_mileage:.1f} KM/L" if avg_mileage else "-",
            "⛽", "#455A64", "All trucks")

    c9, c10, c11 = st.columns(3)
    with c9:
        kpi("Total Income", f"₹{income:,.0f}", "📈", "#1E3A5F", "All trips")
    with c10:
        kpi("Total Expense", f"₹{expense:,.0f}", "📉", "#F57C00", "Diesel, toll, other")
    with c11:
        kpi("Total Profit", f"₹{profit:,.0f}", "💰",
            "#2E7D32" if profit >= 0 else "#C62828", "Income - Expense")

    if s["trucks"]:
        pct = int(s["busy"] / s["trucks"] * 100)
        st.progress(pct / 100,
                    text=f"Fleet utilization: {pct}% ({s['busy']} of {s['trucks']} trucks busy)")

    # ---------- QUICK ACCESS ----------
    st.subheader("Quick Access")
    cols = st.columns(4)
    for i, (icon, mname, color) in enumerate(MODULES):
        with cols[i % 4]:
            st.button(f"{icon} {mname}", key=f"go_{mname}", on_click=go,
                      args=(mname,), use_container_width=True)

    # ---------- CHARTS ----------
    ch1, ch2 = st.columns(2)
    with ch1:
        st.subheader("Income vs Expense (30 days)")
        rows = get_report(str(date.today() - timedelta(days=30)), str(date.today()))
        if rows:
            df = pd.DataFrame(rows, columns=["Date", "Customer", "Truck", "Route",
                                             "Income", "Expense", "Profit"])
            daily = df.groupby("Date")[["Income", "Expense"]].sum()
            st.bar_chart(daily, color=["#1E3A5F", "#F57C00"])
        else:
            st.info("Finance entry add pannina chart varum")
    with ch2:
        st.subheader("Profit by Truck")
        data = get_profit_by_truck()
        if data:
            df = pd.DataFrame(data, columns=["Truck", "Profit"]).set_index("Truck")
            st.bar_chart(df, color="#2E7D32")
        else:
            st.info("Finance entry add pannina chart varum")

    # ---------- TABLES ----------
    st.subheader("Active Trips")
    active = [t for t in get_trips() if t[6] == "On the Way"]
    if active:
        df = pd.DataFrame(active, columns=["Trip ID", "Booking", "Truck", "Driver",
                                           "Route", "KM", "Status"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No active trips")

    st.subheader("Recent Bookings")
    rows = get_bookings()[:5]
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Customer", "Truck", "Pickup", "Drop",
                                         "Goods", "Weight", "Date", "Status"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No bookings yet")