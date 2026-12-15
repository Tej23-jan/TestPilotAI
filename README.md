# TestPilotAI

Automated website quality inspection powered by FastAPI, Playwright and Python.

## Features
- Website title, HTTP status, screenshot and structured page-element extraction.
- Browser console and JavaScript error collection.
- Broken-link detection for up to 30 unique HTTP(S) links, with redirect-hop URL validation.
- Image accessibility checks for missing alt attributes. Empty alt attributes are reported separately because they may be intentional for decorative images.
- Form and field discovery, including labels, types, placeholders and required state. Forms are inspected, never submitted.
- Basic SEO metadata checks for title, description, HTML language and viewport.
- Existing web dashboard with downloadable JSON reports.
- DNS-aware URL validation and outbound browser request filtering to reduce SSRF risk.

## Requirements
- Python 3.10+ (developed with Python 3.12).
- Playwright-managed Chromium browser.

## Windows setup (PowerShell)
```powershell
git clone https://github.com/Tej23-jan/TestPilotAI.git
cd TestPilotAI
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

If virtual-environment activation is blocked, use its interpreter directly:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

## Run
```powershell
python -m uvicorn app.main:app --reload
```
- Dashboard: http://127.0.0.1:8000/dashboard
- Swagger API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Enter a public HTTP(S) URL in the dashboard and select **Scan Website**.

## Tests
```powershell
python -m compileall app tests
python -m pytest -v
```
Browser tests require Chromium from the Playwright install step.

## API
**POST** `/api/v1/scan`

```json
{"url": "https://example.com"}
```

The response's `data` object contains page details, extracted elements, link findings, image accessibility findings, form data, SEO metadata and browser errors.

## Structure
```text
TestPilotAI/
├── app/
│   ├── main.py
│   ├── automation.py
│   ├── security.py
│   ├── link_checker.py
│   ├── quality_checks.py
│   └── dashboard.html
├── tests/
├── reports/
├── requirements.txt
├── PROJECT_STATUS.md
└── README.md
```

## Limitations
- Link checking is sequential, limited to 30 links by default, and some websites block automated requests or require authentication.
- SEO checks are basic technical hints, not a full ranking audit.
- Missing alt text is a review finding; decorative images may intentionally use empty alt text.
- DNS validation reduces SSRF risk, but DNS rebinding/time-of-check races remain possible. Production hosting also needs outbound network restrictions.
- This MVP is intended for local development and controlled testing, not unrestricted public deployment.

## Technology
Python · FastAPI · Playwright · Chromium · pytest · HTML · CSS · JavaScript
