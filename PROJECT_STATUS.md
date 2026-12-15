# TestPilotAI - Project Status

## Project Goal

A practical website inspection and automated testing platform built with FastAPI, Playwright and pytest.

## Implemented Features

### Website and browser inspection
- FastAPI home, health-check and website scan endpoints.
- Playwright Chromium navigation, page title and HTTP status extraction.
- Unique scan IDs and full-page screenshots.
- Browser console errors and JavaScript page errors.
- Structured extraction of buttons, links, inputs, textareas and selects.
- Element attributes, visible text, visibility and enabled-state information.

### Security
- HTTP/HTTPS scheme enforcement and URL credential rejection.
- Localhost, local-domain, private and reserved IP rejection.
- DNS resolution checks reject private, reserved or mixed public/private answers.
- Browser request guard validates HTTP(S) navigations and resource requests.
- Link checker validates each redirect destination before requesting it.
- Browser-local about:, blob: and data: resources remain supported.

### Link inspection
- Checks unique HTTP(S) links and resolves relative URLs.
- Reports HTTP failures and request errors.
- Manually follows redirects with per-hop validation and a redirect limit.
- Ignores mailto:, tel:, javascript:, data:, blob: and fragment-only links.
- Default cap: 30 unique links; 3-second timeout per request.

### Accessibility, forms and SEO
- Detects images missing an alt attribute and reports empty alt attributes separately because they may be intentional for decorative images.
- Extracts forms and their input, textarea, select and button fields.
- Captures field labels, types, names, placeholders, required and disabled states.
- Checks page title, title length, meta description, description length, HTML language and viewport metadata.
- Dashboard displays link, image accessibility, form and SEO findings.

### Developer experience
- Python dependency manifest in requirements.txt.
- GitHub Actions workflow compiles the project and runs pytest on pushes and pull requests.
- README includes Windows setup, run, API and test instructions.

## Architecture

- app/main.py: FastAPI endpoints and dashboard route.
- app/security.py: URL and DNS address validation.
- app/automation.py: Playwright website inspection orchestration.
- app/link_checker.py: Safe HTTP(S) link checks.
- app/quality_checks.py: Image accessibility, form and SEO metadata checks.
- app/dashboard.html: Existing dashboard and scan result presentation.
- tests/: API, security, automation, link-checker and quality-check tests.
- reports/: Generated screenshots.

## Known Limitations

- DNS checks reduce SSRF risk, but DNS time-of-check/time-of-use races can remain. Production deployments should additionally restrict outbound network access at the OS, container or network layer.
- Link checking is sequential and capped at 30 unique links by default. Some sites block automated requests or require authentication.
- SEO checks are basic technical guidance, not a complete search-engine ranking audit.
- Missing alt text is a review finding; decorative images may intentionally use an empty alt attribute.
- Form inspection is read-only; forms are never submitted.
- Browser timeout, concurrent scan handling, scan history and production deployment hardening remain future work.
- Existing Starlette/httpx TestClient deprecation warning may remain depending on installed versions.

## Current Validation State

- Previous local milestone: user reported 18 tests passed after broken-link detection.
- New accessibility/form/SEO tests have been added in this branch and must be run locally before merge.
- GitHub Actions workflow has been added; its run result must be checked after pushing the branch.

## Remaining MVP Work

1. Verify the new combined inspection milestone locally and merge it.
2. Finalize README and dependency setup instructions.
3. Add end-to-end tests using local HTML fixtures.
4. Improve report presentation and add downloadable HTML report if time permits.
5. Perform final clean setup, dashboard scan and documentation review.

## Technical Decisions

- Python 3.12, FastAPI, Playwright synchronous API and pytest.
- Free and open-source dependencies.
- Preserve existing API response fields and dashboard behavior.
- Avoid unnecessary framework migrations or paid services.

## Repository Workflow

- main contains DNS-aware SSRF protection and broken-link detection.
- Current development branch: milestone/accessibility-forms-seo.
- Merge this milestone only after local tests pass.

## Exact Handover Checkpoint (15 December 2026)

- Repository: https://github.com/Tej23-jan/TestPilotAI
- Current local/user branch confirmed: `milestone/accessibility-forms-seo`
- The user confirmed this branch is checked out and up to date with origin.
- Current feature branch commit: `9e815af3380bb236b93dbc6da0735d60451a3a0a`
- Pull request: https://github.com/Tej23-jan/TestPilotAI/pull/3
- PR #3 is open and GitHub reports it mergeable.
- Local validation of this branch is NOT YET CONFIRMED. The user must run:
  `python -m compileall app tests`
  `python -m pytest -v`
- Do not merge PR #3 until local test output is reviewed and CI has completed successfully.
- After successful tests and merge, update the user's local main branch with `git switch main` then `git pull origin main`.
- The next development phase should prioritize MVP completion, not adding many optional features: verify the dashboard end-to-end, produce a useful HTML/JSON report, add only necessary end-to-end tests, resolve bugs, and finalize documentation.
- Preserve the existing dashboard and API functionality. Do not rewrite the project or introduce paid services.
- User is a beginner and prefers exact Windows PowerShell commands and direct GitHub-based code inspection rather than asking them to paste source files.

### New-chat continuation instruction

When continuing this project in a new ChatGPT conversation, first inspect this file and the latest GitHub state (branches, PR #3, CI run). Treat the above checkpoint as the starting point, verify whether the user has since run tests or merged changes, and continue from the first unfinished task. Do not assume local tests passed.
