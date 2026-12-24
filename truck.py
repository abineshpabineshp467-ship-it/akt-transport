import streamlit as st
import pandas as pd
from database import init_db, add_truck, get_trucks, delete_truck, update_truck

def truck_page():
    init_db()
    st.header("Truck Management")

    tab_add, tab_edit = st.tabs(["➕ Add Truck", "✏️ Edit Truck"])

    with tab_add:
        truck_no = st.text_input("Truck Number")
        driver = st.text_input("Driver Name")
        capacity = st.number_input("Capacity (Tons)", min_value=1)
        if st.button("Add Truck"):
            if truck_no and driver:
                add_truck(truck_no, driver, capacity)
                st.success(f"Truck {truck_no} saved!")
                st.rerun()
            else:
                st.error("Truck Number and Driver are required")

    with tab_edit:
        rows = get_trucks()
        if not rows:
            st.info("Edit panna truck illa")
        else:
            options = {f"#{r[0]} | {r[1]} | {r[2]}": r for r in rows}
            label = st.selectbox("Select Truck", list(options.keys()))
            r = options[label]
            new_no = st.text_input("Truck Number", value=r[1], key=f"e_no_{r[0]}")
            new_driver = st.text_input("Driver Name", value=r[2], key=f"e_dr_{r[0]}")
            new_cap = st.number_input("Capacity (Tons)", min_value=1.0,
                                      value=float(r[3]), key=f"e_cap_{r[0]}")
            if st.button("Update Truck"):
                if new_no and new_driver:
                    update_truck(r[0], new_no, new_driver, new_cap)
                    st.success(f"Truck {new_no} updated!")
                else:
                    st.error("Truck Number and Driver are required")

    st.subheader("All Trucks")
    rows = get_trucks()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Truck No", "Driver", "Capacity"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        del_id = st.number_input("Delete Truck ID", min_value=1, step=1)
        if st.button("Delete Truck"):
            delete_truck(del_id)
            st.rerun()
    else:
        st.info("No trucks added yet")