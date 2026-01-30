import requests

TOKEN = "8287383917:AAH7KVDHNXz4y6JK6-r8sXNGGEpXrmAPYTY"
url = f"https://api.telegram.org/bot{TOKEN}/getMe"

response = requests.get(url)
data = response.json()

if data["ok"]:
    bot_username = data["result"]["username"]
    print("\n" + "="*40)
    print(f"SUCCESS! This token belongs to: @{bot_username}")
    print(f"👉 GO TO TELEGRAM AND SEARCH FOR: @{bot_username}")
    print(f"👉 CLICK 'START' ON THAT SPECIFIC BOT")
    print("="*40 + "\n")
else:
    print("Invalid Token")