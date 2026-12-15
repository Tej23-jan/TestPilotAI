# TestPilotAI - Project Status

## Project Goal

A practical website inspection and automated testing platform built with FastAPI, Playwright and pytest.

## Completed Features

### Backend and API
- FastAPI application initialized.
- Home and health-check endpoints implemented.
- Website scan endpoint with Pydantic URL validation.
- Existing scan response structure preserved.

### Browser Automation
- Playwright Chromium integration.
- Website navigation and page title / HTTP status extraction.
- Screenshot generation and unique scan IDs.
- Browser console and JavaScript page error collection.
- Structured extraction of buttons, links, inputs, textareas and selects.
- Element attributes, text, visibility and enabled-state detection.

### Security
- HTTP and HTTPS scheme enforcement.
- URL credential rejection.
- Localhost and local-domain rejection.
- Literal private and reserved IP rejection.
- DNS resolution checks reject private, reserved or mixed public/private results.
- Browser request guard validates every HTTP(S) navigation and resource request, including redirect hops.
- Browser-local about:, blob: and data: resources remain supported.

### Testing
- Existing API, browser automation and security tests retained.
- Security tests cover public DNS, private IP literals, DNS-to-loopback, mixed DNS answers, DNS failure and malformed ports.
- Local test execution is still required after pulling this milestone branch.

## Current Architecture

- app/main.py: FastAPI endpoints.
- app/security.py: URL and DNS address validation.
- app/automation.py: Playwright website inspection and outbound request guard.
- tests/: API, security and automation tests.
- reports/: Generated screenshots and reports.

## Known Issues and Security Limitations

- DNS checks reduce SSRF risk, but a DNS time-of-check/time-of-use race can remain if a hostname changes its answer between validation and the browser's connection.
- Strong production isolation should additionally restrict outbound network access at the operating-system, container or network layer.
- TestClient deprecation warning may remain depending on installed Starlette/httpx versions.
- Broken-link detection, image accessibility, form extraction and metadata validation are not implemented.
- Browser timeout and failure scenarios need further testing.
- Concurrent scan handling is not implemented.

## MVP Development Roadmap

### Priority 1 - Core Inspection
- Broken-link detection with HTTP status and request errors.
- Images missing alt attributes.
- Form and form-field extraction.
- Page title and metadata validation.
- Improved JavaScript and console error reporting.

### Priority 2 - Reporting and Usability
- Stable JSON inspection reports.
- HTML report generation.
- Documented Swagger workflow.
- End-to-end tests using local HTML fixtures.
- README with setup, run, test and demo instructions.

### Future Development
- Automated test generation and execution.
- Element interaction engine and failure analysis.
- Scan history.
- PostgreSQL integration.
- Docker deployment.
- Optional AI-assisted analysis.
- Next.js dashboard.

## Technical Decisions

- Python 3.12.
- FastAPI backend.
- Playwright synchronous API for initial browser automation.
- Pytest for automated testing.
- Modular backend architecture.
- Free and open-source dependencies.
- Avoid dependency upgrades unless a verified compatibility issue requires them.

## Repository Synchronization

- Development branch: milestone/ssrf-protection.
- Base branch: main.
- Preserve existing functionality and API response fields.
- Merge this milestone only after local tests pass.

## Current Milestone

Advanced URL and outbound browser request validation implemented on the milestone branch. Local Windows test execution and review are pending.
