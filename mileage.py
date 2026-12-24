import streamlit as st
import pandas as pd
from database import (init_db, init_mileage, get_trucks, get_last_km,
                      add_mileage, get_mileage, get_mileage_summary,
                      delete_mileage)

def mileage_page():
    init_db()
    init_mileage()
    st.header("Mileage Calculation")

    trucks = get_trucks()
    if not trucks:
        st.warning("Mudhalla Truck page la truck add pannu")
        return

    truck_no = st.selectbox("Truck", [t[1] for t in trucks])
    last_km = float(get_last_km(truck_no))
    if last_km > 0:
        st.caption(f"Last End KM: {last_km:,.0f} (Start KM automatic ah vandhuduchu)")

    date = st.date_input("Date")
    c1, c2 = st.columns(2)
    start_km = c1.number_input("Start KM", min_value=0.0, value=last_km,
                               step=10.0, key=f"start_{truck_no}_{last_km}")
    end_km = c2.number_input("End KM", min_value=0.0, value=last_km,
                             step=10.0, key=f"end_{truck_no}_{last_km}")
    c3, c4 = st.columns(2)
    diesel = c3.number_input("Diesel Filled (Litres)", min_value=0.0, step=5.0)
    price = c4.number_input("Diesel Price per Litre (₹)", min_value=0.0,
                            value=95.0, step=1.0)

    if end_km > start_km and diesel > 0:
        distance = end_km - start_km
        m1, m2, m3 = st.columns(3)
        m1.metric("Distance", f"{distance:,.0f} KM")
        m2.metric("Mileage", f"{distance / diesel:.2f} KM/L")
        m3.metric("Cost per KM", f"₹{diesel * price / distance:.2f}")

    if st.button("Save Mileage"):
        if end_km <= start_km:
            st.error("End KM, Start KM vida adhigama irukkanum")
        elif diesel <= 0:
            st.error("Diesel litres 0 vida adhigama irukkanum")
        else:
            add_mileage(truck_no, str(date), start_km, end_km, diesel, price)
            st.success(f"{truck_no} mileage saved!")
            st.rerun()

    st.subheader("Truck Wise Average")
    summary = get_mileage_summary()
    if summary:
        df = pd.DataFrame(summary, columns=["Truck", "Total KM", "Diesel (L)",
                                            "Diesel Cost", "Avg KM/L", "Cost/KM"])
        st.dataframe(df.round(2), use_container_width=True)
    else:
        st.info("No mileage data yet")

    st.subheader("All Mileage Entries")
    rows = get_mileage()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Truck", "Date", "Start KM", "End KM",
                                         "KM", "Diesel", "Price", "Cost",
                                         "KM/L", "Cost/KM"])
        st.dataframe(df.round(2), use_container_width=True)

        mid = st.number_input("Mileage ID", min_value=1, step=1)
        if st.button("Delete Entry"):
            delete_mileage(mid)
            st.rerun()