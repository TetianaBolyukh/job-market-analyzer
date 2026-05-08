from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time
import json

chrome_options = Options()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-blink-features=AutomationControlled')

print("Starting browser...")
driver = webdriver.Chrome(options=chrome_options)

# Збільшити вікно щоб більше карток завантажувалось
driver.set_window_size(1920, 1080)

print("Opening justjoin.it...")
driver.get("https://justjoin.it/all-locations/data")

print("Waiting for page to load...")
time.sleep(6)

jobs_collected = {}  # url -> job dict
last_count = 0
no_new_count = 0
scroll_step = 300  # Скролимо поступово, не до кінця сторінки
current_position = 0

print("Scrolling to load all jobs...")
scroll_count = 0

while no_new_count < 5:
    # Скролимо поступово
    current_position += scroll_step
    driver.execute_script(f"window.scrollTo(0, {current_position});")
    time.sleep(1.5)
    scroll_count += 1

    job_cards = driver.find_elements(By.CSS_SELECTOR, "a.offer-card")

    for card in job_cards:
        try:
            link = card.get_attribute("href") or ""
            if not link or link in jobs_collected:
                continue

            # Назва посади
            try:
                title = card.find_element(By.TAG_NAME, "h3").text.strip()
            except:
                continue  # Без назви — пропускаємо

            # Зарплата
            salary = None
            try:
                spans = card.find_elements(By.TAG_NAME, "span")
                for span in spans:
                    text = span.text.strip()
                    if "PLN" in text and len(text) > 3:
                        salary = text
                        break
            except:
                pass

            # Пропускаємо якщо немає зарплати (як ти просила)
            if not salary:
                continue

            # Місто
            city = "Remote" if "remote" in link.lower() else "N/A"
            cities_map = {
                "warszawa": "Warszawa",
                "krakow": "Kraków",
                "wroclaw": "Wrocław",
                "gdansk": "Gdańsk",
                "poznan": "Poznań",
                "lodz": "Łódź",
                "katowice": "Katowice",
            }
            for key, value in cities_map.items():
                if key in link.lower():
                    city = value
                    break

            jobs_collected[link] = {
                "title": title,
                "city": city,
                "salary": salary,
                "url": link,
                "source": "justjoin.it"
            }

        except Exception:
            continue

    current_count = len(jobs_collected)
    new_found = current_count - last_count

    if scroll_count % 5 == 0:
        print(f"Scroll {scroll_count}: {current_count} jobs total (+{new_found} new)")

    if new_found == 0:
        no_new_count += 1
    else:
        no_new_count = 0
        last_count = current_count

    if current_count >= 200:
        print("Reached 200 jobs, stopping.")
        break

jobs = list(jobs_collected.values())
print(f"\n{len(jobs)} vacancies collected!")

print("\nFirst 5 results:")
for job in jobs[:5]:
    print(f"  - {job['title']} | {job['city']} | {job['salary']}")

with open("justjoin_output.json", "w", encoding="utf-8") as f:
    json.dump(jobs, f, ensure_ascii=False, indent=2)

print("\nSaved to justjoin_output.json")
driver.quit()