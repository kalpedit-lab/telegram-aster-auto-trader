
import asyncio
import json
import sys

from aster_client import AsterClient


def print_section(title, data):
    print(f"\n========== {title} ==========")
    print(json.dumps(data, indent=2, default=str))


def get_usdt_balance(balance_data):
    rows = balance_data if isinstance(balance_data, list) else []

    for row in rows:
        if row.get("asset") == "USDT":
            return {
                key: row.get(key)
                for key in (
                    "asset",
                    "balance",
                    "availableBalance",
                    "crossWalletBalance",
                    "withdrawAvailable",
                )
                if key in row
            }

    return {"asset": "USDT", "message": "No USDT row returned"}


def get_open_positions(position_data):
    if not isinstance(position_data, list):
        return position_data

    active = []

    for position in position_data:
        try:
            amount = float(position.get("positionAmt", 0))
        except (TypeError, ValueError):
            amount = 0

        if amount != 0:
            active.append(position)

    return active


async def main():
    print("ASTER FUTURES V3 — READ-ONLY ACCOUNT CHECK")
    print("Order placement is not implemented in this check.")

    client = AsterClient()

    print("\nAgent wallet address:", client.agent_address)
    print("Main wallet address:", client.user_address)

    results = await client.verify_read_access()

    print_section("SERVER TIME", results["server_time"])
    print_section("USDT BALANCE", get_usdt_balance(results["balance"]))
    print_section("ACCOUNT INFORMATION", results["account"])
    print_section(
        "OPEN POSITIONS",
        get_open_positions(results["positions"]),
    )
    print_section("POSITION MODE", results["position_mode"])

    contract = results["btcusdt_contract"]

    filters = contract.get("filters", [])
    selected_filters = [
        item for item in filters
        if item.get("filterType") in (
            "PRICE_FILTER",
            "LOT_SIZE",
            "MARKET_LOT_SIZE",
            "MIN_NOTIONAL",
        )
    ]

    print_section(
        "BTCUSDT CONTRACT",
        {
            "symbol": contract.get("symbol"),
            "status": contract.get("status"),
            "contractType": contract.get("contractType"),
            "baseAsset": contract.get("baseAsset"),
            "quoteAsset": contract.get("quoteAsset"),
            "marginAsset": contract.get("marginAsset"),
            "filters": selected_filters,
        },
    )

    print("\nREAD-ONLY ACCOUNT VERIFICATION: PASSED")
    print("No orders were submitted.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print("\nREAD-ONLY ACCOUNT VERIFICATION: FAILED")
        print(f"Reason: {type(exc).__name__}: {exc}")
        sys.exit(1)
