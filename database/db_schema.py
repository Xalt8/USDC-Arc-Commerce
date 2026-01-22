from sqlmodel import SQLModel, create_engine, Field
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

if not (DATABASE_URL := os.getenv("DATABASE_URL")):
    raise ValueError("Database URL not found") 


class Invoices(SQLModel, table=True):

    id: int|None = Field(default=None, primary_key=True, unique=True)
    vendor_name: str| None = Field(default=None)
    invoice_number: str| None = Field(default=None)
    invoice_date: datetime | None = Field(default=None)
    due_date: datetime | None = Field(default=None)
    USDC_address: str| None = Field(default=None)
    total_amount: float| None = Field(default=None)
    payment_status:str | None = Field(default=None) 
    is_valid:bool | None = Field(default=None)
    error_reason: str | None = Field(default=None)
    tx_id: str | None = Field(default=None)
    items: str | None = Field(default=None)


class Vendors(SQLModel, table=True):
    id: int|None = Field(default=None, primary_key=True, unique=True)
    vendor_name: str = Field(unique=True)
    payment_limit: float


def create_db_and_tables_neon(database_url:str = DATABASE_URL):
    """ Creates a database and tables """
    engine = create_engine(url=database_url, echo=False)
    SQLModel.metadata.create_all(engine)

if __name__ == "__main__":
    create_db_and_tables_neon()
    print("done")