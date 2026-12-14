import time
from selenium import webdriver
from selenium.webdriver.common.by import By

d = webdriver.Chrome()
d.set_window_size(1920, 1080)
d.get("https://justjoin.it/job-offers/all-locations/data")
time.sleep(8)
d.execute_script("window.scrollTo(0, 600);")
time.sleep(3)

cards = d.find_elements(By.CSS_SELECTOR, "a.offer-card")
card = cards[0]
print("CARD HREF:", card.get_attribute("href"))
print("CARD TEXT:", repr(card.text[:200]))
print("CARD HTML:", card.get_attribute("outerHTML")[:800])

parent = card.find_element(By.XPATH, "..")
print("PARENT TEXT:", repr(parent.text[:300]))
print("PARENT HTML:", parent.get_attribute("outerHTML")[:2500])

h3s = d.find_elements(By.TAG_NAME, "h3")
for h in h3s[:3]:
    anchors = h.find_elements(By.XPATH, "ancestor::a")
    print("H3:", h.text, "| inside <a>:", [a.get_attribute("href") for a in anchors])

d.quit()