from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CatalogPage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(
            driver, 8, ignored_exceptions=(StaleElementReferenceException,)
        )

    def open(self):
        self.driver.get(self.base_url)
        self.wait.until(
            lambda driver: "Loading catalog..." not in
            driver.find_element(By.ID, "book-table-body").text
        )

    def add_book(self, title, isbn, author, copies):
        fields = {
            "title-input": title,
            "isbn-input": isbn,
            "author-input": author,
            "copies-input": str(copies),
        }

        for field_id, value in fields.items():
            field = self.driver.find_element(By.ID, field_id)
            field.clear()
            field.send_keys(value)

        self.driver.find_element(By.ID, "add-btn").click()

    def borrow_book(self, isbn):
        button = self.wait.until(
            EC.element_to_be_clickable((By.ID, f"borrow-{isbn}"))
        )
        button.click()

    def book_row_text(self, isbn):
        row = self.wait.until(
            EC.presence_of_element_located((By.ID, f"row-{isbn}"))
        )
        return row.text

    def get_available_copies_display(self, isbn):
        row = self.wait.until(
            EC.presence_of_element_located((By.ID, f"row-{isbn}"))
        )
        return row.find_element(By.CLASS_NAME, "available-copies").text

    def wait_for_available_copies(self, isbn, expected):
        self.wait.until(
            lambda driver: self.get_available_copies_display(isbn) == str(expected)
        )
        return self.get_available_copies_display(isbn)

    def message_text(self):
        message = self.wait.until(
            EC.visibility_of_element_located((By.ID, "message"))
        )
        return message.text

    def wait_for_message_contains(self, expected):
        self.wait.until(
            lambda driver: expected.lower() in
            driver.find_element(By.ID, "message").text.lower()
        )
        return self.message_text()

    def set_member_id(self, member_id):
        field = self.driver.find_element(By.ID, "member-id-input")
        field.clear()
        field.send_keys(str(member_id))
