# USERNAME HUNTER PRO

Premium-style Telegram username idea generator.
Deploys from GitHub to Render using a Telegram webhook
and PostgreSQL.

## Features

- 5- and 6-letter name ideas
- Luxury, Minimal, Cyber, Soft and Rare categories
- Premium editorial collection
- Personal favorites stored in PostgreSQL
- Favorites pagination and removal
- Conservative username lookup via Telegram Bot API
- Webhook secret validation and /health endpoint
- Admin /stats command (optional ADMIN_IDS)

## Deploy (GitHub + Render)

1. Create a GitHub repository and upload the contents of this folder.
2. In Render, choose New → Blueprint and connect that GitHub repository.
3. Render reads render.yaml and creates the web service
   and PostgreSQL database.
4. In the Render service environment, add BOT_TOKEN
   with the token from BotFather.
5. Deploy. The app sets its Telegram webhook automatically
   using RENDER_EXTERNAL_URL.

## Important Render free-tier notes

This Blueprint uses free resources to avoid silently creating
paid services. Render currently documents that free web
services sleep after 15 minutes without inbound traffic
and may take about a minute to wake.

The free Postgres database expires after 30 days.

For a continuously available bot and durable data, upgrade
the web service and database to paid plans in Render before
relying on it.

## Username availability limitation

Telegram Bot API getChat can confirm that a public chat
resolves. A failed lookup does not prove that a username
is available.

The bot labels such cases as НЕ ПРОВЕРЕНО.

Bot API has no universal endpoint to check availability
of arbitrary personal usernames.

The generator produces ideas, not verified free names
or financial valuations.

## Security

- Never commit .env or paste your bot token into source code.
- Keep WEBHOOK_SECRET private.
- Rotate the BotFather token immediately if it is exposed.
