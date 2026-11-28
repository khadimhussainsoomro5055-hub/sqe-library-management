import os
import time
import uuid

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


web_url = os.getenv("LIBRARYHUB_WEB_URL", "http://127.0.0.1:5000")
isbn = "978" + str(uuid.uuid4().int % 10_000_000_000).zfill(10)

options = Options()
if os.getenv("HEADLESS", "true").lower() not in {"0", "false", "no"}:
    options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=options)

try:
    driver.get(web_url)

    driver.find_element(By.ID, "title-input").send_keys("Wait Experiment")
    driver.find_element(By.ID, "isbn-input").send_keys(isbn)
    driver.find_element(By.ID, "author-input").send_keys("Lab Test")
    driver.find_element(By.ID, "copies-input").clear()
    driver.find_element(By.ID, "copies-input").send_keys("1")
    driver.find_element(By.ID, "add-btn").click()

    WebDriverWait(driver, 8).until(
        EC.presence_of_element_located((By.ID, f"row-{isbn}"))
    )

    driver.find_element(By.ID, f"borrow-{isbn}").click()
    time.sleep(0.2)

    copies = driver.find_element(
        By.CSS_SELECTOR, f"#row-{isbn} .available-copies"
    ).text
    print(f"Available copies after 0.2 seconds: {copies}")

    if copies != "0":
        raise SystemExit("The fixed wait finished before the borrow request.")
finally:
    driver.quit()
