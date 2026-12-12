import os
from pathlib import Path

import requests


def load_webhook_url() -> str:
    value = os.environ.get("N8N_WEBHOOK_URL")
    if value:
        return value

    env_file = Path(__file__).with_name(".env")
    try:
        lines = env_file.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return ""

    for line in lines:
        key, separator, raw_value = line.partition("=")
        if separator and key.strip() == "N8N_WEBHOOK_URL":
            value = raw_value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\\\"'":
                value = value[1:-1]
            return value
    return ""

user_message="Hi how are you"

request_message = {
    "message" : user_message
}

url = load_webhook_url()
if not url:
    raise SystemExit("Set N8N_WEBHOOK_URL to your n8n test webhook URL before running this script.")


response = requests.post(url, json=request_message, timeout=30)

print(response.status_code)
print(response.json()[0]["output"])
