#!/usr/bin/env python3
"""
VaultCraft API Client Demo

This script demonstrates the correct way to interact with the VaultCraft API
to perform common operations like user registration and wallet creation.

It acts as a true client, making HTTP requests to the running application.
"""

import asyncio
import random
import string

import httpx

BASE_URL = "http://localhost:8000"


def generate_random_string(length=8):
    """Generate a random string for unique email addresses."""
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=length))


async def main():
    """Runs the API demo to create a user and a wallet."""
    print("🚀 Starting VaultCraft API Client Demo...")
    print("-" * 40)

    # Use a unique email for each run to ensure signup is always successful
    unique_id = generate_random_string()
    user_email = f"testuser_{unique_id}@example.com"
    org_name = f"TestCorp {unique_id}"

    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        access_token = None
        try:
            # --- Step 1: Register a new user ---
            print(f"STEP 1: Registering new user '{user_email}' in organization '{org_name}'...")

            signup_payload = {
                "email": user_email,
                "password": "aSecurePassword123!",
                "organization_name": org_name,
            }
            response = await client.post("/api/auth/signup", json=signup_payload)

            # Raise an exception for 4xx/5xx responses
            response.raise_for_status()

            signup_data = response.json()
            access_token = signup_data["access_token"]
            user_id = signup_data["user"]["id"]

            print(f"✅ User registered successfully! User ID: {user_id}")
            print(f"🔑 Access Token received.")
            print("-" * 40)

            # --- Step 2: Create a wallet for the new user ---
            print("STEP 2: Creating a 'BONUS' wallet for the new user...")

            headers = {"Authorization": f"Bearer {access_token}"}
            wallet_payload = {
                "name": "My Bonus Wallet",
                "type": "BONUS",
                "currency": "INR",
            }
            response = await client.post("/api/wallets/", json=wallet_payload, headers=headers)
            response.raise_for_status()

            wallet_data = response.json()
            wallet_id = wallet_data["id"]

            print(f"✅ Wallet created successfully! Wallet ID: {wallet_id}")
            print(f"   Initial Balance: {wallet_data['balance']} {wallet_data['currency']}")
            print("-" * 40)

        except httpx.HTTPStatusError as e:
            print(f"❌ An API error occurred: {e.response.status_code} - {e.response.text}")
        except httpx.RequestError as e:
            print(f"❌ A network error occurred: {e.request.url} - {e}")

    print("🎉 Demo finished.")

if __name__ == "__main__":
    # Ensure the VaultCraft application is running via docker-compose before executing this script.
    asyncio.run(main())