import io
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from database import (init_db, init_customers, init_bookings, init_trips,
                      init_finance, get_invoice_list, get_invoice_detail)

ORANGE = colors.HexColor("#E65100")
LIGHT = colors.HexColor("#FFF3E0")

def make_invoice(d):
    (fid, customer, phone, address, truck, driver, pickup, drop,
     goods, weight, date, distance, income) = d
    inv_no = f"INV-{fid:04d}"

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=styles["Title"], textColor=ORANGE)
    right = ParagraphStyle("r", parent=styles["Normal"], alignment=2)

    items = [
        Paragraph("Goods Transport Management System", title),
        Paragraph("INVOICE", styles["Heading2"]),
        Spacer(1, 6),
    ]

    head = Table([
        [Paragraph(f"<b>Invoice No:</b> {inv_no}", styles["Normal"]),
         Paragraph(f"<b>Date:</b> {date}", right)],
    ], colWidths=[260, 260])
    items += [head, Spacer(1, 10)]

    items.append(Paragraph("<b>Bill To</b>", styles["Normal"]))
    items.append(Paragraph(customer, styles["Normal"]))
    if phone:
        items.append(Paragraph(f"Phone: {phone}", styles["Normal"]))
    if address:
        items.append(Paragraph(address.replace("\n", "<br/>"), styles["Normal"]))
    items.append(Spacer(1, 14))

    data = [
        ["Description", "Details"],
        ["Route", f"{pickup} to {drop}"],
        ["Goods", f"{goods}  ({weight:g} Tons)"],
        ["Truck / Driver", f"{truck}  /  {driver or '-'}"],
        ["Distance", f"{distance:g} KM"],
    ]
    t = Table(data, colWidths=[140, 380])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ORANGE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    items += [t, Spacer(1, 14)]

    total = Table([["Total Amount", f"Rs. {income:,.2f}"]], colWidths=[380, 140])
    total.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("TEXTCOLOR", (1, 0), (1, 0), ORANGE),
        ("FONTSIZE", (0, 0), (-1, -1), 13),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    items += [total, Spacer(1, 30),
              Paragraph("Thank you for your business!", styles["Normal"])]

    doc.build(items)
    return buf.getvalue(), inv_no

def invoice_page():
    init_db()
    init_customers()
    init_bookings()
    init_trips()
    init_finance()
    st.header("Invoice")

    rows = get_invoice_list()
    if not rows:
        st.info("Invoice ku Finance entry venum. Finance page la income save pannu")
        return

    options = {
        f"INV-{r[0]:04d} | {r[1]} | {r[3]} | ₹{r[5]:,.0f}": r[0] for r in rows
    }
    label = st.selectbox("Select Invoice", list(options.keys()))
    d = get_invoice_detail(options[label])

    pdf, inv_no = make_invoice(d)

    c1, c2, c3 = st.columns(3)
    c1.metric("Customer", d[1])
    c2.metric("Route", f"{d[6]} to {d[7]}")
    c3.metric("Amount", f"₹{d[12]:,.0f}")

    st.download_button("📄 Download Invoice PDF", pdf,
                       file_name=f"{inv_no}.pdf", mime="application/pdf")