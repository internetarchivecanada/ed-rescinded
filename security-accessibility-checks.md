# Security and accessibility checks

**Status: passing.** All three checks passed on 2026-12-07 at commit `1df99c0c0f`. Nothing is open. Advisory items below are optional.

> The checkout had uncommitted changes when this ran, so it describes a working tree, not a commit.

| | |
|---|---|
| Explorer | https://github.com/internetarchivecanada/ed-rescinded |
| Commit | `1df99c0c0f` on `a11y-note` |
| Date | 2026-12-07 |
| Pages checked | `public/`, `public/d/20.html`, `public/d/42.html`, `public/d/7.html`, `public/search.html?q=attendance`, `public/offices.html`, `public/o/ocr.html`, `public/about.html` |
| Served from | repository root, served locally |
| Live site (headers) | https://wayback-labs.sf.archive.org/ed-rescinded/ |
| Standard | WCAG 2.2 Level AA |
| Security references | OWASP Top 10:2025 and ASVS 5.0.0 |
| Tools | axe-core 4.14.1, html5lib, ruff, bandit, pip-audit, headless Chromium |
| Reviewed by | Claude (claude-sonnet-5-5) via the explorer-checks skill |
| Skill version | 2026.11.30.1 |

## Summary

| Check | Result | Must fix | Needs review | Advisory |
|---|---|---:|---:|---:|
| Code validity | Pass | 0 | 0 | 14 |
| Code security | Pass | 0 | 0 | 1 |
| Accessibility (WCAG 2.2 AA) | Pass | 0 | 0 | 0 |

## Standards met

Checked December 7, 2026 at commit `1df99c0c0f`, on the pages listed above:

- **WCAG 2.2 Level AA**: every Level A and AA success criterion, by automated tests and a manual review of each criterion (checklists under each check below).
- **WCAG 2.1 Level AA** and **WCAG 2.0 Level AA**, which WCAG 2.2 includes. 4.1.1 Parsing, dropped from 2.2 but still in 2.0 and 2.1, is covered by the code validity check (no HTML parse errors, no duplicate ids).
- These are the web content requirements of **Section 508** (US federal; WCAG 2.0 AA) and **EN 301 549** clause 9 (WCAG 2.1 AA).
- Security was checked against the OWASP Top 10:2025 risks and ASVS 5.0.0 chapters that apply to an explorer; each finding and checklist item names its category. That is not an ASVS verification at any level.

## What a pass means

Each check combines automated tools with a review of the code and pages against a written checklist. A pass means neither found anything open on the date and commit above. The standards are met as far as those checks can establish: it is a self-assessment, not third-party certification. Automated testing finds a minority of accessibility barriers. Testing with people who use assistive technology is still worth doing, and a change to the explorer needs a re-run.

## Code validity

No open items.

## Code security

No open items.

<details><summary>Manual checklist (8 pass, 0 fail, 13 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| No secrets | pass | Scanner found none; the repository holds code, the notice data and the cover only. The Save Page Now keys live in a file on the studio, outside the repository. |
| Untrusted data is escaped | pass | Build escapes every field with html.escape (esc()); search.js escapes with esc() before inserting <mark>. |
| URLs from data are safe | pass | Links built from data are Wayback Machine addresses; build.py now refuses any other prefix. Original addresses are shown as text, not links. |
| Harvested data is validated | pass | build.py raises on a Wayback address not starting https://web.archive.org/web/ or an original address not http(s). |
| Third-party code is pinned | n/a | No third-party scripts: all JavaScript is local. |
| No mixed content | pass | Nothing loaded over http:. |
| Dependencies are pinned and maintained | pass | requirements.txt pins pymupdf and Pillow; no workflows. |
| Dependencies have no known vulnerabilities | pass | pip-audit ran with no findings; no npm or CDN code. |
| Third parties a visitor's browser contacts | pass | None: no fonts, scripts, images or analytics from other hosts. |
| What Pages publishes | n/a | Served by the studio from public/, not GitHub Pages; public/ is generated and not committed. |
| Server input is validated | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Response headers reflect no CR or LF | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Configuration is safe to serve | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Errors are handled and do not leak | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Commands built from data | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Who can write | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Fetches of submitted URLs | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Scope of writes | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Limits | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Model output is untrusted | n/a | Static site served by Caddy: no server code, uploads or AI components. |
| Models are pinned | n/a | Static site served by Caddy: no server code, uploads or AI components. |

</details>

<details><summary>Cleared on review (5)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `S-f6aaae` | String rendered as markup or code (innerHTML) | `public/assets/search.js:9` | Every interpolated value is escaped or ours: d.t, d.o and the snippet go through esc() (escapes & < > "), d.n is an integer from the build, d.h is th/<n>.jpg or empty from the build. <mark> is wrapped around matches inside already-escaped text, so no raw markup can come from data. The ?q= term is on |
| `S-30367c` | String rendered as markup or code (html) | `public/d/31.html:142` | Not a jQuery call: the text ".html (to" is part of a saved document, shown inside a <pre> after html.escape. |
| `S-5a122a` | String rendered as markup or code (html) | `public/d/31.html:144` | Same as S-30367c: saved document text inside an escaped <pre>. |
| `S-48c28f` | String rendered as markup or code (innerHTML) | `src/search.js:9` | Same source file as S-f6aaae (src/search.js is copied to public/assets/search.js). |
| `S-a817ee` | Audit url open for permitted schemes. Allowing use of file:/ or custom schemes is often unexpected. | `tools/fetch.py:16` | fetch.py opens only https://web.archive.org/web/... addresses built from the notice data in data/*.csv; no file: or custom schemes can occur. |

</details>

## Accessibility (WCAG 2.2 AA)

No open items.

<details><summary>Manual checklist (32 pass, 0 fail, 19 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| 1.1.1 Non-text content | pass | Thumbnails on lists carry alt="" next to the linked title; the large thumbnail on a document page has alt "First page of <title>"; the logo has alt "Internet Archive". |
| 1.3.1 Info and relationships | pass | One h1 per page, h2 below; lists are ol/ul; the filters are labelled controls; no data tables. |
| 1.3.2 Meaningful sequence | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 1.4.1 Use of color | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 1.4.11 Non-text contrast | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 1.4.4 Resize text / 1.4.12 Text spacing | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 1.4.10 Reflow | pass | Checked at 320 px in the browser: the long citation address was the cause; wrapping fixed it, scrollWidth equals clientWidth. |
| 1.4.3 Contrast (minimum) | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.4.4 Link purpose | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.4.6 Headings and labels | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 3.1.1 Language of page | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.1.1 Keyboard | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.1.2 No keyboard trap | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.4.1 Bypass blocks | pass | Skip link plus header, nav, main and footer landmarks. |
| 2.4.3 Focus order | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.4.7 Focus visible | pass | 3px outline on links, buttons, inputs, selects and the text box; checked by tabbing. |
| 2.4.11 Focus not obscured | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.5.8 Target size | pass | Header links have padding; list links are full-width text lines; buttons are over 40 px. |
| 1.4.13 Content on hover or focus | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.2.2 Pause, stop, hide | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 3.2.2 On input | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 3.3.2 Labels or instructions | pass | Every input has a visible label, not only a placeholder. |
| 4.1.2 Name, role, value | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 4.1.3 Status messages | pass | Filter count, search summary use role=status / aria-live=polite. |
| 1.2.2 Captions | n/a | No audio or video is played; document 33 lists a YouTube address that is shown as text only. |
| 1.2.3 / 1.2.5 Audio description | n/a | No audio or video is played; document 33 lists a YouTube address that is shown as text only. |
| 1.4.2 Audio control | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 1.3.3 Sensory characteristics | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 1.3.4 Orientation | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 1.3.5 Identify input purpose | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 1.4.5 Images of text | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.1.4 Character key shortcuts | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.2.1 Timing adjustable | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.3.1 Three flashes or below threshold | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.4.2 Page titled | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.4.5 Multiple ways | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.5.1 Pointer gestures | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.5.2 Pointer cancellation | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.5.3 Label in name | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 2.5.4 Motion actuation | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 2.5.7 Dragging movements | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 3.1.2 Language of parts | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 3.2.1 On focus | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 3.2.3 Consistent navigation | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 3.2.4 Consistent identification | pass | Reviewed on the pages checked (list, document, search, offices, office, About); no problem found. |
| 3.2.6 Consistent help | pass | Feedback email link is in the footer of every page. |
| 3.3.1 Error identification | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 3.3.3 Error suggestion | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 3.3.4 Error prevention (legal, financial, data) | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 3.3.7 Redundant entry | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |
| 3.3.8 Accessible authentication (minimum) | n/a | Not present: read-only pages with no timers, shortcuts, gestures, sign-in or error states beyond an empty search, which says so in text. |

</details>

## Advisory (15)

Optional. These items never block a pass.

| Id | Check | Item | Where | Reference | Suggestion |
|---|---|---|---|---|---|
| `V-69e6b3` | validity | Multiple imports on one line | `tools/build.py:9` |  | Split imports |
| `V-8a0502` | validity | Multiple imports on one line | `tools/build.py:176` |  | Split imports |
| `V-fab08c` | validity | Multiple imports on one line | `tools/fetch.py:3` |  | Split imports |
| `V-b28793` | validity | `os` imported but unused | `tools/fetch.py:3` |  | Remove unused import: `os` |
| `V-8d1ad1` | validity | Multiple statements on one line (colon) | `tools/fetch.py:12` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `V-ec29c5` | validity | Multiple statements on one line (semicolon) | `tools/fetch.py:17` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `V-095e71` | validity | Local variable `e` is assigned to but never used | `tools/fetch.py:18` |  | Remove assignment to unused variable `e` |
| `V-be5fcf` | validity | Multiple statements on one line (colon) | `tools/fetch.py:21` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `V-3b2c6e` | validity | Multiple imports on one line | `tools/make_cover.py:3` |  | Split imports |
| `V-5b0837` | validity | Multiple statements on one line (semicolon) | `tools/make_cover.py:8` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `V-fe2fd1` | validity | Do not assign a `lambda` expression, use a `def` | `tools/make_cover.py:10` |  | Rewrite `f` as a `def` |
| `V-aa4c22` | validity | Multiple statements on one line (semicolon) | `tools/make_cover.py:15` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `V-d84dab` | validity | Multiple statements on one line (semicolon) | `tools/make_cover.py:19` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `V-d79f33` | validity | Multiple statements on one line (semicolon) | `tools/make_cover.py:29` |  | See https://docs.astral.sh/ruff/rules/ for this rule. |
| `S-fc8873` | security | No content-security-policy header | `https://wayback-labs.sf.archive.org/ed-rescinded/` | A02:2025 · ASVS V3 | Set it; it limits the damage of any XSS that gets through; a <meta http-equiv> CSP works on static hosts. |

<!-- explorer-checks:state {"passing": true, "date": "2026-12-07", "commit": "1df99c0c0faadaa550898b2d6fa0ac9ecf00fa44", "open": [], "titles": {}} -->
