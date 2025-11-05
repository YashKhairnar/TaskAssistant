# Complete Telnyx Setup Guide

## ✅ What's Already Done

1. ✅ **Code to auto-answer calls** - When `call.initiated` webhook arrives, server automatically answers
2. ✅ **Call tracking** - Active calls are tracked in database
3. ✅ **Frontend indicator** - Shows when a call is active
4. ✅ **Transcription handling** - Automatically extracts tasks from call transcripts

## 🔧 What You Need to Do

### Step 1: Verify/Update Voice Application ID

Run the setup checker:
```bash
python3 TaskAssistant/check_telnyx_setup.py
```

This will:
- Show your current configuration
- List all your voice applications
- Show which phone numbers you have

**If the voice app ID is wrong:**
1. Copy the correct ID from the output
2. Update `TaskAssistant/.env`:
   ```
   TELNYX_VOICE_APP_ID=correct_id_here
   ```

### Step 2: Set Up ngrok for Local Testing

1. **Install ngrok** (if not installed):
   ```bash
   brew install ngrok
   # OR download from https://ngrok.com
   ```

2. **Start ngrok**:
   ```bash
   ngrok http 8000
   ```

3. **Copy the HTTPS URL** shown (e.g., `https://abc123.ngrok.io`)

4. **Update Telnyx Dashboard**:
   - Go to: https://portal.telnyx.com/
   - Navigate to: **Call Control** → **Telephony Applications**
   - Find your voice application
   - Click **Edit**
   - Set **Inbound Webhook URL** to: `https://your-ngrok-url.ngrok.io/webhook/telnyx`
   - Set **Webhook Method** to: `POST`
   - **Save**

### Step 3: Link Phone Number to Voice Application

1. In Telnyx Dashboard → **Phone Numbers**
2. Find the phone number you want to use
3. Click on it
4. Set **Connection** dropdown to your Voice Application
5. **Save**

### Step 4: Enable Transcription (Optional but Recommended)

1. In your Voice Application settings
2. Enable **Transcription**
3. Set provider to **Google** or **Deepgram**
4. Set language to **en-US**

### Step 5: Test the Setup

1. **Make sure your backend is running**:
   ```bash
   cd /Users/tejaschakkarwar/Documents/SprintSage
   source venv/bin/activate
   uvicorn TaskAssistant.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Make sure ngrok is running** (if testing locally):
   ```bash
   ngrok http 8000
   ```

3. **Make a test call** to your Telnyx number

4. **Check server logs** - you should see:
   ```
   📞 Received Telnyx webhook: call.initiated
   📞 Call initiated - responding with call control to answer
   ✅ Answering incoming call: abc123
   ✅ Call answered successfully
   ✅ Greeting spoken
   ```

5. **Check the frontend** - you should see the green "Call Active" indicator appear

6. **Speak some tasks** during the call:
   - "I need to finish the project report by Friday"
   - "Schedule a meeting with the team next week"

7. **After the call ends**, check:
   - Tasks should appear in the frontend
   - Server logs should show transcription received
   - Database should have the transcript and tasks

## 🔍 Troubleshooting

### Call Still Not Answered?

1. **Check webhook is being received**:
   - Look at server logs for `call.initiated` events
   - If using webhook.site, check there too

2. **Verify webhook URL**:
   - Make sure ngrok URL is correct
   - Make sure it's HTTPS (not HTTP)
   - Test: `curl https://your-ngrok-url.ngrok.io/webhook/telnyx/test`

3. **Check API key**:
   - Verify `TELNYX_API_KEY` is correct in `.env`
   - Test with: `python3 TaskAssistant/check_telnyx_setup.py`

4. **Verify voice app ID**:
   - Run the setup checker to see all voice apps
   - Make sure the ID matches one of your actual voice applications

### Webhook Not Being Received?

1. **Check ngrok is running**: `ps aux | grep ngrok`
2. **Check backend is accessible**: `curl http://localhost:8000/tasks`
3. **Test webhook endpoint**: 
   ```bash
   curl -X POST https://your-ngrok-url.ngrok.io/webhook/telnyx/test \
     -H "Content-Type: application/json" \
     -d '{"test": "data"}'
   ```

### API Errors?

1. **Check API key permissions** - Make sure it has Call Control permissions
2. **Check rate limits** - Telnyx has rate limits on API calls
3. **Check error logs** - Look for specific error messages in server logs

## 📋 Quick Checklist

- [ ] Voice Application ID is correct in `.env`
- [ ] ngrok is installed and running
- [ ] Webhook URL is set in Telnyx dashboard
- [ ] Phone number is linked to voice application
- [ ] Backend server is running on port 8000
- [ ] Frontend is running on port 3000
- [ ] Test call was made and answered
- [ ] Tasks are being created from transcripts

## 🎯 Next Steps After Setup

Once everything is working:

1. **Production Deployment**:
   - Replace ngrok with a real domain
   - Update webhook URL in Telnyx dashboard
   - Set up SSL certificate

2. **Customize Greeting**:
   - Edit the greeting message in `TaskAssistant/telnyx_handler.py`
   - Change the `speak_text` call in `handle_incoming_call()`

3. **Add More Features**:
   - Real-time transcription display
   - Call recording
   - Multiple agent support
   - Call analytics

## 📞 Support

If you're still having issues:
1. Check Telnyx status: https://status.telnyx.com/
2. Review Telnyx docs: https://developers.telnyx.com/
3. Check server logs for specific error messages
4. Run the setup checker again: `python3 TaskAssistant/check_telnyx_setup.py`

