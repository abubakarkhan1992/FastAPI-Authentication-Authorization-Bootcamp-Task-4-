#!/usr/bin/env python3
"""
Test script for JWT-authenticated FastAPI application.

Usage:
    python test_auth.py
"""

import requests
import json
from typing import Optional

BASE_URL = "http://localhost:8000"


class APIClient:
    """Simple API client for testing authenticated endpoints."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.user_id: Optional[str] = None
    
    def _headers(self, include_auth: bool = False) -> dict:
        """Build request headers."""
        headers = {"Content-Type": "application/json"}
        if include_auth and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def register(self, name: str, email: str, password: str) -> dict:
        """Register a new user."""
        print(f"\n📝 Registering user: {email}")
        response = requests.post(
            f"{self.base_url}/users",
            json={"name": name, "email": email, "password": password},
            headers=self._headers()
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 201:
            self.user_id = result["user"]["id"]
            print(f"   ✅ User created: {self.user_id}")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def login(self, email: str, password: str) -> dict:
        """Login and get access token."""
        print(f"\n🔐 Logging in: {email}")
        response = requests.post(
            f"{self.base_url}/login",
            json={"email": email, "password": password},
            headers=self._headers()
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            self.token = result["access_token"]
            expires_in = result["expires_in"]
            print(f"   ✅ Logged in successfully")
            print(f"   Token expires in: {expires_in} seconds ({expires_in // 60} minutes)")
            print(f"   Token preview: {self.token[:20]}...")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def get_all_users(self) -> dict:
        """Get all users (requires authentication)."""
        print(f"\n👥 Fetching all users")
        response = requests.get(
            f"{self.base_url}/users",
            headers=self._headers(include_auth=True)
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Found {result['total']} users")
            for user in result["users"]:
                print(f"      - {user['id']}: {user['name']} ({user['email']})")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def get_user(self, user_id: str) -> dict:
        """Get a specific user (requires authentication)."""
        print(f"\n👤 Fetching user: {user_id}")
        response = requests.get(
            f"{self.base_url}/users/{user_id}",
            headers=self._headers(include_auth=True)
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ {result['name']} ({result['email']})")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def analyze_text(self, user_id: str, text: str) -> dict:
        """Analyze text for a user (requires authentication)."""
        print(f"\n📊 Analyzing text: '{text[:30]}...'")
        response = requests.post(
            f"{self.base_url}/users/{user_id}/analyse",
            json={"text": text},
            headers=self._headers(include_auth=True)
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 201:
            analysis = result["analysis"]
            print(f"   ✅ Analysis created: {analysis['analysis_id']}")
            print(f"      - Word count: {analysis['word_count']}")
            print(f"      - Uppercase chars: {analysis['uppercase_usage']['count']}")
            print(f"      - Special chars: {analysis['special_characters']['count']}")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def get_all_analyses(self) -> dict:
        """Get all analyses (requires authentication)."""
        print(f"\n📈 Fetching all analyses")
        response = requests.get(
            f"{self.base_url}/analyses",
            headers=self._headers(include_auth=True)
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Found {result['total']} analyses")
            for analysis in result["analyses"][:3]:  # Show first 3
                print(f"      - {analysis['analysis_id']}: {analysis['text'][:30]}...")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def delete_user(self, user_id: str) -> dict:
        """Delete a user (requires authentication)."""
        print(f"\n🗑️  Deleting user: {user_id}")
        response = requests.delete(
            f"{self.base_url}/users/{user_id}",
            headers=self._headers(include_auth=True)
        )
        result = response.json()
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ User deleted")
        else:
            print(f"   ❌ Error: {result.get('detail', 'Unknown error')}")
        return result
    
    def test_without_token(self) -> dict:
        """Test calling a protected endpoint without a token."""
        print(f"\n⚠️  Testing protected endpoint WITHOUT token")
        response = requests.get(f"{self.base_url}/users")
        result = response.json()
        print(f"   Status: {response.status_code}")
        print(f"   Response: {result.get('detail', 'No detail')}")
        return result


def main():
    """Run comprehensive test suite."""
    client = APIClient()
    
    print("=" * 70)
    print("JWT AUTHENTICATION TEST SUITE")
    print("=" * 70)
    
    # Test 1: Try accessing protected endpoint without token
    print("\n[TEST 1] Access protected endpoint without token")
    client.test_without_token()
    
    # Test 2: Register new user
    print("\n[TEST 2] Register new user")
    client.register(
        name="Alice Johnson",
        email="alice@example.com",
        password="SecurePass123"
    )
    
    # Test 3: Login
    print("\n[TEST 3] Login with credentials")
    client.login(email="alice@example.com", password="SecurePass123")
    
    # Test 4: Now access protected endpoints with token
    print("\n[TEST 4] Access protected endpoints with valid token")
    client.get_all_users()
    
    # Test 5: Get specific user
    if client.user_id:
        print("\n[TEST 5] Get specific user")
        client.get_user(client.user_id)
    
    # Test 6: Analyze text
    if client.user_id:
        print("\n[TEST 6] Analyze text")
        client.analyze_text(
            user_id=client.user_id,
            text="Hello WORLD! This is a TEST."
        )
    
    # Test 7: Get all analyses
    print("\n[TEST 7] Get all analyses")
    client.get_all_analyses()
    
    # Test 8: Try with invalid credentials
    print("\n[TEST 8] Login with invalid password")
    client.login(email="alice@example.com", password="WrongPassword123")
    
    # Test 9: Password validation
    print("\n[TEST 9] Try registering with weak password")
    client.register(
        name="Bob Smith",
        email="bob@example.com",
        password="weak"  # Too short, no uppercase, no digits
    )
    
    print("\n" + "=" * 70)
    print("TEST SUITE COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to server at http://localhost:8000")
        print("   Make sure the FastAPI server is running:")
        print("   $ uvicorn main:app --reload")
    except Exception as e:
        print(f"❌ ERROR: {e}")
