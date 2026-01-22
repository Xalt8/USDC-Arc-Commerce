from dotenv import load_dotenv
from circle.web3 import utils
from circle.web3 import developer_controlled_wallets
from circle.web3.developer_controlled_wallets.models.wallet_set_response import WalletSetResponse
from circle.web3.developer_controlled_wallets.models.wallets import Wallets
from circle.web3.developer_controlled_wallets.models.balances import Balances
from circle.web3.developer_controlled_wallets.models.transaction_response import TransactionResponse
import os
import time
from database.db_funcs import get_database_engine, Session, select, get_all_vendors
from database.db_schema import Invoices

load_dotenv()


TEST_API_KEY = os.getenv("TEST_API_KEY")
if not TEST_API_KEY:
    raise ValueError("No API key")

if not(ENTITY_SECRET_CIPHERTEXT := os.getenv("ENTITY_SECRET_CIPHERTEXT")):
    raise ValueError("No entity secret ciphertext")

if not(WALLET_SET_ID := os.getenv("WALLET_SET_ID")):
    raise ValueError("No entity secret ciphertext")


wallet_1 = {
    "id": "db08b669-b368-575e-afcc-27719b75b403",
    "address": "0x49e88914cb2da6f7b7e0247254554a9b1e1d7997",
}

wallet_2 = {
    "id":'d63e8f39-7667-51ce-af0e-ccf398d448f9', 
    "address":'0x1039921cd62b6b6e1bf599eba817498ff54053b1'
}

wallet_3 = {
    "id": "fb8b35fc-43b8-5c27-bb8a-58ea59fdb1ea",
    "address": "0x19e594bd5dc638425479d21682dd972439a15146"
}


def get_entity_secret() -> None:
    """Prints out the entity secret"""
    print(utils.generate_entity_secret())


def register_entity_secret(
    api_key: str = TEST_API_KEY, entity_secret: str = ENTITY_SECRET_CIPHERTEXT
) -> dict:
    result = utils.register_entity_secret_ciphertext(
        api_key=api_key,
        entity_secret=entity_secret,
        recoveryFileDownloadPath="",
    )
    return result


def get_wallet_set(api_key: str = TEST_API_KEY,
                    entity_secret: str = ENTITY_SECRET_CIPHERTEXT
                    ) -> WalletSetResponse | None:
    # Get the client
    client = utils.init_developer_controlled_wallets_client(
        api_key=api_key, entity_secret=entity_secret
    )

    # create an api instance
    api_instance = developer_controlled_wallets.WalletSetsApi(client)

    try:
        request = developer_controlled_wallets.CreateWalletSetRequest.from_dict(
            {
                "name": "Entity WalletSet A",
            }
        )
        if not request:
            print("Error in request")
            return None
        response = api_instance.create_wallet_set(request)
        return response
    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling WalletSetsApi->create_wallet_set: %s\n" % e)


def get_wallet(
    api_key: str = TEST_API_KEY,
    entity_secret: str = ENTITY_SECRET_CIPHERTEXT,
    wallet_set_id: str = WALLET_SET_ID,
    num_wallets: int = 1,
    blockchains: list[str] = ["ARC-TESTNET"],
    ) -> Wallets | None:
    
    # Get the client
    client = utils.init_developer_controlled_wallets_client(
        api_key=api_key, entity_secret=entity_secret
    )

    # create an api instance
    api_instance = developer_controlled_wallets.WalletsApi(client)

    try:
        request = developer_controlled_wallets.CreateWalletRequest.from_dict(
            {
                "accountType": "SCA",
                "blockchains": blockchains,
                "count": num_wallets,
                "walletSetId": wallet_set_id,
            }
        )
        if not request:
            print("Error in request")
            return None
        response = api_instance.create_wallet(request)

        return response

    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling WalletsApi->create_wallet: %s\n" % e)


def get_all_wallets(api_key: str = TEST_API_KEY, 
                    entity_secret: str = ENTITY_SECRET_CIPHERTEXT
                    ) -> Wallets | None:
    

    client = utils.init_developer_controlled_wallets_client(api_key=api_key, 
                                                            entity_secret=entity_secret)
    # create an api instance
    api_instance = developer_controlled_wallets.WalletsApi(client)

    try:
        wallets = api_instance.get_wallets()
        return wallets
    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling WalletsApi->get_wallets: %s\n" % e)


def get_transactions(wallet_ids:list[str],
                     api_key: str = TEST_API_KEY, 
                     entity_secret: str = ENTITY_SECRET_CIPHERTEXT
                     ):
    client = utils.init_developer_controlled_wallets_client(api_key=api_key,
                                                            entity_secret=entity_secret)

    api_instance = developer_controlled_wallets.TransactionsApi(client)

    # comma separated wallet IDs
    wallet_ids_str = ",".join(wallet_ids)

    try:
        response = api_instance.list_transactions(wallet_ids=wallet_ids_str)
        return response
        
    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling TransactionsApi->list_transactions: %s\n" % e)


def get_wallet_balance(wallet_id:str, 
                       api_key: str = TEST_API_KEY,
                       entity_secret: str = ENTITY_SECRET_CIPHERTEXT) -> Balances | None:
    
    client = utils.init_developer_controlled_wallets_client(api_key=api_key, 
                                                            entity_secret=entity_secret)

    # create an api instance
    api_instance = developer_controlled_wallets.WalletsApi(client)

    try:
        response = api_instance.list_wallet_balance(id=wallet_id)
        return response # type: ignore
    
    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling WalletsApi->list_wallet_ballance: %s\n" % e)


def transfer_tokens(wallet_id:str,
                    token_id:str,
                    destination_address:str,
                    amount:float,
                    api_key: str = TEST_API_KEY,
                    entity_secret: str = ENTITY_SECRET_CIPHERTEXT):

    client = utils.init_developer_controlled_wallets_client(api_key=api_key, 
                                                            entity_secret=entity_secret)
    api_instance = developer_controlled_wallets.TransactionsApi(client)

    try:
        request = developer_controlled_wallets.CreateTransferTransactionForDeveloperRequest.from_dict({
            "walletId": wallet_id,
            "tokenId": token_id,
            "destinationAddress": destination_address,
            "amounts": [str(amount)],
            "feeLevel": 'MEDIUM'
        })
        response = api_instance.create_developer_transaction_transfer(request) # type: ignore
        return response.data.id # type: ignore
    
    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling TransactionsApi->create_developer_transaction_transfer: %s\n" % e)


def get_transfer_state(tx_id:str, 
                       api_key: str = TEST_API_KEY,
                       entity_secret: str = ENTITY_SECRET_CIPHERTEXT
                       ) -> TransactionResponse | None:

    client = utils.init_developer_controlled_wallets_client(api_key=api_key, 
                                                        entity_secret=entity_secret)

    # create an api instance
    api_instance = developer_controlled_wallets.TransactionsApi(client)

    try:
        response = api_instance.get_transaction(id=tx_id) # type: ignore
        return response

    except developer_controlled_wallets.ApiException as e:
        print("Exception when calling TransactionsApi->get_transaction: %s\n" % e)


def wait_for_transfer_confirmation(tx_id: str, timeout=120) -> str:
    start = time.time()

    while time.time() - start < timeout:
        tx = get_transfer_state(tx_id)

        if not tx:
            return "failed"

        state = tx.data.transaction.state.value  # type: ignore # <-- correct path

        if state in ["COMPLETE", "CONFIRMED"]:
            return "confirmed"

        if state in ["FAILED", "REJECTED", "CANCELLED"]:
            return "failed"

        time.sleep(5)

    return "timeout"


def process_invoice_payment(wallet_id: str):
    response = get_wallet_balance(wallet_id=wallet_id)
    balance_obj = response.data.token_balances[0]  # type: ignore
    wallet_balance = float(balance_obj.amount)  # type: ignore
    token_id = balance_obj.token.id  # type: ignore

    engine = get_database_engine()

    with Session(engine) as session:
        statement = (
            select(Invoices)
            .where(Invoices.is_valid.is_(True))) # type: ignore

        invoices = session.exec(statement).all()

        if not invoices:
            return

        for invoice in invoices:
            amount = float(invoice.total_amount) # type: ignore

            # Not enough balance → skip, try later
            if amount > wallet_balance:
                continue
            # Payment limit exceeded
            vendor_df = get_all_vendors()
            vendor_row = vendor_df.loc[vendor_df["vendor_name"] == invoice.vendor_name]
            if not vendor_row.empty:
                payment_limit = vendor_row["payment_limit"].values[0]
                if amount > payment_limit:
                    continue

            tx_id = transfer_tokens(
                wallet_id=wallet_id,
                token_id=token_id,
                destination_address=invoice.USDC_address, # type: ignore
                amount=amount,
            )

            confirmation = wait_for_transfer_confirmation(tx_id=tx_id) # type: ignore

            invoice.tx_id = tx_id

            if confirmation == "confirmed":
                invoice.payment_status = "paid"
                wallet_balance -= amount
            else:
                invoice.payment_status = "failed"

            session.add(invoice)
            session.commit()




def main():
    response = get_wallet()
    print(type(response))
    print(response)



if __name__ == "__main__":
    response = get_transfer_state(tx_id="a0d74ca1-c12d-5701-b839-dbd3b685f10e")
    print(f"{response.data.transaction.tx_hash = }") # type: ignore
