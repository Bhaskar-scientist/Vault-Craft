import uuid
import pytest


@pytest.mark.asyncio
async def test_wallet_creation_limit(client):
    """A user can create at most 3 wallets; the 4th should fail."""
    # Signup and get token
    signup_data = {
        "email": f"wallet_limit_{uuid.uuid4().hex[:8]}@example.com",
        "password": "strongpassword123",
        "organization_name": f"WalletLimit Org {uuid.uuid4().hex[:8]}",
    }

    signup_resp = await client.post("/api/auth/signup", json=signup_data)
    assert signup_resp.status_code == 201
    token = signup_resp.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    # Create 3 wallets successfully
    for i in range(1, 4):
        wallet_payload = {
            "name": f"Test Wallet {i}",
            "type": "BONUS",  # not PRIMARY to avoid primary-specific constraint
            "currency": "INR",
        }
        resp = await client.post("/api/wallets/", json=wallet_payload, headers=headers)
        assert resp.status_code == 201, resp.text

    # Attempt 4th wallet -> should fail with 400
    wallet_payload = {
        "name": "Test Wallet 4",
        "type": "BONUS",
        "currency": "INR",
    }
    resp = await client.post("/api/wallets/", json=wallet_payload, headers=headers)
    assert resp.status_code == 400
    assert "three" in resp.json()["detail"].lower()