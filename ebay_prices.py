from selenium import webdriver
from bs4 import BeautifulSoup
import time
import csv
import os

search_term = input("What product do you want to search on eBay? ").strip()

driver = webdriver.Chrome()
url = f"https://www.ebay.com/sch/i.html?_nkw={search_term.replace(' ', '+')}"
print(f"Opening: {url}")
driver.get(url)

time.sleep(5)

html = driver.page_source
driver.quit()

soup = BeautifulSoup(html, "html.parser")
items = soup.select("li.s-item")

results = []

for item in items:
    # Skip sponsored / ad listings
    badge = item.select_one(".s-item__title--tag")
    if badge:
        badge_text = badge.get_text(strip=True).lower()
        if "sponsored" in badge_text or "ad" in badge_text:
            continue

    title_tag = item.select_one(".s-item__title")
    price_tag = item.select_one(".s-item__price")
    condition_tag = item.select_one(".SECONDARY_INFO")
    link_tag = item.select_one("a.s-item__link")

    if not title_tag or not price_tag or not link_tag:
        continue

    title = title_tag.get_text(strip=True)
    price = price_tag.get_text(strip=True)
    condition = condition_tag.get_text(strip=True) if condition_tag else ""
    url = link_tag.get("href")

    results.append((title, price, condition, url))

print("\nFirst 5 results:")
for title, price, condition, url in results[:5]:
    print(f"{title} | {price} | {condition} | {url}")

# Save CSV next to this script
base_dir = os.path.dirname(os.path.abspath(__file__))
csv_filename = os.path.join(base_dir, "ebay_results.csv")
print(f"\nAbout to save CSV to: {csv_filename}")

with open(csv_filename, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Title", "Price", "Condition", "URL"])
    writer.writerows(results)

print(f"Saved {len(results)} results to {csv_filename}")