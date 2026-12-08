# Maxx.Achados Telegram Bot

## Render
- Service type: Background Worker
- Build command: `pip install -r requirements.txt`
- Start command: `python bot.py`

## Environment variable
Configure `BOT_TOKEN` in the Render service environment. Never commit the Telegram token.

## Database
The included `maxx_achados.db` starts with the products imported from the original Colab database.
SQLite data written to a Render service's normal filesystem may be lost on redeploy/restart. For durable new registrations, attach a persistent disk and set `DB_PATH` to a path on that disk, or migrate to a managed database.
