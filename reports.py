import io
import streamlit as st
import pandas as pd
from datetime import date, timedelta
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from database import (init_db, init_customers, init_bookings, init_trips,
                      init_finance, get_report)

def make_pdf(title, from_date, to_date, out, income, expense, profit):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    items = [
        Paragraph("Goods Transport Management System", styles["Title"]),
        Paragraph(f"{title} | {from_date} to {to_date}", styles["Heading3"]),
        Spacer(1, 12),
        Paragraph(f"Total Income: Rs.{income:,.0f} &nbsp;&nbsp; "
                  f"Total Expense: Rs.{expense:,.0f} &nbsp;&nbsp; "
                  f"Total Profit: Rs.{profit:,.0f}", styles["Normal"]),
        Spacer(1, 12),
    ]
    data = [list(out.columns)] + out.astype(str).values.tolist()
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6FA")]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    items.append(table)
    doc.build(items)
    return buf.getvalue()

def reports_page():
    init_db()
    init_customers()
    init_bookings()
    init_trips()
    init_finance()
    st.header("Reports")

    report_type = st.selectbox(
        "Report Type",
        ["Daily Report", "Monthly Report", "Truck Wise", "Customer Wise"])
    c1, c2 = st.columns(2)
    from_date = c1.date_input("From Date", date.today() - timedelta(days=30))
    to_date = c2.date_input("To Date", date.today())

    if from_date > to_date:
        st.error("From Date, To Date vida pazhasa irukkanum")
        return

    rows = get_report(str(from_date), str(to_date))
    if not rows:
        st.info("Indha date range la finance data illa")
        return

    df = pd.DataFrame(rows, columns=["Date", "Customer", "Truck", "Route",
                                     "Income", "Expense", "Profit"])

    if report_type == "Daily Report":
        out = df.groupby("Date")[["Income", "Expense", "Profit"]].sum().reset_index()
    elif report_type == "Monthly Report":
        df["Month"] = df["Date"].str[:7]
        out = df.groupby("Month")[["Income", "Expense", "Profit"]].sum().reset_index()
    elif report_type == "Truck Wise":
        out = df.groupby("Truck")[["Income", "Expense", "Profit"]].sum().reset_index()
    else:
        out = df.groupby("Customer")[["Income", "Expense", "Profit"]].sum().reset_index()

    income = df["Income"].sum()
    expense = df["Expense"].sum()
    profit = df["Profit"].sum()

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Income", f"₹{income:,.0f}")
    m2.metric("Total Expense", f"₹{expense:,.0f}")
    m3.metric("Total Profit", f"₹{profit:,.0f}")

    st.subheader(report_type)
    st.dataframe(out, use_container_width=True)
    st.bar_chart(out.set_index(out.columns[0])["Profit"], color="#1E3A5F")

    name = f"{report_type.replace(' ', '_')}_{from_date}_{to_date}"
    d1, d2 = st.columns(2)
    d1.download_button(
        "Download PDF",
        make_pdf(report_type, from_date, to_date, out, income, expense, profit),
        file_name=f"{name}.pdf", mime="application/pdf")
    d2.download_button(
        "Download Excel (CSV)",
        out.to_csv(index=False).encode("utf-8"),
        file_name=f"{name}.csv", mime="text/csv")