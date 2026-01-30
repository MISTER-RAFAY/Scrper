import time
import re
import requests # Library for API requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURATION ---

# 1. DISCORD SETTINGS
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1463943593927377050/0M4-5lhL0Es2CuIACFugF3uc7jV7p4D20xq52AatMmIa1--_WNwyNF1qYWl7Usmuejtv"

# 2. TELEGRAM SETTINGS
TELEGRAM_BOT_TOKEN = "8287383917:AAH7KVDHNXz4y6JK6-r8sXNGGEpXrmAPYTY"
TELEGRAM_CHAT_ID = "7434308337"

# --- NOTIFICATION FUNCTIONS ---

def send_discord_alert(title, price, link):
    """Sends alert to Discord"""
    message = {
        "content": f"🚨 **STEAL ALERT**\n**Item:** {title}\n**Price:** ${price}\n**Link:** {link}"
    }
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=message, timeout=10)
        print(" -> Sent to Discord!")
    except Exception as e:
        print(f" -> Discord Error: {e}")

def send_telegram_alert(title, price, link):
    """Sends alert to Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    message_text = (
        f"🚨 <b>STEAL ALERT</b>\n\n"
        f"<b>Item:</b> {title}\n"
        f"<b>Price:</b> ${price}\n"
        f"<b>Link:</b> {link}"
    )
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message_text,
        "parse_mode": "HTML"
    }
    try:
        # Timeout added for stability
        requests.post(url, json=payload, timeout=10)
        print(" -> Sent to Telegram!")
    except Exception as e:
        print(f" -> Telegram Error: {e}")

# --- HELPER FUNCTIONS ---

def extract_price_number(price_text):
    if not price_text or price_text == "N/A":
        return None
    try:
        clean_text = price_text.replace(',', '')
        match = re.search(r"(\d+\.\d{2})", clean_text)
        if match:
            return float(match.group(1))
        match_int = re.search(r"(\d+)", clean_text)
        if match_int:
            return float(match_int.group(1))
        return None
    except:
        return None

def start_combined_monitor():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    # 👇👇👇 UNCOMMENT THE LINE BELOW TO HIDE THE BROWSER 👇👇👇
    options.add_argument("--headless")
    # 👆👆👆 REMOVE THE '#' SYMBOL ABOVE TO MAKE IT INVISIBLE

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    # SEARCH SETTINGS
    url = "https://www.ebay.com/sch/i.html?_nkw=iphone+12&_sop=10"
    keyword = "iphone"
    max_price = 300

    seen_links = set()

    try:
        print("Starting Combined Monitor (Discord + Telegram)...")
        print(f"Looking for {keyword} under ${max_price}...")

        while True:
            print("\n" + "="*50)
            print(f"Scanning at {time.strftime('%H:%M:%S')}...")
            driver.get(url)
            time.sleep(5) 

            potential_items = driver.find_elements(By.XPATH, "//*[contains(@class, 'title')]")
            
            count = 0
            for item in potential_items:
                if count == 15:
                    break

                try:
                    title_text = item.text
                    if not title_text.strip() or "Shop on eBay" in title_text:
                        continue
                    if keyword.lower() not in title_text.lower():
                        continue

                    clean_title = title_text.replace("Opens in a new window or tab", "").strip()

                    # Price Logic
                    price_str = "N/A"
                    current_element = item
                    for i in range(5): 
                        try:
                            current_element = current_element.find_element(By.XPATH, "./..")
                            parent_text = current_element.text
                            if "$" in parent_text:
                                for line in parent_text.split('\n'):
                                    if "$" in line and "off" not in line.lower(): 
                                        price_str = line
                                        break
                                if price_str != "N/A":
                                    break
                        except:
                            break
                    
                    actual_price = extract_price_number(price_str)

                    # Filter Logic
                    if actual_price is not None and actual_price < max_price:
                        try:
                            if item.tag_name == 'a':
                                link = item.get_attribute("href")
                            else:
                                link = item.find_element(By.XPATH, "./ancestor::a").get_attribute("href")
                        except:
                            link = "Link not found"

                        if link == "Link not found" or link is None:
                            continue
                        
                        if link in seen_links:
                            continue
                        
                        seen_links.add(link)

                        print(f"🚨 DEAL FOUND! 🚨")
                        print(f"Title: {clean_title}")
                        print(f"Price: ${actual_price}")
                        
                        # --- SEND ALERTS HERE ---
                        send_discord_alert(clean_title, actual_price, link)
                        send_telegram_alert(clean_title, actual_price, link)
                        
                        print("-" * 50)

                    count += 1

                except Exception as e:
                    continue
            
            print("Waiting 60 seconds...")
            time.sleep(60)

    except KeyboardInterrupt:
        print("\nStopping script...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    start_combined_monitor()