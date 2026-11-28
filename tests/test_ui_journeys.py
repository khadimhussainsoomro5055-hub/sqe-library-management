import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def new_isbn():
    return "978" + str(uuid.uuid4().int % 10_000_000_000).zfill(10)


def new_member_id():
    return uuid.uuid4().int % 1_000_000_000 + 1


def test_add_book_and_find_it_in_catalog(catalog_page):
    isbn = new_isbn()

    catalog_page.add_book("The Pragmatic Programmer", isbn, "David Thomas", 3)

    row = catalog_page.book_row_text(isbn)
    assert "The Pragmatic Programmer" in row
    assert isbn in row
    assert catalog_page.get_available_copies_display(isbn) == "3"


def test_borrow_book_updates_available_copies(catalog_page):
    isbn = new_isbn()
    catalog_page.set_member_id(new_member_id())
    catalog_page.add_book("Clean Code", isbn, "Robert C. Martin", 2)
    assert catalog_page.get_available_copies_display(isbn) == "2"

    catalog_page.borrow_book(isbn)

    assert catalog_page.wait_for_available_copies(isbn, 1) == "1"
    assert "borrowed successfully" in catalog_page.wait_for_message_contains("borrowed successfully").lower()


def test_empty_title_shows_validation_without_calling_api(catalog_page, driver):
    driver.execute_script(
        """
        window.__apiCalls = [];
        const originalFetch = window.fetch.bind(window);
        window.fetch = (...args) => {
            window.__apiCalls.push(args[0]);
            return originalFetch(...args);
        };
        """
    )

    driver.find_element(By.ID, "isbn-input").send_keys(new_isbn())
    driver.find_element(By.ID, "author-input").send_keys("A. Writer")
    driver.find_element(By.ID, "copies-input").clear()
    driver.find_element(By.ID, "copies-input").send_keys("1")
    driver.find_element(By.ID, "add-btn").click()

    message = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.ID, "message"))
    )
    assert "title" in message.text.lower()
    assert driver.execute_script("return window.__apiCalls") == []


def test_borrowing_last_copy_twice_shows_error(catalog_page):
    isbn = new_isbn()
    catalog_page.set_member_id(new_member_id())
    catalog_page.add_book("Refactoring", isbn, "Martin Fowler", 1)

    catalog_page.borrow_book(isbn)
    assert catalog_page.wait_for_available_copies(isbn, 0) == "0"

    catalog_page.borrow_book(isbn)

    assert "no copies available" in catalog_page.wait_for_message_contains("no copies available").lower()
    assert catalog_page.get_available_copies_display(isbn) == "0"
