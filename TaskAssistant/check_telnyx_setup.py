#!/usr/bin/env python3
"""
Script to check Telnyx setup and provide setup instructions.
"""
import os
import sys
import httpx
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)
load_dotenv()

TELNYX_API_KEY = os.getenv("TELNYX_API_KEY")
TELNYX_VOICE_APP_ID = os.getenv("TELNYX_VOICE_APP_ID")
TELNYX_WEBHOOK_URL = os.getenv("TELNYX_WEBHOOK_URL")
TELNYX_BASE_URL = "https://api.telnyx.com/v2"

def get_headers():
    if not TELNYX_API_KEY:
        return None
    return {
        "Authorization": f"Bearer {TELNYX_API_KEY}",
        "Content-Type": "application/json"
    }

def check_voice_apps():
    """List all voice applications to find the correct ID."""
    headers = get_headers()
    if not headers:
        return None
    
    try:
        response = httpx.get(
            f"{TELNYX_BASE_URL}/telephony_applications",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return {"error": str(e)}

def check_phone_numbers():
    """List all phone numbers."""
    headers = get_headers()
    if not headers:
        return None
    
    try:
        response = httpx.get(
            f"{TELNYX_BASE_URL}/phone_numbers",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return {"error": str(e)}

def main():
    print("=" * 60)
    print("Telnyx Setup Checker")
    print("=" * 60)
    print()
    
    # Check API Key
    if not TELNYX_API_KEY:
        print("❌ TELNYX_API_KEY not set in .env file")
        print("   Add: TELNYX_API_KEY=your_api_key_here")
        return
    else:
        print(f"✅ TELNYX_API_KEY is set: {TELNYX_API_KEY[:20]}...")
    
    # Check Voice App ID
    if not TELNYX_VOICE_APP_ID:
        print("❌ TELNYX_VOICE_APP_ID not set in .env file")
    else:
        print(f"✅ TELNYX_VOICE_APP_ID is set: {TELNYX_VOICE_APP_ID}")
    
    # Check Webhook URL
    if not TELNYX_WEBHOOK_URL:
        print("⚠️  TELNYX_WEBHOOK_URL not set (using test webhook.site)")
    else:
        print(f"✅ TELNYX_WEBHOOK_URL is set: {TELNYX_WEBHOOK_URL}")
    
    print()
    print("=" * 60)
    print("Checking Voice Applications...")
    print("=" * 60)
    
    apps = check_voice_apps()
    if apps and "data" in apps:
        print(f"\n✅ Found {len(apps['data'])} voice application(s):\n")
        for app in apps['data']:
            app_id = app.get('id', 'N/A')
            name = app.get('name', 'Unnamed')
            active = app.get('active', False)
            status = "✅ Active" if active else "❌ Inactive"
            print(f"  ID: {app_id}")
            print(f"  Name: {name}")
            print(f"  Status: {status}")
            if app_id == TELNYX_VOICE_APP_ID:
                print(f"  → This matches your TELNYX_VOICE_APP_ID ✓")
            print()
    elif apps and "error" in apps:
        print(f"\n❌ Error fetching voice applications: {apps['error']}")
    else:
        print("\n❌ Could not fetch voice applications")
    
    print("=" * 60)
    print("Checking Phone Numbers...")
    print("=" * 60)
    
    numbers = check_phone_numbers()
    if numbers and "data" in numbers:
        print(f"\n✅ Found {len(numbers['data'])} phone number(s):\n")
        for num in numbers['data'][:5]:  # Show first 5
            phone_num = num.get('phone_number', 'N/A')
            connection_id = num.get('connection_name', 'Not linked')
            print(f"  Number: {phone_num}")
            print(f"  Connection: {connection_id}")
            print()
    elif numbers and "error" in numbers:
        print(f"\n❌ Error fetching phone numbers: {numbers['error']}")
    else:
        print("\n❌ Could not fetch phone numbers")
    
    print()
    print("=" * 60)
    print("Setup Instructions")
    print("=" * 60)
    print("""
1. UPDATE VOICE APPLICATION ID:
   - If the voice app ID above doesn't match, update .env:
     TELNYX_VOICE_APP_ID=correct_id_here

2. CONFIGURE WEBHOOK (for local testing with ngrok):
   - Install ngrok: brew install ngrok
   - Start ngrok: ngrok http 8000
   - Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
   - In Telnyx Dashboard → Voice Application → Set Inbound Webhook:
     https://your-ngrok-url.ngrok.io/webhook/telnyx

3. LINK PHONE NUMBER:
   - In Telnyx Dashboard → Phone Numbers
   - Find your number → Set Connection to your Voice Application

4. TEST:
   - Make a call to your Telnyx number
   - Check server logs for call events
   - The agent should answer automatically
    """)

if __name__ == "__main__":
    main()

