from sqlalchemy.engine import Engine
from sqlmodel import create_engine, Session, select
import os
from typing import TypedDict
from .db_schema import Vendors, Invoices
from pydantic import BaseModel
from datetime import datetime
import pandas as pd
import re


if not (DATABASE_URL := os.getenv("DATABASE_URL")):
    raise ValueError("Database URL not found") 


_engine: Engine | None = None

def get_database_engine(database_url:str = DATABASE_URL) -> Engine:
    """Creates a database engine object with connection pooling."""
    global _engine
    if _engine is None:
        _engine = create_engine(
            url=database_url,
            echo=False,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True
        )
    return _engine


class VendorDetails(TypedDict):
    vendor_name: str
    payment_limit: float


def add_vendor(vendor_details:VendorDetails) -> str:
    """ Adds vendors and payment limits to system """
    
    engine = get_database_engine()
    with Session(engine) as session:
        statement = select(Vendors).where(Vendors.vendor_name == vendor_details["vendor_name"])
        vendor = session.exec(statement).first()
        if vendor:
            vendor.vendor_name = vendor_details["vendor_name"].lower()
            vendor.payment_limit = vendor_details["payment_limit"]
            session.add(vendor)
            action = "updated"
        else:
            vendor = Vendors(vendor_name = vendor_details["vendor_name"].lower(),
                             payment_limit = vendor_details["payment_limit"])
            session.add(vendor)
            action = "created"
        session.commit()
        session.refresh(vendor)
        return action


def get_all_vendors() -> pd.DataFrame:
    """ Gets a df of all vendors"""
    engine = get_database_engine()
    with Session(engine) as session:
        vendors = session.exec(select(Vendors)).all()

    df = pd.DataFrame(
        [(v.id, v.vendor_name, v.payment_limit) for v in vendors],
        columns=["id", "vendor_name", "payment_limit"]).set_index("id")
    return df



class Invoice(BaseModel):
    vendor: str | None = None
    invoice_number: str | None = None
    date: datetime | None = None
    due_date: datetime | None = None
    total: float | None = None
    USDC_address: str | None = None
    items: str | None = None


def add_invoice_data(data: Invoice) -> int | None:
    engine = get_database_engine()
    with Session(engine) as session:
        invoice = Invoices(vendor_name = (data.vendor or None),
                           invoice_number = data.invoice_number,
                           invoice_date = data.date,
                           due_date = data.due_date,
                           USDC_address = data.USDC_address,
                           total_amount = data.total,
                           items = data.items)

        session.add(invoice)
        session.commit()
        return invoice.id


def get_all_invoices() -> pd.DataFrame:
    """ Gets a list of all invoices"""
    engine = get_database_engine()
    with Session(engine) as session:
        statement = select(Invoices)
        invoices = list(session.exec(statement).all())
        df = pd.DataFrame(
            [(i.id,
              i.vendor_name, 
              i.invoice_number,
              i.invoice_date,
              i.due_date,
              i.USDC_address,
              i.total_amount,
              i.items,
              i.payment_status,
              i.is_valid,
              i.error_reason,
              i.tx_id) for i in invoices],
            columns=["id",
                     "vendor_name",
                     "invoice_number",
                     "invoice_date",
                     "due_date",
                     "USDC_address",
                     "total_amount",
                     "items",
                     "payment_status",
                     "is_valid",
                     "error_reason",
                     "tx_id"]).set_index("id")
        return df


def validate_invoice(invoice_id: int) -> None:
    engine = get_database_engine()

    with Session(engine) as session:
        invoice = session.get(Invoices, invoice_id)
        if not invoice:
            print(f"Cannot find invoice with id:{invoice_id}")
            return

        vendors_df = get_all_vendors()
        whitelist = set(vendors_df["vendor_name"].str.lower())

        errors = []

        if not invoice.vendor_name or invoice.vendor_name.lower() not in whitelist:
            errors.append("Vendor not approved")

        if not invoice.invoice_number:
            errors.append("No invoice number")

        if invoice.total_amount is None or invoice.total_amount < 0:
            errors.append("Invalid invoice amount")

        if (
            invoice.USDC_address is None
            or not re.fullmatch(r"0x[a-fA-F0-9]{40}", invoice.USDC_address.strip())
        ):
            errors.append("Invalid USDC address")

        if invoice.invoice_date is None:
            errors.append("Missing invoice date")

        # -----------------
        # Validation result
        # -----------------
        invoice.is_valid = len(errors) == 0
        invoice.error_reason = ", ".join(errors) if errors else None

        # -----------------
        # Payment status
        # -----------------
        today = pd.Timestamp.now().normalize()
        check_date = invoice.due_date or invoice.invoice_date

        if not invoice.is_valid:
            invoice.payment_status = "invalid"

        elif invoice.payment_status == "paid":
            pass  # never downgrade a paid invoice

        elif check_date is not None and check_date < today:
            invoice.payment_status = "overdue"

        else:
            invoice.payment_status = "pending"

        session.commit()


if __name__ == "__main__":    
    
    validate_invoice(invoice_id=1)
    print("done")