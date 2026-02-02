import os
import duckdb
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

BASE_URL = "https://www.google.com/finance/quote/{}:ETR"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "dax.duckdb")


# DB HELPERS
def get_tickers():
    """Return FULL tickers as stored in DB (e.g. SAP.DE)"""
    con = duckdb.connect(DB_PATH)
    tickers = con.execute("SELECT ticker FROM dax").fetchall()
    con.close()
    return [t[0] for t in tickers]


def store_finance(data):
    con = duckdb.connect(DB_PATH)

    con.execute("""
        CREATE TABLE IF NOT EXISTS finance (
            ticker TEXT,
            current_price REAL,
            market_cap_billions REAL,
            about TEXT
        )
    """)

    con.execute("DELETE FROM finance")
    con.executemany(
        "INSERT INTO finance VALUES (?, ?, ?, ?)",
        data
    )

    con.close()


# SELENIUM SETUP
def create_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    chrome_options.add_experimental_option(
        "excludeSwitches", ["enable-automation"]
    )
    chrome_options.add_experimental_option(
        "useAutomationExtension", False
    )
    chrome_options.add_argument(
        "--disable-blink-features=AutomationControlled"
    )

    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )

    return driver


def accept_cookies(driver):
    try:
        wait = WebDriverWait(driver, 5)

        try:
            reject = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(., 'Reject all')]")
                )
            )
            reject.click()
        except TimeoutException:
            accept = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(., 'Accept all')]")
                )
            )
            accept.click()

        time.sleep(2)
    except TimeoutException:
        pass


# SCRAPING
def scrape_finance_data(driver, full_ticker):
    """
    full_ticker -> SAP.DE
    Google URL   -> SAP:ETR
    Stored       -> SAP.DE
    """
    symbol = full_ticker.split(".")[0]

    # Hardcoded IF for just one specific case (QIA.DE)
    if full_ticker == "QIA.DE":
        url = "https://www.google.com/finance/quote/QIA:FRA"
    else:
        url = BASE_URL.format(symbol)

    try:
        driver.get(url)
        accept_cookies(driver)

        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "gyFHrc")))
        time.sleep(3)

        # PRICE
        price = None
        try:
            price_el = driver.find_element(By.CSS_SELECTOR, "div.YMlKec.fxKbKc")
            price_text = (
                price_el.text
                .replace("€", "")
                .replace("$", "")
                .replace(",", ".")
                .replace("\u00a0", "")
                .strip()
            )
            price = float(price_text)
        except (NoSuchElementException, ValueError):
            pass

        # MARKET CAP (BILLIONS)
        market_cap = None
        stats = driver.find_elements(By.CLASS_NAME, "gyFHrc")

        for block in stats:
            try:
                label = block.find_element(By.CLASS_NAME, "mfs7Fc").text.upper()
                if "MARKET CAP" in label or "CAP. BURSÁTIL" in label:
                    value = block.find_element(By.CLASS_NAME, "P6K39c").text
                    value = value.replace(",", ".").replace("\u00a0", " ")

                    match = re.search(r"([\d.]+)\s*([KMBT]|MIL\s*M)?", value, re.I)
                    if match:
                        num = float(match.group(1))
                        unit = (match.group(2) or "").upper()

                        if "T" in unit:
                            market_cap = num * 1000
                        elif "B" in unit or "MIL M" in unit:
                            market_cap = num
                        elif "M" in unit:
                            market_cap = num / 1000
                        elif "K" in unit:
                            market_cap = num / 1_000_000
                        else:
                            market_cap = num
                    break
            except (NoSuchElementException, ValueError):
                continue

        # ABOUT
        about = None
        try:
            about = driver.find_element(By.CLASS_NAME, "bLLb2d").text.strip()
        except NoSuchElementException:
            try:
                about = driver.find_element(By.CLASS_NAME, "H8Ch1").text.strip()
            except NoSuchElementException:
                pass

        return full_ticker, price, market_cap, about

    except TimeoutException:
        return None


# MAIN
if __name__ == "__main__":
    driver = create_driver()

    try:
        tickers = get_tickers()
        results = []

        print(f"\nScraping {len(tickers)} tickers...\n")

        for i, ticker in enumerate(tickers, 1):
            print(f"[{i}/{len(tickers)}] {ticker}", end=" -> ", flush=True)

            row = scrape_finance_data(driver, ticker)

            if row:
                results.append(row)
                price = f"€{row[1]:.2f}" if row[1] else "N/A"
                cap = f"{row[2]:.2f}B" if row[2] else "N/A"
                about = "OK" if row[3] else "N/A"
                print(f"Price {price}, Cap {cap}, About {about}")
            else:
                print("FAILED")

            time.sleep(2)

        if results:
            store_finance(results)

            print("\n" + "=" * 60)
            print("FINANCE TABLE CREATED")
            print(f"Tickers processed: {len(results)}")
            print(f"With price:        {sum(r[1] is not None for r in results)}")
            print(f"With market cap:   {sum(r[2] is not None for r in results)}")
            print(f"With description:  {sum(r[3] is not None for r in results)}")
            print("=" * 60)
        else:
            print("No data collected")

    finally:
        driver.quit()
