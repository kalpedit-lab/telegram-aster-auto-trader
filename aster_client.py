
import aiohttp

BASE_URL = "https://fapi.asterdex.com"


async def get_server_time():
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{BASE_URL}/fapi/v1/time",
            timeout=10
        ) as response:
            response.raise_for_status()
            return await response.json()


async def get_exchange_info():
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{BASE_URL}/fapi/v1/exchangeInfo",
            timeout=10
        ) as response:
            response.raise_for_status()
            return await response.json()


async def get_ticker(symbol):
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{BASE_URL}/fapi/v1/ticker/price",
            params={"symbol": symbol},
            timeout=10
        ) as response:
            response.raise_for_status()
            return await response.json()
