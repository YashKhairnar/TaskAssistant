#!/usr/bin/env python3
"""
Test script to simulate a Telnyx call.initiated webhook
"""
import requests
import json

# Test webhook payload (typical Telnyx format)
test_payload = {
    "data": {
        "event_type": "call.initiated",
        "call_control_id": "test-call-123",
        "call_leg_id": "leg-123",
        "call_session_id": "session-123",
        "connection_id": "2821479639577265544",
        "from": "+12029798884",
        "to": "+12029798884",
        "direction": "inbound",
        "state": "ringing"
    },
    "meta": {
        "attempt": 1,
        "delivered_to": "https://your-webhook-url.com/webhook/telnyx"
    }
}

# Alternative format
test_payload_alt = {
    "event_type": "call.initiated",
    "call_control_id": "test-call-123",
    "call_leg_id": "leg-123",
    "from": "+12029798884",
    "to": "+12029798884",
    "direction": "inbound"
}

if __name__ == "__main__":
    url = "http://localhost:8000/webhook/telnyx"
    
    print("Testing Telnyx webhook with call.initiated event...")
    print(f"Sending to: {url}")
    print(f"Payload: {json.dumps(test_payload, indent=2)}")
    print()
    
    try:
        response = requests.post(url, json=test_payload, headers={"Content-Type": "application/json"})
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

