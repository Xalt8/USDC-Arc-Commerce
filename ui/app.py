import streamlit as st

add_vendor_page = st.Page("add_vendor.py", title="Add vendor", icon=":material/add_circle:")
upload_invoice = st.Page("upload_invoice.py", title="Upload invoice", icon=":material/upload:")
dashboard = st.Page("dashboard.py", title="Dashboard", icon=":material/dashboard:")

pg = st.navigation([dashboard, add_vendor_page, upload_invoice])
st.set_page_config(page_title="AutoTreasury App", page_icon=":material/smart_toy:")
pg.run()