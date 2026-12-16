
import os
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

from eth_account import Account
from eth_account.messages import encode_typed_data

from aster_client import AsterClient, ZERO_ADDRESS


class AsterAuthenticationTests(unittest.TestCase):

    def setUp(self):
        temporary_wallet = Account.create()

        self.private_key = temporary_wallet.key.hex()
        self.address = temporary_wallet.address

        self.env = patch.dict(os.environ, {
            "ASTER_USER_ADDRESS": Account.create().address,
            "ASTER_AGENT_ADDRESS": self.address,
            "ASTER_AGENT_PRIVATE_KEY": self.private_key,
        })

        self.env.start()
        self.addCleanup(self.env.stop)

        self.client = AsterClient()

    def test_agent_address_matches_private_key(self):
        self.assertEqual(
            self.client.account.address.lower(),
            self.address.lower(),
        )

    def test_signed_parameters_contain_required_fields(self):
        params = self.client._sign_params({"symbol": "BTCUSDT"})

        self.assertIn("signature", params)
        self.assertIn("nonce", params)
        self.assertIn("user", params)
        self.assertIn("signer", params)
        self.assertEqual(params["symbol"], "BTCUSDT")

    def test_signature_recovers_agent_wallet(self):
        params = self.client._sign_params({"symbol": "BTCUSDT"})

        signature = params.pop("signature")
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
            "message": {"msg": unsigned_message},
        }

        message = encode_typed_data(full_message=typed_data)
        recovered = Account.recover_message(
            message,
            signature=signature,
        )

        self.assertEqual(recovered.lower(), self.address.lower())

    def test_nonce_increases(self):
        first = int(self.client._next_nonce())
        second = int(self.client._next_nonce())

        self.assertGreater(second, first)


if __name__ == "__main__":
    unittest.main(verbosity=2)
