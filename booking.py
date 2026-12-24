import streamlit as st
import pandas as pd
from database import (init_db, init_customers, init_bookings, get_customers,
                      get_free_trucks, add_booking, get_bookings,
                      update_booking_status, delete_booking)

def booking_page():
    init_db()
    init_customers()
    init_bookings()
    st.header("Booking Management")

    customers = get_customers()
    free_trucks = get_free_trucks()

    if not customers:
        st.warning("Mudhalla Customer page la customer add pannu")
        return
    if not free_trucks:
        st.warning("Free truck illa. Truck add pannu, illa oru booking Completed aakku")

    customer = st.selectbox("Customer", [c[1] for c in customers])
    truck_map = {f"{t[1]} ({t[2]}, {t[3]} Tons)": t for t in free_trucks}
    truck_label = st.selectbox("Free Truck", list(truck_map.keys())) if free_trucks else None
    pickup = st.text_input("Pickup Location")
    drop = st.text_input("Drop Location")
    goods = st.text_input("Goods Type")
    weight = st.number_input("Weight (Tons)", min_value=0.5, step=0.5)
    date = st.date_input("Booking Date")

    if st.button("Book Now"):
        if not (truck_label and pickup and drop):
            st.error("Truck, Pickup and Drop are required")
        else:
            truck = truck_map[truck_label]
            if weight > truck[3]:
                st.error(f"Weight {weight} T, truck capacity {truck[3]} T vida adhigam. Vera truck select pannu")
            else:
                add_booking(customer, truck[1], pickup, drop, goods, weight, str(date))
                st.success(f"Booking confirmed: {customer} | {truck[1]}")
                st.rerun()

    st.subheader("All Bookings")
    rows = get_bookings()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Customer", "Truck", "Pickup",
                                         "Drop", "Goods", "Weight", "Date", "Status"])
        st.dataframe(df, use_container_width=True)

        bid = st.number_input("Booking ID", min_value=1, step=1)
        status = st.selectbox("New Status", ["Pending", "On the Way", "Completed"])
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Update Status"):
                update_booking_status(bid, status)
                st.rerun()
        with c2:
            if st.button("Delete Booking"):
                delete_booking(bid)
                st.rerun()
    else:
        st.info("No bookings yet")