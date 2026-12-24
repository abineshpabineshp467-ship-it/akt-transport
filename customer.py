import streamlit as st
import pandas as pd
from database import (init_customers, add_customer, get_customers,
                      delete_customer, update_customer)

def customer_page():
    init_customers()
    st.header("Customer Management")

    tab_add, tab_edit = st.tabs(["➕ Add Customer", "✏️ Edit Customer"])

    with tab_add:
        name = st.text_input("Customer Name")
        phone = st.text_input("Phone Number")
        address = st.text_area("Address")
        if st.button("Add Customer"):
            if name and phone:
                add_customer(name, phone, address)
                st.success(f"Customer {name} saved!")
                st.rerun()
            else:
                st.error("Name and Phone are required")

    with tab_edit:
        rows = get_customers()
        if not rows:
            st.info("Edit panna customer illa")
        else:
            options = {f"#{r[0]} | {r[1]} | {r[2]}": r for r in rows}
            label = st.selectbox("Select Customer", list(options.keys()))
            r = options[label]
            new_name = st.text_input("Customer Name", value=r[1], key=f"c_nm_{r[0]}")
            new_phone = st.text_input("Phone Number", value=r[2], key=f"c_ph_{r[0]}")
            new_addr = st.text_area("Address", value=r[3] or "", key=f"c_ad_{r[0]}")
            if st.button("Update Customer"):
                if new_name and new_phone:
                    update_customer(r[0], new_name, new_phone, new_addr)
                    st.success(f"Customer {new_name} updated!")
                else:
                    st.error("Name and Phone are required")

    st.subheader("All Customers")
    rows = get_customers()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Name", "Phone", "Address"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        del_id = st.number_input("Delete Customer ID", min_value=1, step=1)
        if st.button("Delete Customer"):
            delete_customer(del_id)
            st.rerun()
    else:
        st.info("No customers added yet")