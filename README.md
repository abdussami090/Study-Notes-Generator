# Study Notes Generator

A Flask web app that turns pasted study material or a text file into a compact review sheet. It helps students identify recurring terms, revisit important sentences, and practice recall with a short quiz.

The app uses rule-based, extractive text processing: it scores sentences using word frequency, selects frequent keywords, and blanks out terms in selected sentences. It does not use a language model or machine learning.

## Features

- Paste study material or upload a `.txt` file.
- Generate a summary, 5–8 key points, keywords, and five fill-in-the-blank questions with answers.
- Copy the results or download them as a text file.
- Switch between light and dark themes on desktop or mobile.
- No API key or account required.

## Tech stack

Python 3.14, Flask, HTML, CSS, and JavaScript. Gunicorn serves the app in production.

## Screenshots

Screenshots have not yet been added.

## Run locally

From the project directory, create and activate a virtual environment, install dependencies, and run Flask:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

On macOS or Linux, use `source .venv/bin/activate` in place of the PowerShell activation command. Open `http://127.0.0.1:5000/`. The built-in Flask server is for local development; production uses Gunicorn.

Run the tests with:

```sh
python -m unittest discover -s tests -v
```

## Deployment

The included `render.yaml` defines a free Render web service. Connect this repository in the Render dashboard and deploy it as a Blueprint, or create a Web Service manually with Python, branch `main`, build command `pip install -r requirements.txt`, and start command `gunicorn app:app`. The `.python-version` file selects Python 3.14. No environment variables or API keys are required. Render can automatically deploy new commits pushed to the linked branch when auto-deploy is enabled.

- Live application: not deployed yet.
- Repository: https://github.com/abdussami090/Study-Notes-Generator (pending publication).

## Known limitations

- Summaries and questions are extracted using word frequency; they can miss context or produce awkward blanks. Review the output for accuracy.
- Input must contain at least 50 words and at least five usable sentences with distinct meaningful words. Text recognition is primarily English-oriented.
- Requests are limited to 1 MiB, including JSON encoding. Files close to that limit can exceed the request limit after encoding.
- Google Fonts are loaded from an external service, with local fallback fonts if unavailable.
- Render's free service can spin down after inactivity, causing a delay on the next visit, and has usage limits. See [Render's free-instance documentation](https://render.com/docs/free).
