import requests
import os

# 🔐 Get from environment variables (Render)
TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    
    data = {
        "chat_id": CHAT_ID,
        "text": msg,
        "parse_mode": "Markdown"
    }

    response = requests.post(url, data=data)

    # Optional: print response for debugging
    print(response.text)


# 🚀 Test message
if __name__ == "__main__":
    send_telegram("🔥 Job bot deployed successfully!")
