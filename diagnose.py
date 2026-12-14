import time
from selenium import webdriver
from selenium.webdriver.common.by import By

d = webdriver.Chrome()
d.set_window_size(1920, 1080)
d.get("https://justjoin.it/job-offers/all-locations/data")
time.sleep(8)
d.execute_script("window.scrollTo(0, 600);")
time.sleep(3)

print("URL:", d.current_url)
print("a.offer-card:", len(d.find_elements(By.CSS_SELECTOR, "a.offer-card")))
links = d.find_elements(By.CSS_SELECTOR, "a[href*='job-offer']")
print("a[href*=job-offer]:", len(links))
print("h3:", len(d.find_elements(By.TAG_NAME, "h3")))
print("PLN w stronie:", d.page_source.count("PLN"))
if links:
    print("TEKST PIERWSZEJ KARTY:", links[0].text)
    print("HTML PIERWSZEJ KARTY:", links[0].get_attribute("outerHTML")[:1500])
d.quit()
