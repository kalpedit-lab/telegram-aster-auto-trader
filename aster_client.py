
import os
import time
from urllib.parse import urlencode

import aiohttp
from eth_account import Account
from eth_account.messages import encode_typed_data


BASE_URL = "https://fapi.asterdex.com"
API_PREFIX = "/fapi/v3"
ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"


class AsterAPIError(Exception):
    pass


class AsterClient:
    """
    Read-only Aster Futures V3 client.

    This client intentionally implements GET requests only.
    It cannot place, modify, or cancel orders.
    """

    def __init__(self):
        self.user_address = os.environ["ASTER_USER_ADDRESS"].strip()
        self.agent_address = os.environ["ASTER_AGENT_ADDRESS"].strip()
        self.private_key = os.environ["ASTER_AGENT_PRIVATE_KEY"].strip()

        if not self.user_address or not self.agent_address:
            raise ValueError("Aster wallet addresses are missing.")

        self.account = Account.from_key(self.private_key)

        if self.account.address.lower() != self.agent_address.lower():
            raise ValueError(
                "The private key does not match ASTER_AGENT_ADDRESS."
            )

        self.last_nonce = 0
        self.timeout = aiohttp.ClientTimeout(total=20)

    def _next_nonce(self):
        current = time.time_ns() // 1000
        self.last_nonce = max(current, self.last_nonce + 1)
        return str(self.last_nonce)

    def _sign_params(self, business_params=None):
        params = {
            str(key): str(value)
            for key, value in (business_params or {}).items()
        }

        params["timestamp"] = str(int(time.time() * 1000))
        params["recvWindow"] = "5000"
        params["nonce"] = self._next_nonce()
        params["user"] = self.user_address
        params["signer"] = self.agent_address

        # Aster V3 signs the exact URL-encoded parameter string.
        unsigned_message = urlencode(sorted(params.items()))

        typed_data = {
            "types": {
                "EIP712Domain": [
                    {"name": "name", "type": "string"},
                    {"name": "version", "type": "string"},
                    {"name": "chainId", "type": "uint256"},
                    {"name": "verifyingContract", "type": "address"},
                ],
                "Message": [
                    {"name": "msg", "type": "string"},
                ],
            },
            "primaryType": "Message",
            "domain": {
                "name": "AsterSignTransaction",
                "version": "1",
                "chainId": 1666,
                "verifyingContract": ZERO_ADDRESS,
            },
            "message": {
                "msg": unsigned_message,
            },
        }

        signable_message = encode_typed_data(full_message=typed_data)
        signed = Account.sign_message(
            signable_message,
            private_key=self.private_key,
        )

        params["signature"] = signed.signature.hex()
        return params

    async def _get(self, endpoint, params=None, signed=False):
        url = f"{BASE_URL}{API_PREFIX}/{endpoint.lstrip('/')}"

        request_params = (
            self._sign_params(params)
            if signed
            else (params or {})
        )

        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            async with session.get(url, params=request_params) as response:
                body = await response.text()

                if response.status >= 400:
                    raise AsterAPIError(
                        f"Aster HTTP {response.status}: {body[:500]}"
                    )

                try:
                    data = await response.json()
                except Exception as exc:
                    raise AsterAPIError(
                        f"Aster returned invalid JSON: {body[:300]}"
                    ) from exc

                if isinstance(data, dict) and data.get("code", 0) not in (0, None):
                    raise AsterAPIError(
                        f"Aster API error: {data}"
                    )

                return data

    async def ping(self):
        return await self._get("ping")

    async def get_server_time(self):
        return await self._get("time")

    async def get_exchange_info(self):
        return await self._get("exchangeInfo")

    async def get_balance(self):
        return await self._get("balance", signed=True)

    async def get_account(self):
        return await self._get("account", signed=True)

    async def get_positions(self):
        return await self._get("positionRisk", signed=True)

    async def get_position_mode(self):
        return await self._get("positionSide/dual", signed=True)

    async def get_btcusdt_contract(self):
        info = await self.get_exchange_info()

        for symbol in info.get("symbols", []):
            if symbol.get("symbol") == "BTCUSDT":
                return symbol

        raise AsterAPIError("BTCUSDT was not found in exchangeInfo.")

    async def verify_read_access(self):
        """
        Read-only verification. No order endpoint is called.
        """
        results = {}

        results["ping"] = await self.ping()
        results["server_time"] = await self.get_server_time()
        results["balance"] = await self.get_balance()
        results["account"] = await self.get_account()
        results["positions"] = await self.get_positions()
        results["position_mode"] = await self.get_position_mode()
        results["btcusdt_contract"] = await self.get_btcusdt_contract()

        return results
