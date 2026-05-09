import scrapy
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from scraper.items import JobItem
import time


class JustjoinSpider(scrapy.Spider):
    name = "justjoin"
    allowed_domains = ["justjoin.it"]

    custom_settings = {
        'ROBOTSTXT_OBEY': False,
        'DOWNLOAD_DELAY': 2,
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Ініціалізуємо Selenium
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.set_window_size(1920, 1080)

    def start_requests(self):
        yield scrapy.Request(
            url="https://justjoin.it/all-locations/data",
            callback=self.parse
        )

    def parse(self, response):
        """Selenium збирає дані, Spider передає їх в Pipeline"""
        self.logger.info("Opening justjoin.it with Selenium...")
        self.driver.get("https://justjoin.it/all-locations/data")
        time.sleep(6)

        jobs_collected = {}
        last_count = 0
        no_new_count = 0
        current_position = 0
        scroll_step = 300
        scroll_count = 0

        self.logger.info("Scrolling to collect jobs...")

        while no_new_count < 5:
            current_position += scroll_step
            self.driver.execute_script(f"window.scrollTo(0, {current_position});")
            time.sleep(1.5)
            scroll_count += 1

            job_cards = self.driver.find_elements(By.CSS_SELECTOR, "a.offer-card")

            for card in job_cards:
                try:
                    link = card.get_attribute("href") or ""
                    if not link or link in jobs_collected:
                        continue

                    # Назва посади
                    try:
                        title = card.find_element(By.TAG_NAME, "h3").text.strip()
                    except:
                        continue

                    # Фільтр по ключових словах
                    keywords = [
                        "data analyst", "analityk", "analityczka",
                        "business intelligence", "bi developer",
                        "data scientist", "analytics",
                        "data engineer", "business analyst", "data"
                    ]
                    if not any(kw in title.lower() for kw in keywords):
                        continue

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

                    jobs_collected[link] = True

                    # Повертаємо JobItem (не dict!)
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

            if scroll_count % 5 == 0:
                self.logger.info(f"Scroll {scroll_count}: {current_count} jobs found")

            if new_found == 0:
                no_new_count += 1
            else:
                no_new_count = 0
                last_count = current_count

            if current_count >= 200:
                self.logger.info("Reached 200 jobs, stopping.")
                break

    def closed(self, reason):
        """Закриваємо Selenium коли spider завершує роботу"""
        self.driver.quit()
        self.logger.info("Selenium browser closed.")