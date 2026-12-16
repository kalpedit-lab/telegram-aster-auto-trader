
import asyncio
from aster_client import AsterClient


async def main():
    print("ASTER FUTURES V3 — READ-ONLY ACCOUNT CHECK")
    print("Order placement is not implemented.")

    client = AsterClient()

    print("Agent wallet address:", client.signer[:6] + "***")
    print("Main wallet address:", client.user[:6] + "***")

    try:
        result = await client.verify_read_access()

        print("\nREAD-ONLY ACCOUNT VERIFICATION: PASSED")
        print("Server time:", result["server_time"])
        print("Balance records:", len(result["balance"]))
        print("Position records:", len(result["positions"]))
        print("Position mode:", result["position_mode"])

    except Exception as error:
        print("\nREAD-ONLY ACCOUNT VERIFICATION: FAILED")
        print("Reason:", type(error).__name__, str(error))
        raise


if __name__ == "__main__":
    asyncio.run(main())
