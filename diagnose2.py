import time
from selenium import webdriver
from selenium.webdriver.common.by import By
keywords = ["data analyst", "analityk", "analityczka", "business intelligence",
            "bi developer", "data scientist", "analytics", "data engineer",
            "business analyst", "data"]
d = webdriver.Chrome()
d.set_window_size(1920, 1080)
d.get("https://justjoin.it/job-offers/all-locations/data")
time.sleep(8)
d.execute_script("window.scrollTo(0, 600);")
time.sleep(3)

cards = d.find_elements(By.CSS_SELECTOR, "a.offer-card")
print("Kart:", len(cards))
no_title = no_keyword = no_salary = ok = 0

for i, card in enumerate(cards):
    link = card.get_attribute("href") or ""
    try:
        title = card.find_element(By.TAG_NAME, "h3").text.strip()
    except Exception:
        no_title += 1
        continue
    if not any(k in title.lower() for k in keywords):
        no_keyword += 1
        continue
    salary = None
    for s in card.find_elements(By.TAG_NAME, "span"):
        t = s.text.strip()
        if "PLN" in t and len(t) > 3:
            salary = t
            break
   if not salary:
        no_salary += 1
        if no_salary <= 3:
            print("BEZ ZAROBKOW:", title, "|", link)
            print("  tekst karty:", repr(card.text[:200]))
        continue
    ok += 1
   if ok <= 3:
        print("OK:", title, "|", salary, "|", link)

print("Bez tytulu:", no_title)
print("Odrzucone przez slowa kluczowe:", no_keyword)
print("Odrzucone, brak zarobkow:", no_salary)
print("Przeszlo:", ok)
d.quit()
