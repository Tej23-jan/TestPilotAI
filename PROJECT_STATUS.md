# TestPilotAI - Project Status

## Project Goal

A practical website inspection and automated testing platform built with FastAPI, Playwright and pytest.

## Completed Features

### Backend and API
- FastAPI home, health-check and website scan endpoints.
- Pydantic URL request validation.
- Existing scan response fields preserved while adding inspection results.

### Browser Automation
- Playwright Chromium integration.
- Website navigation, page title and HTTP status extraction.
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
- Browser request guard validates HTTP(S) navigations and resources.
- Link checker validates each redirect destination before requesting it.
- Browser-local about:, blob: and data: resources remain supported.

### Link Inspection
- Checks unique HTTP(S) anchor links.
- Resolves relative links against the inspected page.
- Reports broken HTTP responses and request failures.
- Follows redirects manually with per-hop URL validation and a redirect limit.
- Ignores mailto:, tel:, javascript:, data:, blob: and fragment-only links.
- Caps checks at 30 unique links per scan by default, with a 3-second per-request timeout.

### Testing
- Existing API, automation and security tests retained.
- Security regression tests passed locally: 14 tests before this link-checking milestone.
- New link-checker unit tests added; local test execution is pending.

## Current Architecture

- app/main.py: FastAPI endpoints.
- app/security.py: URL and DNS address validation.
- app/automation.py: Playwright website inspection.
- app/link_checker.py: Safe HTTP(S) link checks.
- tests/: API, security, automation and link-checker tests.
- reports/: Generated screenshots and reports.

## Known Issues and Security Limitations

- DNS checks reduce SSRF risk, but DNS time-of-check/time-of-use races can remain. Production deployments should additionally restrict outbound network access at the OS, container or network layer.
- Link checking uses sequential HTTP GET requests; the default cap is 30 unique links with a 3-second per-request timeout. Larger sites may need configurable limits or concurrent checks.
- Some websites block automated link checks or return different results to HEAD/GET clients; results should be interpreted with response context.
- Image accessibility, form extraction and metadata validation are not implemented.
- Browser timeout and failure scenarios need further testing.
- Concurrent scan handling is not implemented.
- Existing Starlette/httpx TestClient deprecation warning may remain.

## MVP Development Roadmap

### Priority 1 - Core Inspection
- Images missing alt attributes.
- Form and form-field extraction.
- Page title and metadata validation.
- Improved JavaScript and console error reporting.

### Priority 2 - Reporting and Usability
- Stable JSON inspection reports.
- HTML report generation.
- Dashboard presentation for broken links and accessibility findings.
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
- Playwright synchronous API for browser automation and HTTP requests.
- Pytest for automated testing.
- Modular backend architecture.
- Free and open-source dependencies.
- Avoid dependency upgrades unless a verified compatibility issue requires them.

## Repository Synchronization

- Current main includes the merged DNS-aware SSRF protection milestone.
- Current development branch: milestone/broken-link-detection.
- Preserve existing functionality and API response fields.
- Merge this milestone only after local tests pass.

## Current Milestone

DNS-aware URL validation and browser request filtering merged into main. Broken-link detection implemented on a separate development branch; local test execution and review are pending.
