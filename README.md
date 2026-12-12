# Personal Assistant

A Streamlit personal assistant UI connected to an n8n webhook.

## Run locally

Copy `.env.example` to `.env` and put your private n8n webhook URL in `.env`:

```powershell
Copy-Item .env.example .env
notepad .env
uv run streamlit run app.py
```

Keep `.env` private and do not commit it. Both the app and `test_webhook.py` read `N8N_WEBHOOK_URL` from `.env` or the process environment, with the process environment taking precedence.
