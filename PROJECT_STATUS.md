# TestPilotAI — Project Status

## Project Goal
A practical website inspection and automated testing platform built with FastAPI, Playwright and pytest.

## Completed and verified locally (user-reported)
- FastAPI home endpoint.
- Health endpoint.
- Website scan endpoint foundation.
- Playwright Chromium navigation and screenshot capture.
- Page title and HTTP response status extraction.
- Browser console error and JavaScript page error collection.
- Structured element extraction for buttons, links, inputs, textareas and selects.
- Element text and HTML attribute extraction.
- Basic visibility and enabled/disabled detection.
- URL validation tests: valid HTTPS, localhost rejection, private IP rejection and invalid scheme rejection.
- API and structured element detection tests passed.
- Existing Starlette/httpx TestClient deprecation warning is non-blocking; dependency changes are deferred.

## Important Repository Synchronization Note
The latest structured element detection code and its tests were provided as local changes by the developer, but the GitHub main branch inspected during this update still contains an older app/automation.py without extract_elements. Keep the local working copy as the source of truth until those changes are committed and pushed. Do not overwrite local files with the older remote versions.

## 48-Hour MVP Scope
Priority 1:
- Broken-link detection with HTTP status and request errors.
- Images missing alt attributes.
- Form and field extraction.
- Page title and metadata checks.
- Clear console and JavaScript error reporting.

Priority 2:
- Stable JSON inspection report.
- Minimal usable dashboard or documented Swagger workflow.
- End-to-end tests using local HTML fixtures.
- README with setup, run, test and demo instructions.

## Deferred
- Full AI-generated test cases.
- PostgreSQL and authentication.
- Docker/cloud deployment.
- Complex multi-agent architecture.
- Advanced dashboard features.
- Large-scale concurrent scanning.

## Architecture
- app/main.py: FastAPI routes.
- app/security.py: target URL validation.
- app/automation.py: Playwright inspection.
- app/text/text_automation.py: structured element detection test (local working copy).
- tests/: automated tests.
- reports/: generated scan artifacts.

## Technical Decisions
- Python 3.12.
- FastAPI.
- Playwright synchronous API for the current MVP.
- pytest.
- Avoid dependency upgrades unless a verified compatibility issue requires them.

## Current Milestone
Core browser inspection and structured element detection are reported passing locally. The GitHub main branch must be synchronized with the local working copy.

## Next Task
Implement the remaining inspection checks in small, testable steps, beginning with broken links. Preserve existing scan response fields and security validation.
