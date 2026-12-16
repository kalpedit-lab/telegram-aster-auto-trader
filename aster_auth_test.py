
from eth_account import Account
from eth_account.messages import encode_typed_data
from aster_client import AsterClient, CHAIN_ID, ZERO_ADDRESS


def test_signature_recovery():
    wallet = Account.create()
    client = AsterClient.__new__(AsterClient)
    client.private_key = wallet.key.hex()

    message = "user=0x123&signer=0x456&nonce=123456789"

    signature = client.sign_message(message)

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
        "message": {"msg": message},
    }

    signable = encode_typed_data(full_message=typed_data)
    recovered = Account.recover_message(
        signable,
        signature=signature
    )

    assert recovered.lower() == wallet.address.lower()
    print("Signature recovery: PASS")


def test_query_order():
    client = AsterClient.__new__(AsterClient)
    client.private_key = Account.create().key.hex()

    params = [
        ("user", "0x111"),
        ("signer", "0x222"),
        ("nonce", "123"),
    ]

    result = client.build_signed_params(params)

    assert result.startswith(
        "user=0x111&signer=0x222&nonce=123&signature="
    )

    print("Query parameter order: PASS")


if __name__ == "__main__":
    test_signature_recovery()
    test_query_order()
    print("ALL AUTHENTICATION TESTS PASSED")
