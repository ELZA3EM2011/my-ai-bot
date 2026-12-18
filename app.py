import os
import requests
from flask import Flask, request

app = Flask(__name__)

TOKEN = os.environ["TELEGRAM_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_KEY"]
BOT_USERNAME = os.environ.get("BOT_USERNAME", "")

@app.route("/")
def home():
    return "Bot is running"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    message = data.get("message", {})
    text = message.get("text", "")
    chat_id = message.get("chat", {}).get("id")
    chat_type = message.get("chat", {}).get("type")

    if not text or not chat_id:
        return "ok"

    if chat_type != "private" and BOT_USERNAME not in text:
        return "ok"

    question = text.replace(BOT_USERNAME, "").strip()
    if not question:
        question = "قول اهلا"

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={GEMINI_KEY}"
    r = requests.post(url, json={"contents": [{"parts": [{"text": question}]}]})
    
    try:
        answer = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except:
        answer = "حصلت مشكلة، جرب تاني كمان شوية"

    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  json={"chat_id": chat_id, "text": answer})
    return "ok"

render_url = os.environ.get("RENDER_EXTERNAL_URL")
if render_url:
    requests.get(f"https://api.telegram.org/bot{TOKEN}/setWebhook?url={render_url}/webhook")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
