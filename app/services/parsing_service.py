import ipaddress
import socket
from urllib.parse import urlparse
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from app.config import settings


class PageParseError(RuntimeError):
    pass


def _validate_public_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise PageParseError("Разрешены только публичные HTTP/HTTPS адреса.")
    if parsed.username or parsed.password:
        raise PageParseError("URL с логином/паролем запрещён.")
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith((".local", ".internal", ".test")):
        raise PageParseError("Локальные и внутренние адреса запрещены.")
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))}
    except socket.gaierror as exc:
        raise PageParseError("Не удалось разрешить доменное имя сайта.") from exc
    if not addresses:
        raise PageParseError("Для сайта не найден IP-адрес.")
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if not ip.is_global:
            raise PageParseError("Запрос к локальному или непубличному IP запрещён.")


def parse_page(url: str) -> dict:
    _validate_public_url(url)
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--lang=ru-RU")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36")
    driver = None
    try:
        driver = webdriver.Chrome(options=options)  # Selenium Manager locates/downloads the matching driver.
        driver.set_page_load_timeout(settings.parser_timeout)
        try:
            driver.get(url)
        except TimeoutException:
            driver.execute_script("window.stop();")
        final_url = driver.current_url
        _validate_public_url(final_url)
        title = driver.title or ""
        h1s = driver.find_elements("tag name", "h1")
        paragraphs = driver.find_elements("tag name", "p")
        body = driver.find_element("tag name", "body").text if driver.find_elements("tag name", "body") else ""
        return {
            "url": final_url,
            "title": title[:500],
            "h1": h1s[0].text[:1000] if h1s else "",
            "first_paragraph": next((p.text.strip()[:2000] for p in paragraphs if p.text.strip()), ""),
            "page_text": body[:12000],
        }
    except PageParseError:
        raise
    except WebDriverException as exc:
        raise PageParseError(f"Selenium не смог открыть страницу: {exc.msg[:500]}") from exc
    finally:
        if driver is not None:
            driver.quit()
