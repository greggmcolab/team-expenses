# Team expenses

A small internal tool: the team logs expenses in a web page, and sees the total per category. Python standard library only, no dependencies.

## Setup

A fresh checkout needs nothing installed. Python 3.10 or later.

## Run

```bash
python3 server.py --port 8080
```

Open http://127.0.0.1:8080. Data is stored in `data/expenses.json` (gitignored); `--data PATH` changes the file.

## Validate

```bash
python3 -m compileall -q expenses.py server.py tests
python3 -m unittest discover -s tests -t .
```

## Code map

- `expenses.py`: the logic. `Store` reads and writes the JSON file and validates input; amounts are stored in cents.
- `server.py`: the HTTP server. `GET /` serves the page, `GET /api/expenses` lists expenses and totals, `POST /api/expenses` adds one.
- `static/index.html`: the page. Plain HTML and JavaScript, no build step.
- `tests/`: `unittest` tests for the logic and the server.
