# 🚀 Quick Start Guide - Telnyx Setup

## Current Status

✅ **Code is ready** - Auto-answer functionality is implemented
✅ **Database is set up** - ActiveCall table created
✅ **Frontend indicator** - Shows call status
✅ **Phone number found**: +12029798884 (connected to "SageAgent")

⚠️ **Need to fix**: Voice Application ID (current one returns 404)

## 🎯 Quick Setup (5 Minutes)

### Step 1: Find Your Voice Application ID

The phone number is connected to "SageAgent". You need to find the connection/voice app ID:

1. Go to: https://portal.telnyx.com/
2. Navigate to: **Call Control** → **Connections** (or **Telephony Applications**)
3. Find "SageAgent" or your voice application
4. Copy the **ID** (it's a long number)
5. Update `TaskAssistant/.env`:
   ```
   TELNYX_VOICE_APP_ID=your_actual_id_here
   ```

### Step 2: Set Up Webhook with ngrok

**Option A: Use the setup script** (easiest):
```bash
cd /Users/tejaschakkarwar/Documents/SprintSage
./setup_ngrok.sh
```

**Option B: Manual setup**:
```bash
# Install ngrok (if not installed)
brew install ngrok

# Start ngrok
ngrok http 8000
```

Then:
1. Copy the HTTPS URL shown (e.g., `https://abc123.ngrok.io`)
2. In Telnyx Dashboard → Your Voice Application → Set Inbound Webhook:
   - URL: `https://your-ngrok-url.ngrok.io/webhook/telnyx`
   - Method: `POST`

### Step 3: Verify Phone Number is Linked

1. Go to Telnyx Dashboard → **Phone Numbers**
2. Find: +12029798884
3. Verify it's connected to your Voice Application
4. If not, set the Connection dropdown to your Voice Application

### Step 4: Test!

1. **Make sure backend is running**:
   ```bash
   cd /Users/tejaschakkarwar/Documents/SprintSage
   source venv/bin/activate
   uvicorn TaskAssistant.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Make sure frontend is running**:
   ```bash
   cd /Users/tejaschakkarwar/Documents/SprintSage/frontend
   npm run dev
   ```

3. **Make a test call** to +12029798884

4. **Check**:
   - Server logs should show call answered
   - Frontend should show green "Call Active" indicator
   - After call, tasks should appear

## 🔍 Verify Setup

Run the setup checker:
```bash
python3 TaskAssistant/check_telnyx_setup.py
```

This will show:
- Your current configuration
- All voice applications
- All phone numbers
- What needs to be fixed

## 📞 Troubleshooting

### "Voice Application not found" error?
- The ID in `.env` is wrong
- Run the setup checker to find the correct ID
- Update `.env` with the correct ID

### Calls not being answered?
1. Check webhook URL is set in Telnyx dashboard
2. Check ngrok is running
3. Check backend logs for `call.initiated` events
4. Verify phone number is linked to voice application

### Webhook not received?
1. Test: `curl https://your-ngrok-url.ngrok.io/webhook/telnyx/test`
2. Check ngrok is showing requests
3. Verify webhook URL in Telnyx dashboard is correct

## 📚 Full Documentation

See `TELNYX_COMPLETE_SETUP.md` for detailed instructions.

