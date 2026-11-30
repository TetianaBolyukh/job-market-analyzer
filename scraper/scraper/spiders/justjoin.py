import re
import scrapy
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from scraper.items import JobItem
import time

URL = "https://justjoin.it/job-offers/all-locations/data"


class JustjoinSpider(scrapy.Spider):
    name = "justjoin"
    allowed_domains = ["justjoin.it"]
    handle_httpstatus_list = [404]

    custom_settings = {
        'ROBOTSTXT_OBEY': False,
        'DOWNLOAD_DELAY': 2,
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.set_window_size(1920, 1080)

    def start_requests(self):
        yield scrapy.Request(url=URL, callback=self.parse)

    def parse(self, response):
        self.driver.get(URL)
        time.sleep(6)

        jobs_collected = {}
        last_count = 0
        no_new_count = 0
        current_position = 0
        scroll_step = 300

        keywords = [
            "data analyst", "analityk", "analityczka",
            "business intelligence", "bi developer",
            "data scientist", "analytics",
            "data engineer", "business analyst", "data"
        ]
        cities_map = {
            "warszawa": "Warszawa",
            "krakow": "Kraków",
            "wroclaw": "Wrocław",
            "gdansk": "Gdańsk",
            "poznan": "Poznań",
            "lodz": "Łódź",
            "katowice": "Katowice",
        }

        while no_new_count < 5:
            current_position += scroll_step
            self.driver.execute_script(f"window.scrollTo(0, {current_position});")
            time.sleep(1.5)

            job_cards = self.driver.find_elements(By.CSS_SELECTOR, "a.offer-card")

            for card in job_cards:
                try:
                    link = card.get_attribute("href") or ""
                    if not link or link in jobs_collected:
                        continue

                    # ZMIANA: treść karty jest w elemencie nadrzędnym
                    container = card.find_element(By.XPATH, "..")

                    try:
                        title = container.find_element(By.TAG_NAME, "h3").text.strip()
                    except Exception:
                        continue

                    if not any(kw in title.lower() for kw in keywords):
                        continue

                    # ZMIANA: zarobki szukamy w tekście karty (regex)
                    text = container.text.replace("\xa0", " ")
                    match = re.search(
                        r"(\d[\d ]*\d)\s*-\s*(\d[\d ]*\d)\s*(PLN/\w+)", text
                    )
                    if not match:
                        continue
                    salary = f"{match.group(1)} - {match.group(2)} {match.group(3)}"

                    city = "Remote" if "remote" in link.lower() else "N/A"
                    for key, value in cities_map.items():
                        if key in link.lower():
                            city = value
                            break

                    jobs_collected[link] = True

                    yield JobItem(
                        title=title,
                        city=city,
                        salary_raw=salary,
                        url=link,
                        source="justjoin.it"
                    )

                except Exception:
                    continue

            current_count = len(jobs_collected)
            new_found = current_count - last_count

            if new_found == 0:
                no_new_count += 1
            else:
                no_new_count = 0
                last_count = current_count

            if current_count >= 200:
                break

    def closed(self, reason):
        self.driver.quit()