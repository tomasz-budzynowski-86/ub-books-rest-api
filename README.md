# Library REST API

Simple in-memory REST API for a library, built with Node.js and Express. Data is lost on restart.

## Requirements

- Node.js 18+ (with npm)
- Python 3.9+ (automated tests only)

Dependencies are declared in `package.json` (Node) and `requirements.txt` (Python).

## Run the API

```
npm install
npm start
```

The API listens on `http://localhost:3000`. Set the `PORT` environment variable to change it.

## Endpoints

| Method | Path | Description | Success |
|---|---|---|---|
| POST | `/books` | Add a book  to library | 201 |
| GET | `/books` | List books | 200 |
| GET | `/books/:id` | List book by id| 200 |
| PUT | `/books/:id` | Update book information | 200 |
| DELETE | `/books/:id` | Remove a book from library | 204 |

Book: `{ "name": string, "author": string, "year": string, "available": non-negative integer }` plus a generated `id`.
Errors are JSON: `{ "error": "..." }`, with an extra `details` array for validation errors (400).
Status codes: 400 (validation, invalid JSON), 404 (unknown book or route), 405 (unsupported method, with an `Allow` header), 500 (unexpected error).
The request body must be a JSON object (`Content-Type: application/json`).

## Tests

**Automated (pytest)**

```
python -m venv .venv
.venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run_tests.py
```

`run_tests.py` starts the API on a free port, runs the tests and stops it. Options:

```
python run_tests.py --suite positive          # or: negative
python run_tests.py update routing            # selected files (test_update_book.py, test_routing.py)
python run_tests.py -s negative update        # combine suite and files
python run_tests.py --base-url http://localhost:3000   # use an already running API (or set API_BASE_URL)
python run_tests.py --no-report               # skip the HTML report
```

A self-contained HTML report is generated in `test_reports/YYYYMMDD_HHMM.html` (override with `--report PATH`). Plain `pytest` also works when the API is already running (`npm start`) and writes the same report (`--html=PATH` to override, `-p no:html` to disable).

**Manual** (API must be running): open `tests/manual/positive.http` and `tests/manual/negative.http` in VS Code with the REST Client extension.
