import streamlit as st
import pandas as pd
from database import (init_db, init_customers, init_bookings, init_trips,
                      init_finance, get_completed_trips, add_finance,
                      get_finance, get_finance_totals, delete_finance)

def finance_page():
    init_db()
    init_customers()
    init_bookings()
    init_trips()
    init_finance()
    st.header("Finance Management")

    trips = get_completed_trips()
    if not trips:
        st.info("Finance entry ku Completed trip illa. Trip page la oru trip Complete pannu")
    else:
        options = {f"Trip #{t[0]} | {t[1]} | {t[2]} | {t[3]:.0f} KM": t for t in trips}
        label = st.selectbox("Completed Trip", list(options.keys()))
        t = options[label]

        income = st.number_input("Income (₹)", min_value=0.0, step=500.0)
        diesel = st.number_input("Diesel Expense (₹)", min_value=0.0, step=100.0)
        toll = st.number_input("Toll Expense (₹)", min_value=0.0, step=50.0)
        other = st.number_input("Other Expense (₹)", min_value=0.0, step=50.0)

        profit = income - (diesel + toll + other)
        if profit >= 0:
            st.success(f"Profit: ₹{profit:,.2f}")
        else:
            st.error(f"Loss: ₹{abs(profit):,.2f}")

        if st.button("Save Finance"):
            if income <= 0:
                st.error("Income podu")
            else:
                add_finance(t[0], t[1], t[2], income, diesel, toll, other)
                st.success("Finance saved!")
                st.rerun()

    st.subheader("Summary")
    inc, exp, prof = get_finance_totals()
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Income", f"₹{inc:,.0f}")
    c2.metric("Total Expense", f"₹{exp:,.0f}")
    c3.metric("Total Profit", f"₹{prof:,.0f}")

    st.subheader("All Finance Entries")
    rows = get_finance()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Trip", "Truck", "Route", "Income",
                                         "Diesel", "Toll", "Other", "Profit"])
        st.dataframe(df, use_container_width=True)

        fid = st.number_input("Finance ID", min_value=1, step=1)
        if st.button("Delete Entry"):
            delete_finance(fid)
            st.rerun()
    else:
        st.info("No finance entries yet")