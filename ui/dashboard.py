import streamlit as st
from usdc_utils import get_wallet_balance, wallet_1
from database.db_funcs import get_all_invoices


df = get_all_invoices()


st.title("AutoTreasury App")
st.markdown("2-step process to pay invoices:")
st.markdown(":one: Add vendor and payment limits")
st.markdown(":two: Upload invoices")
st.markdown("""**That's it!**
The system will read the invoices and check them for errors and then pay them.""")
st.markdown(":warning: Make sure you have enough USD in the wallet to pay the invoices!")

# -----------------------------
# Wallet balance and address
# -----------------------------
response = get_wallet_balance(wallet_id=wallet_1.get("id")) # type: ignore
balance_obj = response.data.token_balances[0] # type: ignore
wallet_balance = float(balance_obj.amount)  # type: ignore
st.metric(label="Wallet balance", value=f"${wallet_balance}", border = True)
st.badge(f"Wallet addres:  {wallet_1.get("address", "")}", color="green")
# -----------------------------
# KPIs
# -----------------------------
st.subheader("Dashboard Summary")

total_invoices = len(df)
pending = (df["payment_status"] == "pending").sum()
paid = (df["payment_status"] == "paid").sum()
invalid = (df["payment_status"] == "invalid").sum()
overdue = (df["payment_status"] == "overdue").sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Invoices", total_invoices, border=True)
col2.metric("Pending Payment", pending, border=True)
col3.metric("Paid", paid, border=True)
col4.metric("Invalid Invoices", invalid, border=True)
# -----------------------------
# Summary
# -----------------------------
cond = (df["is_valid"]) & (df["payment_status"] == "pending")
valid_df = df.loc[cond, ["vendor_name", "invoice_number", "invoice_date"]]
valid_df["vendor_name"] = valid_df["vendor_name"].str.title()
if len(valid_df) > 0:
    st.write("### :yellow[Valid invoices -> pending payment]")
    st.table(valid_df)

cond2 = (df["is_valid"]) & (df["payment_status"] == "paid")
paid_df = df.loc[cond2, ["vendor_name", "invoice_number", "invoice_date"]]
paid_df["vendor_name"] = paid_df["vendor_name"].str.title()
if len(paid_df) > 0:
    st.write("### :green[Paid invoices]")
    st.table(paid_df)

cond3 = df["is_valid"] == False  # noqa: E712
invalid_df = df.loc[cond3, ["vendor_name", "invoice_number", "invoice_date", "error_reason"]]
invalid_df["vendor_name"] = invalid_df["vendor_name"].str.title()
if len(invalid_df) > 0:
    st.write("### :red[Invalid invoices]")
    st.table(invalid_df)