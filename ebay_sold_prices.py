from selenium import webdriver
from bs4 import BeautifulSoup
import time
import csv
import os
import re


def parse_price(price_str: str):
    """
    Take text like 'US $299.99', '$1,200.00', 'US $9.99 to $12.99'
    and return a float (first number found).
    """
    if not price_str:
        return None

    s = price_str.replace(",", "")
    match = re.search(r"(\d+(\.\d+)?)", s)
    if not match:
        return None

    try:
        return float(match.group(1))
    except ValueError:
        return None


# ---------------- MAIN SCRIPT ----------------

search_term = input("What product do you want SOLD prices for on eBay? ").strip()

base_url = "https://www.ebay.com/sch/i.html"
# LH_Sold=1    => sold items
# LH_Complete=1 => completed listings
query = f"?_nkw={search_term.replace(' ', '+')}&LH_Sold=1&LH_Complete=1"
url = base_url + query

print(f"Opening: {url}")

driver = webdriver.Chrome()
driver.get(url)
time.sleep(5)  # wait for page to load

html = driver.page_source

# Save HTML for debugging
with open("debug_page.html", "w", encoding="utf-8") as f:
    f.write(html)

driver.quit()

soup = BeautifulSoup(html, "html.parser")

# NEW: use the data-listingid attribute (shown in your screenshot)
items = soup.select("li[data-listingid]")
print(f"Listing containers found on page: {len(items)}")

results = []
numeric_prices = []

for item in items:
    # ---- TITLE ----
    title_tag = (
        item.select_one(".s-card__title span") or
        item.select_one(".s-card__title") or
        item.select_one(".su-card__title span") or
        item.select_one(".su-card__title")
    )

    # Fallback: first link text inside the card
    if not title_tag:
        link = item.find("a")
        if link:
            title_tag = link

    if not title_tag:
        continue

    title = title_tag.get_text(strip=True)

    # ---- PRICE ----
    # Find the first <span> inside this card that contains a currency symbol
    price_span = item.find(
        "span",
        string=lambda t: t and any(sym in t for sym in ("$", "£", "€"))
    )

    if not price_span:
        continue

    price_text = price_span.get_text(strip=True)

    # Debug: print a few raw prices so we can see the format
    if len(results) < 5:
        print("Raw price text:", price_text)

    price_value = parse_price(price_text)
    if price_value is None:
        continue

    # ---- URL ----
    link_tag = item.select_one("a[href]")
    item_url = link_tag.get("href") if link_tag else ""

    # Condition is optional; leave empty for now
    condition = ""

    results.append((title, price_text, price_value, condition, item_url))
    numeric_prices.append(price_value)

print(f"\nListings kept with numeric prices: {len(numeric_prices)}")

if numeric_prices:
    min_price = min(numeric_prices)
    max_price = max(numeric_prices)
    avg_price = sum(numeric_prices) / len(numeric_prices)

    print(f"Lowest price:  {min_price:.2f}")
    print(f"Highest price: {max_price:.2f}")
    print(f"Average price: {avg_price:.2f}")

    print("\nFirst 5 results:")
    for title, price_text, price_value, condition, item_url in results[:5]:
        print(f"{price_text:>12} | {title}")
else:
    print("No valid numeric prices found.")

# ----- SAVE TO CSV NEXT TO THIS SCRIPT -----
base_dir = os.path.dirname(os.path.abspath(__file__))
csv_filename = os.path.join(base_dir, "ebay_results.csv")

with open(csv_filename, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Title", "PriceText", "PriceNumeric", "Condition", "URL"])
    writer.writerows(results)

print(f"\nSaved {len(results)} rows to {csv_filename}")
print("Also saved page HTML to debug_page.html")