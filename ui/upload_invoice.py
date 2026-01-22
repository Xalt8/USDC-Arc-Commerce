import streamlit as st
import io
from PIL import Image
from process_invoices import (load_invoice_images, 
                              normalize_invoice_image)
from database.db_funcs import (Invoice, 
                               add_invoice_data, 
                               validate_invoice)
from llm import (LLM, 
                 sys_prompt_invoice, 
                 user_prompt_invoice)


def image_to_bytes(img: Image.Image, format="PNG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=format)
    return buf.getvalue()


st.write("# Upload invoice")

uploaded_file = st.file_uploader(
    label="Choose a file",
    type=["jpg", "jpeg", "png", "pdf"],
    key="invoice_uploader"
)

def submit_invoice():
    uploaded_file = st.session_state.get("invoice_uploader")

    if uploaded_file is None:
        return

    uploaded_file.seek(0)

    with st.spinner("Reading invoice..."):
        invoice_pages = load_invoice_images(
            file=uploaded_file,
            filename=uploaded_file.name
        )

    for page in invoice_pages:
        img = normalize_invoice_image(img=page)

        response = LLM(
            sys_prompt=sys_prompt_invoice,
            user_prompt=user_prompt_invoice,
            image=img,
            output_model=Invoice
        ).invoke()

        if not isinstance(response, Invoice):
            st.error("Invoice extraction failed")
            return

        if not (invoice_id := add_invoice_data(data=response)):
            st.error(f"Couldn't add invoice with id:{invoice_id}")
            return
        validate_invoice(invoice_id=invoice_id)

    st.success(f"{uploaded_file.name} submitted successfully")
    st.session_state.pop("invoice_uploader", None)
            

st.button("Submit", type="primary", on_click=submit_invoice)
