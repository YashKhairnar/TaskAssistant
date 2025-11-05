# Telnyx Call Answering Setup

## Problem: Agent Not Answering Calls

The agent isn't picking up because the webhook needs to respond with **Call Control commands** to answer the call.

## How It Works

When Telnyx receives an incoming call:
1. Telnyx sends `call.initiated` webhook to `/webhook/telnyx`
2. Your server MUST respond with Call Control commands to answer the call
3. The response should include `answer` and optionally `speak` commands

## Current Implementation

The webhook handler now automatically responds to `call.initiated` events with:
- `answer` command - to pick up the call
- `speak` command - to greet the caller

## Telnyx Dashboard Configuration

### 1. Verify Voice Application ID

The voice application ID `2821493646036043113` is returning a 404 error. You need to:

1. Go to **Telnyx Dashboard** → **Call Control** → **Telephony Applications**
2. Find your actual voice application
3. Copy the correct ID
4. Update `.env` file:
   ```
   TELNYX_VOICE_APP_ID=your_actual_voice_app_id
   ```

### 2. Configure Inbound Webhook

1. Go to **Telephony Applications** → Your Voice App
2. Set **Inbound Webhook URL** to:
   - Local: Use ngrok: `https://your-ngrok-url.ngrok.io/webhook/telnyx`
   - Production: `https://your-domain.com/webhook/telnyx`
3. Set **Webhook Method** to `POST`

### 3. Link Phone Number

1. Go to **Phone Numbers**
2. Find the number you're calling
3. Set **Connection** to your Voice Application
4. Ensure the number is active

### 4. Enable Transcription

In your Voice Application settings:
- Enable **Transcription**
- Set provider to **Google** or **Deepgram**
- Set language to **en-US**

## Testing

1. Make a call to your Telnyx number
2. Check server logs - you should see:
   ```
   📞 Call initiated - responding with call control to answer
   ✅ Answering incoming call: abc123
   ```
3. The call should be answered automatically
4. You should hear the greeting message

## Troubleshooting

### Call Still Not Answered?

1. **Check webhook is receiving events**:
   - Look at server logs for `call.initiated` events
   - Check webhook.site if using it for testing

2. **Verify webhook response format**:
   - Telnyx expects specific Call Control command format
   - Response should include `commands` array

3. **Check voice application ID**:
   - Run: `curl http://localhost:8000/telnyx/debug/voice-apps`
   - Find the correct ID and update `.env`

4. **Verify phone number is linked**:
   - Phone number must be connected to the voice application
   - Check in Telnyx dashboard

### Using ngrok for Local Testing

1. Install ngrok: `brew install ngrok` (or download from ngrok.com)
2. Start ngrok: `ngrok http 8000`
3. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
4. Update Telnyx webhook URL to: `https://abc123.ngrok.io/webhook/telnyx`
5. Make a test call

## Alternative: Use Telnyx Studio

If Call Control API is too complex, you can use Telnyx Studio:
1. Go to **Telnyx Dashboard** → **Studio**
2. Create a Flow for your voice application
3. Configure it to answer calls and route to your agent
4. This doesn't require webhook call control responses

