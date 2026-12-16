
import aiohttp

BASE_URL = "https://fapi.asterdex.com/fapi/v3"


async def api_get(endpoint, params=None):
    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(
            f"{BASE_URL}/{endpoint}",
            params=params
        ) as response:
            response.raise_for_status()
            return await response.json()


async def get_server_time():
    return await api_get("time")


async def get_exchange_info():
    return await api_get("exchangeInfo")


async def get_ticker(symbol):
    return await api_get("ticker/price", {"symbol": symbol})


async def test_connection():
    return await api_get("ping")
