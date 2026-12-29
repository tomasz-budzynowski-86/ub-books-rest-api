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
| POST | `/books` | Add a book | 201 |
| GET | `/books` | List books | 200 |
| GET | `/books/:id` | Get a book | 200 |
| PUT | `/books/:id` | Update a book (partial updates allowed) | 200 |
| DELETE | `/books/:id` | Remove a book | 204 |

Book: `{ "name": string, "author": string, "year": string, "available": non-negative integer }` plus a generated `id`.
Errors return JSON `{ "error": "...", "details": [...] }` with 400 (validation, invalid JSON) or 404 (unknown book or route).

## Tests

Start the API first, then:

**Automated (pytest)**

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```

- `API_BASE_URL` selects another host/port (default `http://localhost:3000`).
- `pytest -m positive` / `pytest -m negative` run only happy-path / error-handling tests.
- An HTML report is generated in `reports/report.html`.

**Manual**: open `tests/manual/positive.http` and `tests/manual/negative.http` in VS Code with the REST Client extension.
