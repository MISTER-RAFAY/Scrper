import requests

# 1. Your Config
TOKEN = "8287383917:AAH7KVDHNXz4y6JK6-r8sXNGGEpXrmAPYTY"
CHAT_ID = "7434308337"  # <--- The number from your screenshot

def test_message():
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": "✅ This is a test message from your Python Script!"
    }
    
    print("Attempting to send...")
    
    try:
        # We set a 10 second timeout
        response = requests.post(url, json=payload, timeout=10)
        
        # PRINT THE TRUTH
        print(f"Status Code: {response.status_code}")
        print(f"Telegram Response: {response.text}")
        
        if response.status_code == 200:
            print("\nSUCCESS! Check your phone now.")
        else:
            print("\nFAILED. Read the 'Telegram Response' error message above.")

    except Exception as e:
        print(f"\nCRITICAL ERROR: {e}")
        print("This means your internet is blocking the connection (VPN required).")

if __name__ == "__main__":
    test_message()