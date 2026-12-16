
import os
import re
import time
import json
from urllib.parse import urlencode

import aiohttp
from yarl import URL
from eth_account import Account
from eth_account.messages import encode_typed_data


BASE_URL = "https://fapi.asterdex.com"

CHAIN_ID = 1666

ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"

ADDRESS_PATTERN = re.compile(r"^0x[a-fA-F0-9]{40}$")


class AsterAPIError(Exception):
    pass


class AsterClient:

    def __init__(self):

        self.user = os.environ.get(
            "ASTER_USER_ADDRESS", ""
        ).strip()

        self.signer = os.environ.get(
            "ASTER_AGENT_ADDRESS", ""
        ).strip()

        self.private_key = os.environ.get(
            "ASTER_AGENT_PRIVATE_KEY", ""
        ).strip()

        if not self.user or not self.signer or not self.private_key:
            raise ValueError("Missing Aster wallet credentials.")

        if not ADDRESS_PATTERN.fullmatch(self.user):
            raise ValueError("Invalid main wallet address.")

        if not ADDRESS_PATTERN.fullmatch(self.signer):
            raise ValueError("Invalid Agent Wallet address.")

        try:
            self.agent_wallet = Account.from_key(self.private_key)
        except Exception:
            raise ValueError("Invalid Agent Wallet private key.")

        if self.agent_wallet.address.lower() != self.signer.lower():
            raise ValueError(
                "Agent private key does not match ASTER_AGENT_ADDRESS."
            )

        self.last_nonce = 0

    def next_nonce(self):

        nonce = time.time_ns() // 1000

        self.last_nonce = max(
            nonce,
            self.last_nonce + 1
        )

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

        signable = encode_typed_data(
            full_message=typed_data
        )

        signed = Account.sign_message(
            signable,
            private_key=self.private_key
        )

        return signed.signature.hex()

    def build_signed_params(self, params):

        # Preserve parameter order.
        # This exact string is used for signing and transmission.

        query_string = urlencode(params)

        signature = self.sign_message(query_string)

        return query_string + "&signature=" + signature

    async def get(self, path, params=None):

        extra_params = dict(params or {})

        reserved = {
            "user",
            "signer",
            "nonce",
            "signature"
        }

        if any(key in reserved for key in extra_params):
            raise ValueError(
                "Reserved authentication parameter."
            )

        ordered_params = [
            ("user", self.user),
            ("signer", self.signer),
            ("nonce", self.next_nonce()),
        ]

        ordered_params.extend(
            (key, str(value))
            for key, value in extra_params.items()
        )

        signed_query = self.build_signed_params(
            ordered_params
        )

        # Prevent URL re-encoding after signing.
        url = URL(
            f"{BASE_URL}{path}?{signed_query}",
            encoded=True
        )

        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(url) as response:

                body = await response.text()

                if response.status != 200:
                    raise AsterAPIError(
                        f"Aster HTTP {response.status}: {body}"
                    )

                try:
                    return json.loads(body)

                except json.JSONDecodeError:
                    raise AsterAPIError(
                        "Aster returned invalid JSON."
                    )

    async def ping(self):

        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(
                f"{BASE_URL}/fapi/v3/ping"
            ) as response:

                return response.status == 200

    async def server_time(self):

        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(
                f"{BASE_URL}/fapi/v3/time"
            ) as response:

                body = await response.text()

                if response.status != 200:
                    raise AsterAPIError(
                        f"Server time error: {body}"
                    )

                return json.loads(body)

    async def exchange_info(self):

        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(
                f"{BASE_URL}/fapi/v3/exchangeInfo"
            ) as response:

                body = await response.text()

                if response.status != 200:
                    raise AsterAPIError(
                        f"Exchange info error: {body}"
                    )

                return json.loads(body)

    async def balance(self):

        return await self.get(
            "/fapi/v3/balance"
        )

    async def get_account(self):

        return await self.get(
            "/fapi/v3/account"
        )

    async def positions(self):

        return await self.get(
            "/fapi/v3/positionRisk"
        )

    async def position_mode(self):

        return await self.get(
            "/fapi/v3/positionSide/dual"
        )

    async def verify_read_access(self):

        result = {}

        result["server_time"] = await self.server_time()

        result["balance"] = await self.balance()

        result["account"] = await self.get_account()

        result["positions"] = await self.positions()

        result["position_mode"] = await self.position_mode()

        return result
