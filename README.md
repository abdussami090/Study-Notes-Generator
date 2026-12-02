# Study Notes Generator

A Flask web application that converts pasted study material or a plain-text file into a review sheet with a summary, key points, keywords, and a recall quiz. It uses deterministic, rule-based text processing rather than a language model or machine learning; no account or API key is required.

[GitHub repository](https://github.com/abdussami090/Study-Notes-Generator)

**Live demo:** No verified deployment URL is available. The repository contains Render deployment configuration; configuration alone does not establish a running deployment.

## Features

- Paste text or load a `.txt` file in the browser.
- Generate an extractive summary of up to three sentences, five to eight key points, up to ten keywords, and five fill-in-the-blank questions.
- Reveal individual quiz answers, copy the complete review sheet, or download it as a text file.
- Use responsive layouts and light/dark themes, with the theme preference stored locally in the browser.
- Receive validation messages for short, unsuitable, or oversized input.

## Technology stack

| Layer | Implementation |
| --- | --- |
| Backend | Python 3.14, Flask 3.x |
| Text processing | Python standard library: regular expressions and `collections.Counter` |
| Frontend | Jinja template, HTML, CSS, vanilla JavaScript |
| Production server | Gunicorn 23.x (Linux/macOS) |
| Deployment configuration | Render Blueprint (`render.yaml`) |
| Tests | Python `unittest`, Flask test client |

## Architecture

```text
Browser: pasted text / File.text()
    -> POST /generate with JSON {"text": "..."}
    -> Flask input validation and request-size limit
    -> sentence splitting, word counts, frequency-based ranking
    -> JSON summary, key_points, keywords, questions
    -> browser renders notes, reveals answers, copies/downloads text
```

`GET /` renders the single application page. `POST /generate` returns generated notes on success, JSON errors with HTTP 400 for invalid material, and HTTP 413 for oversized requests. The application defines no database or server-side note storage. Submitted material is sent to the Flask server for processing; theme preference is saved in browser local storage.

Sentences are scored by normalized content-word frequency with a sentence-length adjustment. The summary restores selected sentences to source order; key points stay ranked by score. Quiz generation blanks a different content word in each selected sentence where possible.

```text
app.py                 Flask routes, validation, and note generation
requirements.txt       Runtime dependency ranges
.python-version        Python version used for deployment
render.yaml            Render service and health-check configuration
templates/index.html   Application page
static/script.js       File loading, API calls, rendering, export, theme
static/style.css       Responsive styling and themes
tests/test_app.py      Backend and static-asset checks
```

## Local setup

Prerequisites: Git and Python 3.14 (the version selected by `.python-version`).

```sh
git clone https://github.com/abdussami090/Study-Notes-Generator.git
cd Study-Notes-Generator
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```sh
source .venv/bin/activate
```

Then install and launch:

```sh
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000/>. No environment variables are required. The repository currently requires GitHub access to clone because it is private. On Windows, you can use `.\.venv\Scripts\python.exe` directly if activation is unavailable. Flask's built-in server is for local development; use Gunicorn on a supported production platform.

To try generation, paste the following six-sentence sample (also used by the tests):

> Photosynthesis converts sunlight into chemical energy in green plants. Chlorophyll absorbs light inside the chloroplasts of plant cells. Plants draw water through their roots and take carbon dioxide from the air. The process produces glucose that provides energy for growth and development. Oxygen is released into the atmosphere as a useful byproduct. Sunlight drives the reactions that support life in many ecosystems.

## Screenshots

Captured from the running local application in Chrome at 1440 x 1100 on December 2, 2026.

![Study Notes Generator homepage with text input, file upload, and theme control](docs/screenshots/home.png)

## Verification

Run from the repository root with the virtual environment active:

```sh
python -m unittest discover -s tests -v
python -m pip check
python -m compileall -q app.py tests
```

Verified on December 2, 2026 with Python 3.14.7 and Flask 3.1.3: **all six tests passed**, `pip check` found no broken installed requirements, and Python compilation passed. The live local HTTP homepage also returned 200.

Tests cover the homepage and static assets, valid generation, invalid and short input, insufficient sentences, oversized requests, text processing, and disabled debug mode. There is no frontend build pipeline. Browser interactions, clipboard/download behavior, accessibility, and the production Gunicorn/Render runtime are not covered by the automated suite. Gunicorn is declared in requirements but was not installed in the existing Windows environment used for these checks.

## Deployment

The included `render.yaml` defines a Python web service with:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Health check: `/`
- Python version: 3.14, selected by `.python-version`

Connect the repository to Render and use the Blueprint configuration. Deployment requires access to this private repository. No deployment was created or verified during this repository review.

## Known limitations

- Extractive ranking can miss context or produce awkward blanks; review generated notes for accuracy.
- Input needs at least 50 recognized words and at least five usable sentences with distinct meaningful words. Recognition is primarily English-oriented and does not parse PDF, Word, or scanned documents.
- Requests are limited to 1 MiB, including JSON encoding; a file below the browser's file-size limit can still exceed the server request limit.
- Notes are not saved between page loads. There is no user account or note history.
- Google Fonts are requested externally, with fallback fonts when unavailable.
- Dependencies use version ranges rather than a lockfile, so future installations may resolve differently.
- A verified hosted demo, production-runtime verification, and automated browser tests remain outstanding.
