
import os
import time
from urllib.parse import urlencode

import aiohttp
from eth_account import Account
from eth_account.messages import encode_typed_data


BASE_URL = "https://fapi.asterdex.com"
CHAIN_ID = 1666
ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"


class AsterAPIError(Exception):
    pass


class AsterClient:

    def __init__(self):
        self.user = os.environ.get("ASTER_USER_ADDRESS", "").strip()
        self.signer = os.environ.get("ASTER_AGENT_ADDRESS", "").strip()
        self.private_key = os.environ.get(
            "ASTER_AGENT_PRIVATE_KEY", ""
        ).strip()

        if not self.user or not self.signer or not self.private_key:
            raise ValueError("Missing Aster wallet credentials.")

        self.account = Account.from_key(self.private_key)

        if self.account.address.lower() != self.signer.lower():
            raise ValueError(
                "Agent private key does not match ASTER_AGENT_ADDRESS."
            )

        if not Account.is_address(self.user):
            raise ValueError("Invalid main wallet address.")

        if not Account.is_address(self.signer):
            raise ValueError("Invalid Agent Wallet address.")

        self.last_nonce = 0

    def next_nonce(self):
        nonce = time.time_ns() // 1000
        self.last_nonce = max(nonce, self.last_nonce + 1)
        return str(self.last_nonce)

    def sign_message(self, message):
        typed_data = {
            "types": {
                "EIP712Domain": [
                    {"name": "name", "type": "string"},
                    {"name": "version", "type": "string"},
                    {"name": "chainId", "type": "uint256"},
                    {"name": "verifyingContract", "type": "address"},
                ],
                "Message": [
                    {"name": "msg", "type": "string"}
                ],
            },
            "primaryType": "Message",
            "domain": {
                "name": "AsterSignTransaction",
                "version": "1",
                "chainId": CHAIN_ID,
                "verifyingContract": ZERO_ADDRESS,
            },
            "message": {
                "msg": message
            },
        }

        signable = encode_typed_data(full_message=typed_data)
        signed = Account.sign_message(
            signable,
            private_key=self.private_key
        )

        return signed.signature.hex()

    def build_signed_params(self, params):
        # Preserve insertion order. Never sort these parameters.
        query_string = urlencode(params)
        signature = self.sign_message(query_string)

        return query_string + "&signature=" + signature

    async def get(self, path, params=None):
        params = dict(params or {})

        # Parameter order is deliberately explicit.
        ordered = [
            ("user", self.user),
            ("signer", self.signer),
            ("nonce", self.next_nonce()),
        ]

        for key, value in params.items():
            if key in ("user", "signer", "nonce", "signature"):
                raise ValueError("Reserved authentication parameter.")
            ordered.append((key, value))

        query_string = self.build_signed_params(ordered)
        url = f"{BASE_URL}{path}?{query_string}"

        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                body = await response.text()

                if response.status != 200:
                    raise AsterAPIError(
                        f"Aster HTTP {response.status}: {body}"
                    )

                try:
                    return await response.json()
                except Exception:
                    raise AsterAPIError(
                        "Aster returned an invalid JSON response."
                    )

    async def ping(self):
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BASE_URL}/fapi/v3/ping") as response:
                return response.status == 200

    async def server_time(self):
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{BASE_URL}/fapi/v3/time"
            ) as response:
                return await response.json()

    async def exchange_info(self):
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{BASE_URL}/fapi/v3/exchangeInfo"
            ) as response:
                return await response.json()

    async def balance(self):
        return await self.get("/fapi/v3/balance")

    async def account(self):
        return await self.get("/fapi/v3/account")

    async def positions(self):
        return await self.get("/fapi/v3/positionRisk")

    async def position_mode(self):
        return await self.get("/fapi/v3/positionSide/dual")

    async def verify_read_access(self):
        return {
            "server_time": await self.server_time(),
            "balance": await self.balance(),
            "account": await self.account(),
            "positions": await self.positions(),
            "position_mode": await self.position_mode(),
        }
