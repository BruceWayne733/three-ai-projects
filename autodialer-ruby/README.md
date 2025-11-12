# Autodialer

Rails 8 sample autodialer that can batch call Indian phone numbers using the Twilio Voice API and generate scripts plus commands with Perplexity AI.

## Core Features

- Upload or paste up to 500 phone numbers per campaign (validated to +91/E.164, limited to toll-free 1800 numbers unless `ALLOW_REAL_DIALS=true`).
- Sequential autodialing via `CampaignDialerJob`, with progress tracking and call logs (answered vs failed).
- AI voice synthesis via Deepgram TTS streamed to Twilio calls (`webhooks/twilio_audio` endpoint) with status callbacks.
- AI prompt console powered by Perplexity AI that can interpret natural-language tasks like “make a call to 1800xxxxxxx”.
- On-demand AI call script generator with a safe fallback script.

## Getting Started

1. Install dependencies:
   ```bash
   bundle install
   rails db:prepare
   ```

2. Set required environment variables (use `.env` with `dotenv-rails` in development):
   ```
   TWILIO_ACCOUNT_SID=...
   TWILIO_AUTH_TOKEN=...
   TWILIO_CALLER_ID=+91XXXXXXXXXX
   PERPLEXITY_API_KEY=...
   PERPLEXITY_MODEL=pplx-7b-online
   DEEPGRAM_API_KEY=...
   DEEPGRAM_VOICE_MODEL=aura-asteria-en
   APP_HOST=localhost:3000
   APP_PROTOCOL=http
   ```
   Optional:
   ```
   ALLOW_REAL_DIALS=false # default safety guard
   TWILIO_VOICE=Polly.Aditi
   PERPLEXITY_TEMPERATURE=0.2
   DIALER_INTERVAL_SECONDS=10
   SKIP_TWILIO_SIGNATURE=true # only for local testing
   DEEPGRAM_CACHE_TTL=21600
   ```

3. Run the Rails server: `bin/rails server`.

4. Visit `http://localhost:3000`:
   - Create a campaign, paste toll-free `1800` numbers (for testing, never dial real numbers).
   - Start the campaign to enqueue sequential calls.
   - Use the **AI Prompt** page to run natural language commands.

5. Expose the webhooks while developing (e.g. `ngrok http 3000`) and set the public URL in `APP_HOST`.

## Safety Notes

- The app only dials numbers starting with `+911800` or `+91800` unless `ALLOW_REAL_DIALS=true`. Keep it `false` during development.
- Twilio signature validation is enforced unless explicitly skipped. Never skip in production.
- AI scripts are short and non-personal; review generated content before running large campaigns.
- Deepgram requests are cached by script hash for `DEEPGRAM_CACHE_TTL` seconds (default six hours). Rotate scripts if you want fresh speech variations.

## Background Jobs

`CampaignDialerJob` re-enqueues itself after every call to drip dial numbers. Configure Active Job adapter or enqueue backend as needed (Solid Queue is included by default in Rails 8).
