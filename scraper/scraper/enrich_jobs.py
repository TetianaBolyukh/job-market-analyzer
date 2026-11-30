import html
import json
import re
import time

import psycopg2
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

LANG_LEVEL = re.compile(r"^[ABC][12]$")


def get_tech_stack(driver):
    if not driver.find_elements(By.XPATH, "//h3[normalize-space()='Tech stack']"):
        return None
    items = driver.find_elements(
        By.XPATH, "//h3[normalize-space()='Tech stack']/following::ul[1]/div"
    )
    stack = []
    for item in items:
        name = item.find_element(By.TAG_NAME, "h4").text.strip()
        level = item.find_element(
            By.CSS_SELECTOR, "span[class*='MuiTypography-subtitle6']"
        ).text.strip()
        if LANG_LEVEL.match(level):
            continue  # Polish, English etc
        stack.append({"name": name, "level": level})
    return stack

def get_jobposting(driver):
    for s in driver.find_elements(By.CSS_SELECTOR, "script[type='application/ld+json']"):
        try:
            data = json.loads(s.get_attribute("innerHTML"))
        except ValueError:
            continue
        if isinstance(data, dict) and data.get("@type") == "JobPosting":
            return data
    return None

def get_description(driver):
    posting = get_jobposting(driver)
    if posting and posting.get("description"):
        text = re.sub(r"<[^>]+>", "\n", posting["description"])
        return re.sub(r"\n\s*\n+", "\n", html.unescape(text)).strip()
    blocks = driver.find_elements(
        By.XPATH, "//p[contains(@class,'ql-header')]/parent::div"
    )
    return blocks[0].text.strip() if blocks else None

def get_experience(driver):
    m = re.search(r'experienceLevel\\+":\{\\+"label\\+":\\+"(\w+)', driver.page_source)
    return m.group(1) if m else None


options = Options()
options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=options)

conn = psycopg2.connect(host="localhost", port=5432, database="jobmarket",
                        user="admin", password="password123")
cur = conn.cursor()
cur.execute("SELECT id, url FROM jobs WHERE enriched_at IS NULL ORDER BY created_at DESC LIMIT 5") # тест
for job_id, url in cur.fetchall():
    try:
        driver.get(url)
        time.sleep(3)
        stack = get_tech_stack(driver)
        description = get_description(driver)
        experience = get_experience(driver)
        cur.execute(
            "UPDATE jobs SET tech_stack=COALESCE(%s::jsonb, tech_stack), "
            "description=COALESCE(%s, description), "
            "experience=COALESCE(%s, experience), enriched_at=NOW() WHERE id=%s",
            (json.dumps(stack) if stack is not None else None, description, experience, job_id),
        )
        conn.commit()
        print(job_id, bool(description), experience, stack)
    except Exception as e:
        conn.rollback()
        print("Error", job_id, e)

driver.quit()
conn.close()