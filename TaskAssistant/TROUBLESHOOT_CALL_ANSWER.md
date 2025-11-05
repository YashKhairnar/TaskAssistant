# Troubleshooting: Call Ringing But Not Answering

## Problem
Call is ringing but agent doesn't pick up.

## Debugging Steps

### 1. Check if Webhook is Being Received

**Check server logs** when you make a call:
```bash
# If using run.sh, check logs
tail -f /tmp/sprintsage_backend.log

# Or check the terminal where backend is running
```

**Look for:**
- `📞 Received Telnyx webhook: call.initiated`
- `📞 Received Telnyx webhook: call.ringing`
- `✅ Answering incoming call: ...`

**If you DON'T see these logs:**
- Webhook isn't reaching your server
- Check webhook URL in Telnyx dashboard
- Verify ngrok is running (if testing locally)
- Test webhook endpoint: `curl https://your-ngrok-url.ngrok.io/webhook/telnyx/test`

### 2. Check Webhook Response Format

The server should return:
```json
{
  "commands": [
    {
      "type": "answer",
      "call_control_id": "..."
    },
    {
      "type": "speak",
      "call_control_id": "...",
      "payload": "Hello! ...",
      "voice": "female",
      "language": "en-US"
    }
  ]
}
```

### 3. Verify Connection Configuration

1. **Check Connection ID**:
   ```bash
   python3 TaskAssistant/check_telnyx_setup.py
   ```
   Verify the connection ID matches what's in `.env`

2. **Check Telnyx Dashboard**:
   - Go to Connections → Your Connection
   - Verify **Inbound Webhook URL** is set correctly
   - Should be: `https://your-ngrok-url.ngrok.io/webhook/telnyx`
   - **Webhook Method**: POST

### 4. Test Webhook Manually

```bash
# Test the webhook endpoint
curl -X POST http://localhost:8000/webhook/telnyx \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "event_type": "call.initiated",
      "call_control_id": "test-123",
      "from": "+12029798884",
      "to": "+12029798884"
    }
  }'
```

Expected response should include `commands` array.

### 5. Check Telnyx Webhook Logs

1. Go to Telnyx Dashboard → **Call Control** → **Webhooks**
2. Check webhook delivery status
3. Look for failed deliveries or errors

### 6. Alternative: Use Telnyx Studio/Flow

If webhook-based answer isn't working, you can use Telnyx Studio:
1. Go to Telnyx Dashboard → **Studio**
2. Create a Flow that:
   - Answers incoming calls
   - Routes to your agent
   - Enables transcription
3. Link this Flow to your Connection

## Common Issues

### Issue 1: Webhook Not Received
**Symptoms**: No logs when call comes in
**Solution**: 
- Verify ngrok is running
- Check webhook URL in Telnyx dashboard
- Test webhook endpoint manually

### Issue 2: Webhook Received But Call Not Answered
**Symptoms**: See logs but call doesn't answer
**Solution**:
- Check webhook response format in logs
- Verify `call_control_id` is extracted correctly
- Check if API answer (backup method) is working

### Issue 3: Wrong Connection ID
**Symptoms**: Webhook received but errors about connection
**Solution**:
- Run `python3 TaskAssistant/check_telnyx_setup.py`
- Update `.env` with correct connection ID

### Issue 4: Webhook Response Format Wrong
**Symptoms**: Call rings but doesn't answer
**Solution**:
- Check server logs for the exact response format
- Compare with Telnyx documentation
- The code now uses both webhook response AND API call as backup

## Current Implementation

The code now:
1. ✅ Returns call control commands in webhook response
2. ✅ Also makes API call to answer (as backup)
3. ✅ Handles both `call.initiated` and `call.ringing` events
4. ✅ Extensive logging for debugging

## Next Steps

1. **Make a test call**
2. **Check server logs** - look for:
   ```
   📞 Received Telnyx webhook: call.initiated
   📞 call.initiated - responding with call control to answer
   ✅ Answering incoming call: abc123
   ✅ Returning call control commands to answer call
   ✅ Also answered call via API as backup
   ```
3. **If webhook is received but call doesn't answer**:
   - Check Telnyx webhook delivery logs
   - Verify connection settings in Telnyx dashboard
   - Try using Telnyx Studio instead

## Test Script

Run this to test the webhook locally:
```bash
python3 TaskAssistant/test_telnyx_webhook.py
```

This simulates a `call.initiated` webhook and shows you the response.

