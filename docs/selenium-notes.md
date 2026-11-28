# Lab 13 — Selenium UI Testing

## Application setup

The browser interface is served by Flask and uses the Spring Boot API from Lab 12. The API remains the source of catalog and borrowing data.

Install the Python packages from the repository root:

```bash
python -m pip install -r requirements-lab13.txt
```

Start the API in one terminal:

```bash
cd libraryhub-api-java
mvn spring-boot:run
```

Start the web interface from the repository root in another terminal:

```bash
python -m src.webapp
```

Open `http://127.0.0.1:5000` in a browser. The API URL can be changed with the `LIBRARYHUB_API_URL` environment variable.

## Automated UI tests

Keep the API running, then run the tests from the repository root:

```bash
pytest -v tests/
```

The browser runs headless by default. To see the browser while testing, set `HEADLESS=false` before running pytest.

The test suite covers adding a book, borrowing a copy, rejecting an empty title before sending a request, and trying to borrow a book after its last copy has been taken. Each test uses a new ISBN so that it does not depend on the catalog state left by another test.

## Explicit wait experiment

The borrow endpoint has a configurable delay for this exercise. It is disabled by default. Stop the API and start it again with a one-second delay:

```bash
cd libraryhub-api-java
mvn spring-boot:run -Dspring-boot.run.arguments=--libraryhub.borrow-delay-ms=1000
```

Leave the API running and start Flask in another terminal. The Page Object waits for the catalog row and the updated available-copy count instead of assuming that the request will finish within a fixed time.

Run the borrowing journey five times:

**Windows PowerShell**

```powershell
1..5 | ForEach-Object { pytest -q tests/test_ui_journeys.py::test_borrow_book_updates_available_copies }
```

**Linux / macOS**

```bash
for run in 1 2 3 4 5; do pytest -q tests/test_ui_journeys.py::test_borrow_book_updates_available_copies; done
```

For comparison, the script in `experiments/fixed_sleep_borrow.py` waits for only 0.2 seconds after clicking Borrow. Run it five times while the API delay is enabled:

**Windows PowerShell**

```powershell
1..5 | ForEach-Object { python experiments/fixed_sleep_borrow.py }
```

**Linux / macOS**

```bash
for run in 1 2 3 4 5; do python experiments/fixed_sleep_borrow.py; done
```

Record the results from your own runs below. Do not copy expected results as if they were captured from the machine.

| Run | WebDriverWait test | Fixed 0.2-second wait |
|---|---|---|
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |

The fixed wait can finish before the server has completed the borrowing request. The explicit wait checks for the expected state and allows the browser test to continue as soon as that state appears.

After the experiment, restart the API without the delay:

```bash
mvn spring-boot:run
```

## Headless execution

Headless mode is enabled by default in `tests/conftest.py`. Run the same four journeys with:

```bash
HEADLESS=true pytest -v tests/
```

On Windows PowerShell, use:

```powershell
$env:HEADLESS = "true"
pytest -v tests/
```

The GitHub Actions workflow runs the same suite in headless mode.
