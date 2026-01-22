from usdc_utils import process_invoice_payment, wallet_1
import time


def main() -> None:
    print("starting payment process...")
    
    POLL_INTERVAL = 60  # seconds
    
    if not (wallet_id := wallet_1.get("id")):
        print("Wallet id not found")
        return    

    while True:
        try:
            process_invoice_payment(wallet_id=wallet_id)
            print("Payment worker cycle complete.")    
        except Exception as e:
            print("Payment worker error:", e)

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()


   