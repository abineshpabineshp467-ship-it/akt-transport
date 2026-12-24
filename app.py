import streamlit as st
from truck import truck_page
from customer import customer_page
from booking import booking_page
from trip import trip_page
from finance import finance_page
from invoice import invoice_page
from payment import payment_page
from reports import reports_page
from mileage import mileage_page
from dashboard import dashboard_page
from database import init_users, login_user

COMPANY = "AKT TRANSPORT GARGO"
CITY = "Theni, Tamil Nadu"

st.set_page_config(page_title=COMPANY, page_icon="🚚", layout="wide")
init_users()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.info = None

LOGO_SVG = """
<svg viewBox="0 0 400 260" width="100%" style="max-width:600px" role="img" aria-label="AKT TRANSPORT GARGO">
  <path d="M60 92 Q120 40 170 60 Q200 72 215 58 Q240 36 270 54 Q300 70 330 40 L338 52 Q305 88 270 72 Q240 56 215 76 Q190 94 165 78 Q120 60 60 92 Z" fill="#FFFFFF"/>
  <path d="M248 40 Q262 14 290 22 Q302 28 298 42 Q284 36 270 46 Z" fill="#FFFFFF"/>
  <circle cx="276" cy="30" r="3" fill="#E65100"/>
  <text x="200" y="168" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-size="44" font-weight="900" fill="#FFFFFF" letter-spacing="-1">AKT TRANSPORT</text>
  <rect x="60" y="184" width="280" height="2.5" fill="#FFFFFF" opacity="0.85"/>
  <text x="200" y="214" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="600" letter-spacing="3" fill="#FFFFFF">GARGO · THENI</text>
</svg>
"""

def login_page():
    st.markdown("""
    <style>
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {display:none;}
    .stApp {background: linear-gradient(135deg, #F57C00 0%, #FF9800 100%);}
    [data-testid="stForm"] {background:#fff; border:none; border-radius:16px;
        padding:24px; box-shadow:0 8px 30px rgba(0,0,0,0.25);}
    [data-testid="stForm"] label, [data-testid="stForm"] p {color:#1F2937 !important;}
    [data-testid="stForm"] div[data-baseweb="input"],
    [data-testid="stForm"] div[data-baseweb="base-input"] {
        background:#FFF3E0 !important; border-radius:8px;}
    [data-testid="stForm"] input {
        background:#FFF3E0 !important; color:#1F2937 !important;
        -webkit-text-fill-color:#1F2937 !important; caret-color:#1F2937;}
    [data-testid="stForm"] svg {fill:#E65100; color:#E65100;}
    [data-testid="stForm"] button {
        background:#E65100 !important; border:none !important;}
    [data-testid="stForm"] button p {color:#FFFFFF !important;}
    </style>
    """, unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 2.2, 1])
    with mid:
        st.markdown(f'<div style="text-align:center;margin:10px 0 18px">{LOGO_SVG}</div>',
                    unsafe_allow_html=True)

        with st.form("login_form"):
            st.markdown("**Sign in to your account**")
            uid = st.text_input("Login ID")
            pwd = st.text_input("Password", type="password")
            ok = st.form_submit_button("Login", use_container_width=True)

        if ok:
            user = login_user(uid.strip(), pwd)
            if user:
                st.session_state.logged_in = True
                st.session_state.info = user
                st.rerun()
            else:
                st.error("Wrong Login ID or Password")

        st.markdown(
            f"<div style='text-align:center;color:#fff;opacity:0.8;font-size:13px;"
            f"margin-top:20px'>© 2026 {COMPANY}</div>",
            unsafe_allow_html=True)

if not st.session_state.logged_in or not st.session_state.info:
    login_page()
    st.stop()

info = st.session_state.info

# ---------- MAIN THEME ----------
st.markdown("""
<style>
.stApp {background: linear-gradient(180deg, #FFF3E0 0%, #FFFFFF 100%);}
.block-container {max-width: 1250px; padding-top: 2rem;}
h1 {text-align:center; color:#E65100 !important; font-weight:700;}
h2, h3 {color:#E65100 !important;}

[data-testid="stSidebar"] {background: linear-gradient(180deg, #F57C00 0%, #E65100 100%);}
[data-testid="stSidebar"] * {color:#FFFFFF !important;}
[data-testid="stSidebar"] button {
    background: rgba(255,255,255,0.2) !important;
    border: 1px solid rgba(255,255,255,0.5) !important;
    border-radius: 10px;}
[data-testid="stSidebar"] hr {border-color: rgba(255,255,255,0.3);}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
initial = info["name"][0].upper()
st.sidebar.markdown(f"""
<div style="text-align:center;padding:10px 0 4px">
    <div style="font-size:20px;font-weight:700">🚚 {COMPANY}</div>
    <div style="font-size:12px;opacity:0.85">{CITY}</div>
</div>
<div style="background:rgba(255,255,255,0.2);border-radius:14px;padding:16px;
            margin:14px 0;text-align:center">
    <div style="width:56px;height:56px;border-radius:50%;background:#1E3A5F;
                margin:0 auto 8px;display:flex;align-items:center;
                justify-content:center;font-size:26px;font-weight:700">{initial}</div>
    <div style="font-size:17px;font-weight:600">{info['name']}</div>
    <div style="font-size:13px;opacity:0.9;margin-top:4px">📞 {info['phone']}</div>
    <div style="display:inline-block;margin-top:8px;padding:2px 12px;border-radius:10px;
                background:#2E7D32;font-size:11px">● Online</div>
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio(
    "Menu",
    ["Home", "Truck", "Customer", "Booking", "Trip", "Finance",
     "Invoice", "Payment", "Reports", "Mileage"],
    key="menu")

st.sidebar.markdown("---")
if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.info = None
    st.rerun()

# ---------- PAGES ----------
if menu == "Home":
    dashboard_page()
elif menu == "Truck":
    truck_page()
elif menu == "Customer":
    customer_page()
elif menu == "Booking":
    booking_page()
elif menu == "Trip":
    trip_page()
elif menu == "Finance":
    finance_page()
elif menu == "Invoice":
    invoice_page()
elif menu == "Payment":
    payment_page()
elif menu == "Reports":
    reports_page()
elif menu == "Mileage":
    mileage_page()