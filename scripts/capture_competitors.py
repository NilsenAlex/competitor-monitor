"""Сохранить снимки публичных сайтов из data/competitors.json (нужен Chrome + Selenium)."""
import json
from pathlib import Path
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "competitors.json"
OUTPUT = ROOT / "data" / "screenshots"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1440,1100")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(25)
    try:
        for company in json.loads(SOURCES.read_text(encoding="utf-8")):
            try:
                driver.get(company["url"])
            except TimeoutException:
                driver.execute_script("window.stop();")
            safe_name = "".join(c.lower() if c.isalnum() else "_" for c in company["name"]).strip("_")
            target = OUTPUT / f"{safe_name}.png"
            driver.save_screenshot(str(target))
            print(f"Сохранён снимок: {target.relative_to(ROOT)}")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
