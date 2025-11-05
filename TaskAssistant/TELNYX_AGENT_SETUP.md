# Telnyx Agent Setup - Answering Calls

## Problem: Agent Not Picking Up Calls

If your agent isn't answering calls, you need to configure the **Voice Application** in Telnyx to handle incoming calls.

## Setup Steps

### 1. Configure Voice Application Webhook

Your voice application needs a webhook URL to receive call events. This is different from the transcription webhook.

1. Go to **Telnyx Dashboard** → **Call Control** → **Telephony Applications**
2. Find your voice application (ID: `2821493646036043113`)
3. Click on it to edit
4. Set the **Inbound Webhook URL** to:
   - For local testing with ngrok: `https://your-ngrok-url.ngrok.io/webhook/telnyx`
   - For production: `https://your-domain.com/webhook/telnyx`

### 2. Link Phone Number to Voice Application

1. Go to **Phone Numbers** in Telnyx dashboard
2. Find the phone number you're calling
3. Set the **Connection** to your Voice Application (`2821493646036043113`)

### 3. Configure Inbound Call Handling

The voice application needs to know what to do when a call comes in. You have two options:

#### Option A: Use Telnyx Call Control API (Recommended)

Configure your voice application to send webhooks for inbound calls. When a call comes in:
1. Telnyx sends `call.initiated` webhook
2. Your server responds with call control commands (answer, say, etc.)

#### Option B: Use Telnyx Studio/Agent Builder

If you're using Telnyx's agent builder, ensure:
1. The agent is active
2. The phone number is linked to the agent
3. Inbound calls are routed to the agent

### 4. Test Your Configuration

Use the debug endpoints to verify:

```bash
# Check configuration
curl http://localhost:8000/telnyx/debug/config

# Check voice application details
curl http://localhost:8000/telnyx/debug/voice-app

# List all voice applications
curl http://localhost:8000/telnyx/debug/voice-apps

# List phone numbers
curl http://localhost:8000/telnyx/debug/phone-numbers
```

## Common Issues

1. **Phone number not linked**: The phone number must be connected to your voice application
2. **No inbound webhook**: Voice application needs an inbound webhook URL configured
3. **Agent not active**: Make sure the agent/voice application is active
4. **Wrong connection ID**: Verify the `TELNYX_VOICE_APP_ID` matches your actual voice application ID

## Next Steps

After configuring the voice application:
1. Make a test call to your Telnyx number
2. The agent should answer
3. Speak your tasks
4. After the call, transcription webhook will arrive
5. Tasks will be automatically extracted

