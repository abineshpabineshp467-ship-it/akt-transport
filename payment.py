import urllib.parse
import webbrowser
import streamlit as st
import pandas as pd
from database import (init_db, init_customers, init_bookings, init_trips,
                      init_finance, init_payments, get_payment_invoices,
                      add_payment, get_payments, delete_payment,
                      get_customer_phone)

def payment_page():
    init_db()
    init_customers()
    init_bookings()
    init_trips()
    init_finance()
    init_payments()
    st.header("Payment Tracking")

    invoices = get_payment_invoices()
    if not invoices:
        st.info("Payment ku Finance entry venum. Finance page la income save pannu")
        return

    df = pd.DataFrame(invoices, columns=["Invoice", "Customer", "Route",
                                         "Billed", "Paid"])
    df["Balance"] = df["Billed"] - df["Paid"]
    df["Status"] = df["Balance"].apply(lambda b: "Paid" if b <= 0 else "Pending")

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Billed", f"₹{df['Billed'].sum():,.0f}")
    m2.metric("Received", f"₹{df['Paid'].sum():,.0f}")
    m3.metric("Pending", f"₹{df['Balance'].sum():,.0f}")

    st.subheader("Add Payment")
    pending = df[df["Balance"] > 0]
    if pending.empty:
        st.success("Ellaa invoice um Paid. Pending illa 🎉")
    else:
        options = {
            f"INV-{int(r.Invoice):04d} | {r.Customer} | Balance ₹{r.Balance:,.0f}": r
            for r in pending.itertuples()
        }
        label = st.selectbox("Select Invoice", list(options.keys()))
        r = options[label]
        amount = st.number_input("Amount (₹)", min_value=0.0,
                                 max_value=float(r.Balance), step=500.0)
        c1, c2 = st.columns(2)
        mode = c1.selectbox("Mode", ["Cash", "UPI", "Bank Transfer", "Cheque"])
        date = c2.date_input("Date")
        if st.button("Save Payment"):
            if amount <= 0:
                st.error("Amount podu")
            elif amount > r.Balance:
                st.error(f"Amount balance vida adhigam (₹{r.Balance:,.0f})")
            else:
                add_payment(int(r.Invoice), r.Customer, amount, mode, str(date))
                st.success(f"₹{amount:,.0f} payment saved!")

                phone = get_customer_phone(r.Customer)
                balance_left = r.Balance - amount
                msg = (f"Vanakkam {r.Customer}, "
                       f"INV-{int(r.Invoice):04d} ku ₹{amount:,.0f} payment received. "
                       f"Balance: ₹{balance_left:,.0f}. Nandri!")
                digits = "".join(c for c in phone if c.isdigit())[-10:]
                wa_link = (f"https://wa.me/91{digits}"
                           f"?text={urllib.parse.quote(msg)}")
                webbrowser.open(wa_link)
                st.info("WhatsApp open aagudhu, Send press pannu")

    st.subheader("Customer Wise Pending")
    cust = (df.groupby("Customer")[["Billed", "Paid", "Balance"]].sum()
              .reset_index().sort_values("Balance", ascending=False))
    st.dataframe(cust, use_container_width=True, hide_index=True)

    st.subheader("All Invoices")
    out = df.copy()
    out["Invoice"] = out["Invoice"].apply(lambda x: f"INV-{int(x):04d}")
    st.dataframe(out, use_container_width=True, hide_index=True)

    st.subheader("Payment History")
    pays = get_payments()
    if pays:
        ph = pd.DataFrame(pays, columns=["ID", "Invoice", "Customer",
                                         "Amount", "Mode", "Date"])
        ph["Invoice"] = ph["Invoice"].apply(lambda x: f"INV-{int(x):04d}")
        st.dataframe(ph, use_container_width=True, hide_index=True)
        pid = st.number_input("Payment ID", min_value=1, step=1)
        if st.button("Delete Payment"):
            delete_payment(pid)
            st.rerun()
    else:
        st.info("No payments yet")