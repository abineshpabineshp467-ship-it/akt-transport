import streamlit as st
import pandas as pd
from database import (init_db, init_customers, init_bookings, init_trips,
                      get_pending_bookings, start_trip, complete_trip,
                      get_trips, delete_trip)

def trip_page():
    init_db()
    init_customers()
    init_bookings()
    init_trips()
    st.header("Trip Management")

    pending = get_pending_bookings()
    if not pending:
        st.info("Pending booking illa. Booking page la pudhu booking pannu")
    else:
        options = {
            f"#{b[0]} | {b[1]} | {b[2]} | {b[3]} to {b[4]}": b for b in pending
        }
        label = st.selectbox("Select Booking", list(options.keys()))
        b = options[label]
        st.write(f"Truck: {b[2]}  |  Driver: {b[5] or '-'}")
        distance = st.number_input("Distance (KM)", min_value=1.0, step=10.0)

        if st.button("Start Trip"):
            start_trip(b[0], b[2], b[5] or "", f"{b[3]} to {b[4]}", distance)
            st.success(f"Trip started: {b[2]} | {b[3]} to {b[4]}")
            st.rerun()

    st.subheader("All Trips")
    rows = get_trips()
    if rows:
        df = pd.DataFrame(rows, columns=["Trip ID", "Booking", "Truck", "Driver",
                                         "Route", "KM", "Status"])
        st.dataframe(df, use_container_width=True)

        tid = st.number_input("Trip ID", min_value=1, step=1)
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Complete Trip"):
                complete_trip(tid)
                st.rerun()
        with c2:
            if st.button("Delete Trip"):
                delete_trip(tid)
                st.rerun()
    else:
        st.info("No trips yet")