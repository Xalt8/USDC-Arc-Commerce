import streamlit as st
from database.db_funcs import add_vendor, VendorDetails


if "vendor_limit" not in st.session_state:
    st.session_state.vendor_limit = 0.0
if "vendor_name" not in st.session_state:
    st.session_state.vendor_name = ""

st.write("# Add vendor information")

st.text_input(
    "Vendor name",
    key="vendor_name"
)

st.number_input(
    "Vendor payment limit",
    min_value=0.0,
    step=0.01,
    key="vendor_limit"
)


def submit():
    name = st.session_state.vendor_name.lower()
    limit = st.session_state.vendor_limit

    with st.spinner("Adding vendor info to file...", show_time=True):
        
        add_vendor(vendor_details=VendorDetails(vendor_name=name, 
                                                payment_limit=limit)) 
        
        st.success(f"Vendor: {name} with limits ${limit} added")

    st.session_state.vendor_name = ""
    st.session_state.vendor_limit = 0.0
    

st.button("Submit", type="primary", on_click=submit)
