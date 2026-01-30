from selenium import webdriver

# This should open a Chrome window and go to eBay
driver = webdriver.Chrome()  # Selenium will download the driver automatically
driver.get("https://www.ebay.com")

input("Press Enter to close the browser...")
driver.quit()