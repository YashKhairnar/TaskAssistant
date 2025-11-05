# Telnyx Webhook Response Format for Answering Calls

## Current Situation

✅ Webhook is being received
✅ Server is responding with: `{"commands": [{"type": "answer"}]}`
❌ Call is not being answered (hangs up immediately)

## The Problem

The webhook response format might not match what Telnyx expects. The 422 error on the API call is **expected** - Telnyx doesn't allow answering inbound calls via API, only through webhook responses.

## Possible Webhook Response Formats

Telnyx might expect one of these formats:

### Format 1: Commands Array (Current)
```json
{
  "commands": [
    {"type": "answer"}
  ]
}
```

### Format 2: Direct Action
```json
{
  "action": "answer"
}
```

### Format 3: Empty Response (Answer via API later)
```json
{}
```

### Format 4: Telnyx Call Control Format
```json
{
  "commands": [
    {
      "type": "answer",
      "params": {}
    }
  ]
}
```

## What to Check in Telnyx Dashboard

1. **Go to**: Telnyx Dashboard → Connections → Your Connection
2. **Check these settings**:
   - **Inbound Webhook URL**: Should be set to your ngrok URL
   - **Webhook Method**: Should be POST
   - **Call Control Mode**: Should be "Webhook" or "Webhook-based"
   - **Response Format**: Check if there's a setting for expected response format

3. **Alternative**: Use Telnyx Studio
   - Create a Flow that answers calls
   - Link it to your connection
   - This is more reliable than webhook responses

## Testing Different Formats

To test different formats, modify `TaskAssistant/telnyx_handler.py` in the `handle_incoming_call` function:

```python
# Try Format 1 (current)
response = {"commands": [{"type": "answer"}]}

# Or try Format 2
response = {"action": "answer"}

# Or try Format 3
response = {}
```

## Next Steps

1. **Check Telnyx Connection Settings** - Verify webhook format requirements
2. **Check Telnyx Documentation** - Look for exact webhook response format
3. **Try Telnyx Studio** - More reliable than webhook responses
4. **Contact Telnyx Support** - They can tell you the exact format needed

## Why API Answer Doesn't Work

The 422 error is **normal** - Telnyx doesn't allow answering inbound calls via API. The webhook response is the only way to answer inbound calls.

## Current Code Status

✅ Webhook handler is working correctly
✅ Response is being sent
❓ Response format might not match Telnyx expectations
❓ Connection might not be configured for webhook-based call control

