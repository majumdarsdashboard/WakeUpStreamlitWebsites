from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException
import os

# Comma-separated list of URLs via env var, or fall back to defaults
DEFAULT_URLS = [
    "https://susanta-temperature-history.streamlit.app/",
    "https://german-mortgage-comparator.streamlit.app/",
    
]
STREAMLIT_URLS = (
    os.environ.get("STREAMLIT_APP_URLS").split(",")
    if os.environ.get("STREAMLIT_APP_URLS")
    else DEFAULT_URLS
)


def wake_app(driver, url, timeout=15):
    """Visit a single Streamlit app and click the wake-up button if present."""
    wait = WebDriverWait(driver, timeout)
    try:
        driver.get(url)
        print(f"[{url}] Opened")

        try:
            button = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(),'Yes, get this app back up')]")
                )
            )
            print(f"[{url}] Wake-up button found. Clicking...")
            button.click()

            try:
                wait.until(
                    EC.invisibility_of_element_located(
                        (By.XPATH, "//button[contains(text(),'Yes, get this app back up')]")
                    )
                )
                print(f"[{url}] Button clicked and disappeared ✅ (app should be waking up)")
                return True
            except TimeoutException:
                print(f"[{url}] Button was clicked but did NOT disappear ❌ (possible failure)")
                return False

        except TimeoutException:
            print(f"[{url}] No wake-up button found. Assuming app is already awake ✅")
            return True

    except Exception as e:
        print(f"[{url}] Unexpected error: {e}")
        return False


def main():
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    results = {}
    try:
        for url in STREAMLIT_URLS:
            url = url.strip()
            if not url:
                continue
            results[url] = wake_app(driver, url)
    finally:
        driver.quit()
        print("Script finished.")

    print("\n--- Summary ---")
    failures = [url for url, ok in results.items() if not ok]
    for url, ok in results.items():
        print(f"{'✅' if ok else '❌'} {url}")

    if failures:
        exit(1)


if __name__ == "__main__":
    main()