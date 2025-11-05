# Telnyx Integration Setup

This integration allows SprintSage to receive call transcriptions from Telnyx and automatically extract tasks from them.

## Setup Steps

### 1. Configure Telnyx Webhook

1. Log in to your Telnyx account
2. Go to **Call Control** → **Webhooks**
3. Create a new webhook with the following settings:
   - **Webhook URL**: `https://your-domain.com/webhook/telnyx`
   - **Event Types**: 
     - `call.transcription.completed` (required)
     - `call.initiated` (optional, for tracking)
     - `call.answered` (optional, for tracking)
   - **HTTP Method**: POST
   - **Auth**: Optional (recommended to add secret for security)

### 2. Enable Transcription in Telnyx

1. In your Telnyx dashboard, go to **Call Control** → **Agents**
2. Configure your agent to enable transcription:
   - Set `transcription_enabled: true`
   - Set `transcription_provider: "google"` or `"deepgram"`
   - Configure transcription settings as needed

### 3. Configure Environment Variables

Add these to your `.env` file:

```bash
# Telnyx (optional, for webhook verification)
TELNYX_WEBHOOK_SECRET=your_webhook_secret_here

# LLM for task extraction (required for automatic extraction)
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.0-flash
```

### 4. Test the Integration

1. Make a call to your Telnyx number
2. Speak tasks during the call (e.g., "I need to finish the project by Friday", "Create a report about sales")
3. After the call ends, Telnyx will send the transcription to your webhook
4. Check your database - tasks should be automatically created

## API Endpoints

### Webhook Endpoint
- **POST** `/webhook/telnyx` - Receives Telnyx webhook events

### Manual Processing
- **POST** `/telnyx/transcripts/{transcript_id}/process` - Manually process a transcript
- **GET** `/telnyx/transcripts` - List all call transcripts

## How It Works

1. User calls the Telnyx agent
2. Call is transcribed by Telnyx
3. Telnyx sends `call.transcription.completed` webhook to `/webhook/telnyx`
4. System stores transcript in `call_transcripts` table
5. LLM extracts actionable tasks from the transcript
6. Tasks are automatically created in the database
7. Tasks appear in the frontend immediately

## Example Call Transcript

**User says during call:**
> "Hi, I need to finish the marketing report by Friday. Also, I should schedule a meeting with the design team next week. Oh, and don't forget to update the website with the new product photos."

**System extracts:**
- Task 1: "Finish marketing report" (Due: Friday)
- Task 2: "Schedule meeting with design team" (Due: Next week)
- Task 3: "Update website with new product photos"

## Troubleshooting

- **No tasks created**: Check if `GEMINI_API_KEY` is set
- **Webhook not received**: Verify webhook URL is publicly accessible (use ngrok for local testing)
- **Tasks not accurate**: The LLM may need better prompts - adjust `extract_tasks_from_transcript()` in `telnyx_webhook.py`

## Local Testing with ngrok

For local development, use ngrok to expose your server:

```bash
ngrok http 8000
```

Then use the ngrok URL in your Telnyx webhook configuration:
- `https://your-ngrok-url.ngrok.io/webhook/telnyx`

