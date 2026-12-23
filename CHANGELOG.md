# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Plugin metadata:** `plugins/scrapingbee-cli/` now ships its own `README.md` and `LICENSE`, and the plugin manifest declares `license`, `homepage` and `repository`, as plugin directories require.
- **GitHub Copilot CLI manifest:** `plugins/scrapingbee-cli/plugin.json` in the Agent Plugins format, which Copilot CLI and the awesome-copilot marketplace require at the plugin root.
- **Kiro power:** `plugins/scrapingbee-kiro/` (Agent Plugins `plugin.json` + `mcp.json` that connects the ScrapingBee MCP server, README, synced skills) for the Kiro Powers marketplace.
- **Antigravity plugin:** `plugins/scrapingbee-antigravity/` bundles the ScrapingBee MCP server through `mcp_config.json`, with the API key declared as a plugin variable that Antigravity asks for on enable, plus the synced skills. The `scrapingbee-cli` and `scrapingbee-kiro` folders carry label-only Antigravity manifests so a repository-wide install names them clearly. Plugin READMEs gain a "Support and privacy" section and the marketplace contact is now contact@scrapingbee.com.
- **Security policy:** `SECURITY.md` (repo root and `plugins/scrapingbee-cli/`) with how to report a vulnerability; `plugins/scrapingbee-cli/.codexignore` keeps local files out of the Codex bundle.
- **Cursor and ChatGPT / Codex manifests:** the same plugin folder now carries `.cursor-plugin/plugin.json` (with a `SCRAPINGBEE_API_KEY` variable and `mcp.json` that connects the ScrapingBee MCP server) and `.codex-plugin/plugin.json`, plus logo assets, so one folder can be submitted to each marketplace.

### Changed

- **`walmart-search --fulfillment-type`:** documents the new `delivery` value, and that `in_store` needs `--store-id` and `delivery` needs `--delivery-zip`.
- **Cursor plugin moved to `plugins/scrapingbee-cursor/`** (manifest, `mcp.json`, skills), with a root `.cursor-plugin/marketplace.json`. The Claude plugin manifest gains the directory listing fields (icon, documentation, support, privacy, terms).
- **GitHub Actions pinned to commit SHAs** in `ci.yml` and `publish.yml` (same versions as before: checkout v4.4.0, setup-python v5.6.0, pypi-publish v1.14.3).

### Fixed

- **Skill install path:** the skill now tells agents that `uv tool install` places `scrapingbee` in `~/.local/bin` and how to run it when that directory is not on `PATH`, instead of giving up on the CLI.
- **Sandbox network allowlists:** documented what a "Temporary failure in name resolution" from the CLI means in a locked-down sandbox and that the MCP connector is the way around it.

## [1.6.0] - 2026-09-11

### Added

- **Auto-Mode on `scrape` (`--mode auto`)** — the API picks the cheapest scraping config that succeeds (tries cheap → expensive, stops at the first success) and charges only for the winning config (0 credits if all fail). GET only. Forwarded to the API as `mode=auto` when set, omitted otherwise. Cannot be combined with `--render-js`, `--premium-proxy`, `--stealth-proxy`, or `--transparent-status-code` (Auto-Mode selects these itself) — the CLI rejects such combinations before making a request.
- **`--max-cost` on `scrape`** — cap the credits a request may cost (integer ≥ 1). Requires `--mode auto`; omit for an uncapped budget. Forwarded to the API as `max_cost` when set, omitted otherwise.
- The verbose output (`-v`) now surfaces the `Spb-auto-cost` response header as `Auto Credit Cost` (the credits actually charged for the winning Auto-Mode config), alongside the existing `Credit Cost`.
- **`youtube-subtitles` command** — fetch video captions/transcripts from the YouTube Subtitles API (5 credits per request). Accepts a video ID or full YouTube URL, `--language` (ISO code) and `--subtitle-origin` (`auto-generated` / `uploader-provided`), and supports batch via `--input-file` like the other YouTube commands.
- **`--pages` on `google`** — fetch up to 10 consecutive result pages starting at `--page` in a single combined response (3 or fewer recommended). Cost is flat per request — 10 credits light / 15 rendered — regardless of page count.
- **`--search-type ads` on `google`** — classic-result structure optimized for paid-ad visibility.
- **`--nb-results` on `google`** — requested number of results per page. Undocumented API parameter, verified accepted by the API (Google may return more or fewer results than requested).
- **`--autoselect-variant` on `amazon-product`** — auto-select the default/most-popular product variant, matching the existing `amazon-search` flag. Undocumented API parameter, verified accepted by the API.

### Changed

- **Header-based authorization** — all API requests now authenticate via the `Authorization: Bearer` header instead of the deprecated `api_key` query parameter, so the key no longer appears in request URLs (or anything that logs them). `crawl` is the one exception: its Scrapy middleware (`scrapy-scrapingbee`) still builds `api_key` URLs and will migrate separately.

### Fixed

- **Discovery crawls saved zero pages when the site was smaller than `--max-pages`** — Scrapy 2.13 removed the `spider` argument of `ExecutionEngine.crawl()` (deprecated since 2.10), so a discovery-phase crawl (`--return-page-text`, `--extract-rules`, `--ai-query`, screenshot without `--json-response`) whose save queue never reached the `--max-pages` cap (site smaller than the cap, or no cap) raised `TypeError` on every queued save; the error handler logged and continued, so the crawl "succeeded" with nothing saved. Crawls that hit the cap dispatched saves through a different path and were unaffected — which is why this went unnoticed. Save dispatch now uses the current Scrapy call signature, and a contract test fails CI loudly if a future Scrapy changes it again.
- **Crawl discovery prompt suggested a flag that doesn't exist** — the double-credit warning told users to pass `--yes`; the actual flag is `--confirm yes`.
- **`-H` headers were silently dropped on POST/PUT** — custom headers are now `Spb-`-prefixed on every method (idempotently), which is the only form the API forwards to the target. Previously the prefix was only added on GET, so POST/PUT headers never reached the target — and a user `Authorization` header could clobber the CLI's own API authentication. Already-prefixed headers are passed through unchanged, so `-H "Spb-X: 1"` no longer double-prefixes.
- **Empty subtitles warned about** — `youtube-subtitles` with a `--language`/`--subtitle-origin` that matches nothing returns HTTP 200 with an empty `subtitles` object (not 404) and still charges 5 credits; the CLI now prints a warning instead of silent empty JSON.

## [1.5.1] - 2026-07-20

### Fixed

- **Session defaults silently skipped on incompatible commands** — incompatible `:set` options now warn instead of being ignored with no feedback.
- **REPL scrollback stuck below long wrapped lines** — PgUp/Ctrl+Home could not reach content above a long wrapped line; scroll caps now use visual rows. Blanked cells after window occlusion are healed via auto-repaint, focus-in, and Ctrl+L.
- **Path failures after API work** — `--output-file`/`--output-dir`/`--input-file` now expand `~`, create missing parent dirs, and check overwrite/input existence before any scrape or batch call.
- **REPL drag-copy dropped the last character** — selecting a path like `screenshot.png` copied `screenshot.pn` because mouse endpoints are inclusive while selection slicing is exclusive. Drag endpoints are now converted to half-open bounds so the character under the cursor is included.
- **Relative paths not fully linkified in REPL** — `Saved to abc/screenshot.png` and bare filenames were not underlined/clickable. Relative-path detection and path resolution now cover those forms, and user-facing `Saved to` / Output lines print absolute paths via `display_path()`.
- **Binary/screenshot output dumped into REPL scrollback** — PNG and other binary payloads without an early NUL were treated as text and printed as mojibake. Binary responses are now detected via magic bytes, cached to `last-output`, and summarised instead of shown inline.

## [1.5.0] - 2026-07-08

### Added

- **Interactive REPL** — running `scrapingbee` with no command opens an interactive shell: a live status toolbar (available credits, concurrency, elapsed time), `:`-commands (`:help`; `:set`/`:show`/`:unset`/`:reset` for session option defaults; `:list`; `:view` to page the last output; `:clear`; `:q`), and any CLI command run inline with completion and history. `--keep-bg` keeps your terminal's own background/theme colours.
- **Scrollback drag-to-copy (REPL)** — click and drag across scrollback output to select it; releasing copies the selection to the clipboard (`pbcopy` / `clip` / `wl-copy` / `xclip` / `xsel`). Plain clicks still open file paths. Pass **`--no-drag-copy`** to disable that and use the Scroll/Select mouse-mode toggle (Shift+Tab) instead — a fallback for terminals where drag-copy misbehaves.
- **Cross-platform CI** — the test suite now runs on Linux, macOS, and Windows across Python 3.10–3.13.

### Changed

- **Boolean options validate at parse time** — `--render-js`, `--screenshot`, `--premium-proxy`, `--json-response`, and every other true/false option now reject a missing or non-boolean value (e.g. `--render-js --output-file x`, or a typo like `treu`) with a clear *"Invalid boolean … Use true/false, 1/0, or yes/no"* instead of the misleading *"unexpected extra argument"*. `--help` shows these as `TRUE|FALSE`. Accepted values are unchanged.

### Fixed

- **Onboarding `:q` trap (REPL)** — at the first-run "API key:" prompt, `:q`/`quit`/`exit` now quit as advertised instead of being validated as an API key.
- **Validation order** — `google`, `fast-search`, `chatgpt`, `amazon-*`, `youtube-*`, and `walmart-*` now report a missing required argument before "API key not set", matching `scrape`.
- **`schedule`/`unsafe` subcommand-style typos** — `schedule list` / `unsafe status` (and similar) now show a "did you mean `--list` / `--audit` / …" hint instead of a confusing error.
- **`schedule` on Windows** — `schedule --every …` / `--stop …` now fail with a clean "scheduling requires cron (macOS/Linux)" message instead of a raw `FileNotFoundError` when `crontab` is absent.
- **Crawl reported false success when `--save-pattern` matched nothing** — a crawl whose `--save-pattern` matched no page printed `Saved to <dir>` and exited 0 while creating no output directory, `manifest.json`, or `.batch_meta.json`, so credits were spent on discovery with nothing to show and scripts checking for the output dir broke. The spider now always creates the directory and writes a manifest (empty when nothing matched) plus batch metadata, and the CLI reports honestly — `No pages saved to <dir> — no crawled URL matched --save-pattern '…'. Discovery still used credits.`, or `Saved to <dir> (N of up to M pages matched …)` when fewer than `--max-pages` matched.
- **Crawl saved `/index.html` and `/` as duplicates** — a site serving the same page at both `/` and `/index.html` (or `…/foo/` and `…/foo/index.html`) was crawled and saved twice — double credits and inflated manifest counts. `_normalize_url` now collapses a trailing directory-index file (`index.html` / `index.htm`) to its directory so the two forms deduplicate to a single save.
- **`crawl --resume` overwrote the previous manifest** — resuming a crawl rewrote `manifest.json` with only the new run's saves, dropping the earlier run's entries. The spider now seeds its URL→file map from the existing manifest so resume merges instead of clobbering.
- **REPL crashed at startup on Python 3.10 / 3.11** — the `asyncio.run` shim always passed `loop_factory=` (a Python 3.12+ argument), so launching `scrapingbee` raised `TypeError` immediately on 3.10/3.11. The shim now branches on the interpreter version.
- **Screenshot crawls broke on Scrapy 2.16** — Scrapy 2.16 stopped calling `start_requests()`, so screenshot / extract / AI crawls silently fell back to a raw direct fetch of the seed URL (a corrupt artifact). The spider now defines the supported `async start()` entry point, so the ScrapingBee discovery flow runs for every crawled page.

## [1.4.4] - 2026-06-22

### Added

- **`gemini` command** — send a prompt to the Gemini API (`scrapingbee gemini "your prompt"`). Returns `results_text`, `results_markdown`, `citations`, and `prompt`; pass `--add-html true` to also include `full_html`. Supports `--country-code` (ISO 3166-1) and `--tag`, plus batch mode via `--input-file`/`--output-dir`. Mirrors `chatgpt` but has no `--search` flag. **Credit:** 15 per request.
- **`--latitude`, `--longitude`, `--radius` on `google`** — geolocate the search at a specific point and limit it to a surrounding radius. `--latitude` (float, -90 to 90) and `--longitude` (float, -180 to 180) set the search origin; `--radius` (int) limits results to the area around it. Forwarded to the API as `latitude`/`longitude`/`radius` when set, omitted otherwise.

## [1.4.3] - 2026-05-28

### Added

- **`amazon-pricing` command** — fetch Amazon pricing details by ASIN via `/amazon/pricing`. Supports `--domain`, `--country`, `--zip-code`, `--language`, `--currency`, `--add-html`, `--light-request`, `--tag`, and batch mode (`--input-file` + `--output-dir`). `--device` accepts `desktop` only. **Credit:** 5–15 per request.
- **`--sort-by`, `--min-price`, `--max-price` on `google --search-type shopping`** — order Shopping results via `--sort-by relevance|reviews|price-asc|price-desc` (also accepts the underscore form `price_asc`, ...) and narrow them server-side with `--min-price`/`--max-price`. Forwarded to the API as `sort_by`/`min_price`/`max_price` when set, omitted otherwise. These apply only to `--search-type shopping`. Prices are in the marketplace's native currency (e.g. `--min-price 50 --country-code de` means €50+).

## [1.4.2] - 2026-05-25

### Added

- **`--tag` on all API-hitting commands** — `scrape`, `crawl`, `google`, `fast-search`, `amazon-product`, `amazon-search`, `walmart-search`, `walmart-product`, `youtube-search`, `youtube-metadata`, and `chatgpt` now accept `--tag VALUE` to optionally label requests - tag is included in API response headers. Forwarded to the API as `?tag=...` when set, omitted otherwise.
- **`--date-range` on `google`** — restrict results to the past hour/day/week/month/year via `--date-range past-hour|past-day|past-week|past-month|past-year` (also accepts the underscore form `past_hour`, ...). Forwarded to the API as `date_range=past_week` (snake_case).

## [1.4.1] - 2026-04-17

### Fixed

- **Crawl + extraction non-seed extension (SCR-371)** — the v1.4.0 "Crawl extension priority" fix only covered the seed URL. Discovered pages still fell through to the URL-path heuristic and were saved as `N.html` despite a JSON body, so `scrapingbee export --format csv` silently dropped every non-seed page (1-row CSVs). `_preferred_extension_from_scrape_params` now forces `"json"` for `--extract-rules`, `--ai-extract-rules`, and `--ai-query`, so every crawled page — not just the seed — is written as `N.json`. The `_url` column in exported CSVs is also populated for every row as a side effect (the manifest now records the correct `.json` path per URL).

### Changed

- **`pyproject.toml` project URLs** — added `Changelog` and `Issues` entries so PyPI surfaces direct links to CHANGELOG.md and the GitHub issue tracker alongside Homepage / Documentation / Repository.

## [1.4.0] - 2026-04-01

### Added

- **`tutorial` command** — interactive step-by-step guide to CLI features (`--chapter N`, `--reset`, `--list`, `--output-dir`).
- **`--confirm` flag for `crawl`** — pass `--confirm yes` to skip the interactive discovery-phase prompt in scripts.
- **Discovery-phase warning for `crawl`** — when `--extract-rules`, `--ai-query`, `--ai-extract-rules`, `--return-page-text`, or bare screenshot is active, crawl warns that each page will cost two requests and prompts to confirm.
- **Binary URL skip in crawl discovery** — crawl skips the HTML discovery re-request for URLs with known binary extensions (`.jpg`, `.png`, `.pdf`, `.css`, `.js`, etc.) that can never contain links.
- **`scrapingbee --scraping-config`** auto-routes to scrape command. URL is optional when using a saved config.
- **`scrapingbee --resume`** (bare) discovers incomplete batches in the current directory and shows resume commands.
- **`--extract-field` and `--fields` in batch mode** — extract-field works with individual files; `--fields` filters JSON output keys and supports dot notation across all output formats.
- **`--flatten-depth`** for export CSV to control nesting depth (default 5).
- **`--overwrite`** flag to skip file overwrite prompts.
- **Batch metadata** saved to `.batch_meta.json` for resume discovery.
- **Structured user-agent headers** (`User-Agent-Client`, `User-Agent-Environment`, `User-Agent-OS`).
- **`scripts/sync-skills.sh`** — syncs the canonical `.agents/skills/` tree to all AI platform directories.
- **`--smart-extract`** — client-side extraction with path language; auto-detects JSON, HTML, XML, CSV, Markdown, and plain text.
- **Path language** for `--smart-extract`: `.key`, `(escaped key)`, `[0]`, `[0:5]` slicing, `[0,3]` multi-index, `[keys]`/`[values]`, `...key` recursive search, `~N` context expansion, `[=filter]`/`[key=filter]` value filters, `[=/pattern/]` regex filters, `| OR`, `& AND`.
- **JSON schema mode** for `--smart-extract` — accepts the same format as `--extract-rules` for structured extraction.
- **Full path language support** in `--extract-field` and `--fields`.
- **Auto-parse JSON strings** during dot-path traversal so nested stringified JSON is traversed transparently.
- **Chainable `~N` context expansion** — works anywhere in the path and can be chained: `...text[=*$49*]~2.h3` finds a value, goes up N levels, then continues traversal.
- **`[!=pattern]` negation filter** — exclude values or dicts matching a pattern: `...div[class!=sidebar]`.
- **`[*=pattern]` glob key filter** — find dicts where any key's value matches: `...*[*=faq]`.
- **Scalar-only value matching** — filters only match strings/numbers/booleans, not dicts or lists (prevents false positives).
- **List flattening in recursive search** — `...section[id=faq]` now correctly finds individual elements, not nested lists.

### Fixed

- **`or N` falsy-value bug** — `--retries 0`, `--backoff 0`, and similar zero-value numeric options now work correctly across all commands (37 occurrences).
- **Crawl extension priority** — `--extract-rules`, `--ai-extract-rules`, and `--ai-query` now correctly produce `.json` output files instead of `.html`.
- **Back navigation at first step** — pressing ← at the first tutorial step now shows "Already at the first step." instead of silently re-running it.
- **Tutorial sort option text** — CH13-S01 (Amazon) and CH14-S01 (Walmart) `what_to_notice` text now lists the correct valid sort values.
- **Tutorial CH16-S01** now saves ChatGPT response to file with inline preview.
- **Tutorial CH02-S01 and CH03-S01** now save output to file with inline preview.
- **Output routing** — CSV and NDJSON batch output now correctly uses `--output-file`. Individual files use `--output-dir`.
- **Flag validation** — conflicting flags now produce clear errors instead of being silently ignored.
- **`TextIOWrapper` leak** in CSV stdout output no longer closes stdout.
- **File write errors** now show clean messages instead of Python tracebacks.
- **Network errors** caught globally with human-friendly messages.
- **Dropped batch results** from async exceptions now counted as failures.
- **`--update-csv`** requires CSV input file.
- **`--resume`** requires `--output-dir`.
- **Negative `--concurrency`** rejected.
- **`--every`** warns when seconds are rounded to minutes.
- **Auth** distinguishes network errors from invalid API keys.
- **Crawl project spider mode** rejects API params with a helpful error showing `ScrapingBeeRequest` usage.
- **Spider name detection** fixed when `--project` is set (dots in spider names no longer misidentified as URLs).
- **Export `--columns`** errors with available column names when no columns match.
- **"global --input-file"** wording removed from all error messages.

### Changed

- **`--output-format`** choices simplified to `csv` and `ndjson`. Default (no flag) writes individual files.
- **Crawl concurrency** defaults to 1 (with warning) when usage API fails, instead of silent 16.
- **Fast-search credit cost** corrected to 10 in all skill reference files (was incorrectly documented as 5).
- **Skill reference docs** updated: `--purchased` (YouTube), `--save-pattern` (crawl), `--flatten-depth` (export), `content_md5` (batch output manifest).
- **AI platform agent files** synced across `.agents/`, `.github/`, `.kiro/`, `.opencode/`, `plugins/`; `.github/` agent renamed from `.agent.md` to `.md`.

## [1.3.1] - 2026-03-30

### Added

- **`--scraping-config` parameter** for `scrape` and `crawl` commands. Apply a pre-saved scraping configuration by name from the ScrapingBee dashboard. Inline options override config settings.
- **`--start-page` for `walmart-search`** to paginate search results.
- **`--device` for `walmart-product`** to select device type (desktop, mobile, tablet).
- **`--purchased` filter for `youtube-search`** to filter by purchased content.
- **Parameter value flexibility.** Choice parameters now accept both hyphens and underscores interchangeably (e.g. `--sort-by price-low` and `--sort-by price_low` both work).
- **Improved internal validation.**

## [1.3.0] - 2026-03-27

### Added

- **`scrapingbee unsafe` command** for managing advanced feature status.
- **Audit logging.**

### Changed

- **`scrapingbee logout`** resets all advanced feature settings.

## [1.2.3] - 2026-03-25

### Added

- **ChatGPT `--search`, `--add-html`, `--country-code` flags:** The `chatgpt` command now supports web-enhanced responses (`--search true`), full HTML inclusion (`--add-html true`), and geolocation (`--country-code gb`). `--search false` is silently ignored (only `true` sends the param).
- **Auto-prepend `https://`:** URLs without a scheme (e.g. `example.com`) now automatically get `https://` prepended, matching curl/httpie behavior. Works for `scrape`, `crawl`, and `--from-sitemap`.
- **`--extract-field` path suggestions:** When `--extract-field` doesn't match any data, the CLI now prints a warning with all available dot-paths instead of silent empty output.
- **Exact credit costs in `--verbose`:** SERP commands (Google, Fast Search, Amazon, Walmart, YouTube, ChatGPT) now show exact credit costs based on request parameters (e.g. `Credit Cost: 10` for Google light requests) instead of estimated ranges.
- **Unit tests for all v1.2.3 changes:** 39 new unit tests in `tests/unit/test_v122_fixes.py` plus 8 new e2e tests (FX-01 through FX-08).
- **CLI documentation page:** Full docs at https://www.scrapingbee.com/documentation/cli/ — installation, authentication, all commands, parameters, pipelines, and examples.

### Fixed

- **`--allowed-domains` crawl bug:** Fixed a bug where `--allowed-domains` caused crawls to produce no output. Scrapy's built-in `OffsiteMiddleware` was reading the spider's `allowed_domains` attribute and filtering out all ScrapingBee proxy requests. Renamed to `_cli_allowed_domains` to avoid the conflict.
- **`--max-depth` with non-HTML modes:** Disabled Scrapy's built-in `DepthMiddleware` which incorrectly incremented depth on discovery re-fetches, breaking `--max-depth` when using `--ai-query`, `--return-page-markdown`, or other non-HTML output modes.
- **Misleading screenshot warning removed:** `--screenshot-full-page true` without `--screenshot` no longer prints a false "has no effect" warning — the API handles it correctly and produces a valid screenshot.
- **Fast Search credit cost:** Corrected from 5 to 10 credits in the estimated fallback.

### Changed

- **Installation recommendation:** Docs now recommend `uv tool install scrapingbee-cli` over `pip install` for isolated, globally-available installation without virtual environment management.
- **Version bumped to 1.2.3** across `pyproject.toml`, `__init__.py`, all skill files, and plugin manifests.

## [1.2.2] - 2026-03-16

### Changed

- **Plugin directory restructured:** Separated marketplace catalog from plugin content. Plugin now lives at `plugins/scrapingbee-cli/` with its own `.claude-plugin/plugin.json`, matching the Claude Code marketplace spec.
- **`marketplace.json` fixed:** Moved top-level `description` to `metadata.description`, updated plugin `source` to `./plugins/scrapingbee-cli`, removed non-spec `$schema` field.
- **`AGENTS.md` upgraded:** Now comprehensive and self-contained — covers all commands, options, pipelines, extraction, crawling, scheduling, credit costs, troubleshooting, and known limitations. Serves as the single source of truth for tools that read `AGENTS.md` (Codex CLI, Cursor, Windsurf, Amp, RooCode, Continue, and others).

### Added

- **GitHub Copilot skills:** Added `.github/skills/scrapingbee-cli/` for Copilot skill discovery.
- **OpenCode skills:** Added `.opencode/skills/scrapingbee-cli/` for OpenCode skill discovery.
- **`sync-skills.sh` updated:** Now syncs skills to `.github/skills/` and `.opencode/skills/` in addition to existing destinations.

## [1.2.1] - 2026-03-16

### Fixed

- **Marketplace plugin install:** Changed `"source": "."` to `"source": "./"` in `.claude-plugin/marketplace.json` to match Claude Code's marketplace schema validator.

## [1.2.0] - 2026-03-16

### Added

- **`--update-csv`:** Fetch fresh data and update the input CSV file in-place with the latest results. Replaces the old `--diff-dir` workflow.
- **Cron-based `schedule`:** `schedule --every INTERVAL --name NAME CMD` registers a cron job. Multiple named schedules supported. Use `--list` to view active schedules with running time, `--stop NAME` or `--stop all` to remove them. Replacing a schedule prompts for confirmation.
- **Per-command options:** Options are now per-command (shown via `scrapingbee [command] --help`) instead of global. API-specific options are grouped (Search, Filters, Locale, etc.).
- **`--output-format [files|csv|ndjson]`:** Choose batch output format — `files` (default, individual files), `csv` (single CSV), or `ndjson` (streaming JSON lines to stdout).
- **`--deduplicate`:** Normalize URLs and remove duplicates before batch processing. Also available on `export` for removing duplicate CSV rows.
- **`--sample N`:** Process only N random items from input file — useful for testing configurations cheaply.
- **`--input-column`:** CSV input support — `--input-file data.csv --input-column url` reads from a named or indexed column.
- **`--post-process`:** Pipe each batch result through a shell command (e.g. `--post-process 'jq .title'`) before saving.
- **Crawl `--include-pattern` / `--exclude-pattern`:** Regex filters for which links the crawler follows.
- **Crawl `--save-pattern`:** Only save pages matching this regex. Other pages are visited for link discovery but not saved. Useful for crawling through category pages to reach detail pages.
- **Rich batch progress:** Progress display now shows `[N/total] 50 req/s | ETA 2m 30s | Failures: 3%`.
- **Export `--flatten`:** Recursively flatten nested JSON dicts to dot-notation CSV columns. Lists of dicts are index-expanded (e.g. `buybox.0.price`).
- **Export `--columns`:** Cherry-pick CSV columns by name. Rows missing all selected columns are dropped.
- **Auth validates API key:** `scrapingbee auth` now calls the usage endpoint to verify the key before saving.
- **Logout checks schedules:** `scrapingbee logout` warns about active schedules and offers to stop them.
- **Active schedule hint:** Every command shows a one-line reminder when schedules are running.
- **Crawl resilience:** `parse()` catches errors from non-HTML responses (JSON, plain text) instead of crashing.

### Removed

- **`--diff-dir`:** Removed from batch and export. Use `--update-csv` for refreshing data instead.
- **`--auto-diff`:** Removed completely.
- **`--daemon`:** Removed from schedule. Schedule now uses cron jobs that persist across sessions.
- **Global flags:** Options are now per-command. Removed option reorder logic and `--option=value` rejection.

### Fixed

- **Crawl broken on Scrapy 2.14:** Fixed `start` → `start_requests` rename that broke the spider.
- **Crawl `--max-pages`:** Now enforced at both spider and Scrapy downloader level (`CLOSESPIDER_PAGECOUNT`). Counts actual fetched pages, not discovered URLs.
- **Crawl JSON response crash:** `_extract_hrefs_from_response` now catches `ValueError` when response is JSON instead of HTML.
- **`--robots.txt`:** Disabled `ROBOTSTXT_OBEY` since ScrapingBee handles robots.txt compliance.
- **"Batch complete" sent to stderr:** Moved back to stdout.
- **CSV export for product pages:** `_find_main_list` heuristic improved to not expand reviews/variants from single-item detail pages.
- **Integration test fixes:** Fixed hyphenated choice values (`best-match`, `this-week`), changed Amazon `--country us` to `gb`.

## [1.1.0] - 2025-03-02

### Added

- **Shell-safe YouTube duration aliases:** `--duration short` / `medium` / `long` as aliases for `"<4"` / `"4-20"` / `">20"`. Raw values still work (backward compatible).
- **Position-independent global options:** `--verbose`, `--output-file`, and all other global flags now work when placed after the subcommand (e.g. `scrapingbee google --verbose "query"`), in addition to before it.
- **Shell-safe `--extract-field` dot syntax:** `--extract-field organic_results.url` replaces the old bracket syntax (`organic_results[].url`). No shell quoting needed.

- **`AGENTS.md`:** Added project-root context file for tools that have no plugin/skill system. Read automatically by Amp, RooCode, Windsurf, Kilo Code, and OpenAI Codex CLI (the only mechanism Codex supports). Contains install, auth, all commands, global flags, pipeline recipes, credit costs, and troubleshooting — self-contained so no SKILL.md is needed.
- **Multi-tool agent compatibility:** `scraping-pipeline` agent is now placed in all major AI coding tool directories — `.gemini/agents/` (Gemini CLI), `.github/agents/` (GitHub Copilot), `.augment/agents/` (Augment Code), `.factory/droids/` (Factory AI), `.kiro/agents/` (Kiro IDE), `.opencode/agents/` (OpenCode). All use the same markdown+YAML content as `.claude/agents/` (already covers Claude Code, Cursor, Amp, RooCode, Windsurf, Augment Code). Amazon Q gets `.amazonq/cli-agents/scraping-pipeline.json` (JSON format required by that tool).
- **Multi-tool skill compatibility:** `SKILL.md` is mirrored to `.agents/skills/scrapingbee-cli/` (Amp + RooCode + OpenCode — none read `AGENTS.md` for skills) and `.kiro/skills/scrapingbee-cli/` (Kiro — uses `.kiro/steering/` for context, not `AGENTS.md`). Windsurf and Kilo Code are covered by `AGENTS.md` instead (both read it natively), so no dedicated skill directories are needed for them.
- **`.claude-plugin/marketplace.json`:** Added Claude Code plugin marketplace manifest so the `scrapingbee-cli` GitHub repo is recognized as a self-contained plugin marketplace. Enables users to install via Claude Code's plugin system (`/plugins install scrapingbee@scrapingbee`) after registering the marketplace. Declares the single `scrapingbee-cli` plugin with `source: "."` pointing to the repo root where `skills/` is discovered automatically.

- **`--extract-field` global flag:** Extract values from a JSON response using a path expression and output one value per line — e.g. `--extract-field organic_results.url` extracts each URL from a SERP, ready to pipe into `--input-file`. Supports array expansion (`key.subkey`) and top-level scalars/lists (`key`). Takes precedence over `--fields`.
- **`--fields` global flag:** Filter JSON response output to specified comma-separated top-level keys — e.g. `--fields title,price,rating`. Works on single-object and list responses.
- **Per-request metadata in batch manifest:** `write_batch_output_to_dir` now writes `manifest.json` (alongside the numbered output files) with per-item metadata: `{"input": {"file": "N.ext", "fetched_at": "<ISO-8601>", "http_status": 200}}`. Enables time-series analysis for price monitoring, change detection, and audit trails.
- **Enriched crawl manifest:** `crawl` manifest.json now uses the same enriched per-item format: `{"url": {"file": "N.ext", "fetched_at": "<ISO-8601>", "http_status": 200}}`.
- **`export --diff-dir`:** Compare a new batch/crawl directory with a previous one and output only items whose content has changed or are new. Unchanged items (same file content by MD5) are skipped. Prints a count of skipped items to stderr.
- **`google --search-type ai_mode`:** Added the `ai_mode` search type to the `--search-type` choice list (returns an AI-generated answer).
- **`youtube-metadata` accepts full URLs:** The command now auto-extracts the video ID from full YouTube URLs (`youtube.com/watch?v=...`, `youtu.be/...`, `/shorts/...`), enabling direct piping from `youtube-search --extract-field results.link` without `sed`.
- **Claude Skill — Pipelines section:** `SKILL.md` now has a prominent Pipelines table at the top listing the 6 main multi-step patterns with exact one-liner commands.
- **Claude Skill — Pipeline subagent:** `.claude/agents/scraping-pipeline.md` defines an isolated subagent that orchestrates full scraping pipelines (credit check → search → batch → export) without polluting the main conversation context.
- **Claude Skill — `--extract-field` examples added to all search command docs:** `fast-search`, `amazon-search`, `walmart-search`, `youtube-search`, and `google` docs now include a "Pipeline" section showing how to chain into the downstream batch command.
- **Claude Skill — Change monitoring pattern:** `patterns.md` documents the `--diff-dir` monitoring workflow and notes that `manifest.json` now includes `fetched_at` / `http_status` per item for time-series analysis.
- **`youtube-search` response normalization:** The command now parses the raw YouTube API payload and outputs a clean JSON structure — `results` is a proper array (not a JSON-encoded string) with flat fields: `link` (full `https://www.youtube.com/watch?v=…` URL), `video_id`, `title`, `channel`, `views`, `published`, `duration`. Enables `--extract-field results.link` to work directly for piping into `youtube-metadata`.
- **`walmart-search` → `walmart-product` pipeline:** Search results include a top-level `id` field per product (e.g. `"921722537"`), enabling `--extract-field products.id walmart-search QUERY | walmart-product` — an exact parallel to the Amazon search → product pipeline. Docs updated to document this pipeline.
- **Claude Skill — `walmart-search → walmart-product` pipeline:** `walmart/search.md`, `patterns.md`, and `SKILL.md` pipeline table updated to document `--extract-field products.id` → `walmart-product`.
- **Claude Skill — YouTube search output schema corrected:** `reference/youtube/search-output.md` now documents the clean normalized schema (link, video_id, title, channel, views, published, duration).
- **Tests:** Unit tests for `_normalize_youtube_search` (8 tests: results array, link construction, title/channel extraction, video_id field, items without videoId skipped, already-array passthrough, invalid JSON passthrough, other fields preserved).
- **Tests:** Unit tests for `write_batch_output_to_dir` manifest writing (5 tests: correct structure, errors omitted, skipped items omitted, no manifest when all fail, screenshot subdir in manifest path).
- **Tests:** Unit tests for `_extract_field_values` (7 tests: array subkey, top-level scalar/list, missing key, invalid JSON, missing subkey items, empty array) and `_filter_fields` (5 tests: dict filter, nonexistent keys, empty fields, invalid JSON, list filter). Global `--extract-field`, `--fields`, and `ai_mode` coverage in CLI help tests.
- **Tests:** Unit tests for `export --diff-dir` (4 tests: all unchanged, changed item, new item, mixed). Unit test for new dict-valued manifest format in CSV export.

- **`schedule` command:** `scrapingbee schedule --every INTERVAL CMD` repeatedly runs any scrapingbee command at a fixed interval (supports `30s`, `5m`, `1h`, `2d`). `--auto-diff` automatically injects `--diff-dir` from the previous run for change detection across runs.
- **`--diff-dir` global option:** Compare batch/crawl output with a previous run — unchanged files (by MD5) are not re-written and are marked `"unchanged": true` in manifest.json. Works with all batch commands.
- **RAG-ready chunked output:** `scrape --chunk-size N [--chunk-overlap M]` splits text/markdown responses into overlapping NDJSON chunks (each line: `{"url", "chunk_index", "total_chunks", "content", "fetched_at"}`). Ready for vector DB ingestion or LLM context windows.
- **Enriched batch manifest:** `manifest.json` now includes `credits_used` (from `Spb-Cost` header), `latency_ms` (request timing), and `content_md5` (MD5 hash of response body) per item. `content_md5` powers the `--diff-dir` change detection.
- **Estimated credit costs in verbose mode:** SERP endpoints (Google, Fast Search, Amazon, Walmart, YouTube, ChatGPT) don't return the `Spb-Cost` header. `--verbose` now shows estimated credit cost from hardcoded values in `credits.py` when the header is absent.
- **E2E test suite:** 182 end-to-end tests covering all commands, batch/crawl, export, schedule, diff-dir, verbose output, and edge cases.
- **Tests:** Unit tests for `read_input_file`, crawl spider manifest fields (`credits_used`, `latency_ms`), estimated credit cost display, `chunk_text`, `_parse_duration`, schedule helpers.

- **Progress counter:** Batch runs now print a per-item `[n/total]` counter to stderr as each item completes (with `(error)` or `(skipped)` suffix when applicable). Suppress with global `--no-progress` flag.
- **CSV export:** `scrapingbee export --format csv` flattens JSON batch/crawl output to a tabular CSV. API responses with a top-level list (e.g. `organic_results`, `products`, `results`) expand to one row per item; single-object responses (e.g. product pages) produce one row per file. Nested dicts/arrays are serialised as JSON strings. `_url` column is added when `manifest.json` is present.
- **Chained workflow docs:** `reference/usage/patterns.md` now includes end-to-end pipeline recipes: SERP → scrape result pages, Amazon search → product details (with CSV export), YouTube search → video metadata, and batch SERP for many queries.
- **Resume (batch):** `--resume` global flag skips already-completed items when re-running a batch command against an existing `--output-dir`. Completed items are detected by scanning for `N.<ext>` files (`.err` files are not treated as complete). Applies to all batch commands: `scrape`, `google`, `fast-search`, `amazon-product`, `amazon-search`, `walmart-product`, `walmart-search`, `youtube-metadata`, `youtube-search`, `chatgpt`.
- **Resume (crawl):** `--resume` also resumes an interrupted crawl: existing `manifest.json` is loaded to pre-populate already-visited URLs, preventing re-fetching.
- **Crawl manifest:** `crawl` now writes `manifest.json` (URL → relative filename map) to the output directory when the crawl finishes, enabling resume and export.
- **Sitemap ingestion:** `crawl --from-sitemap <url>` fetches a sitemap (or sitemap index) and crawls all discovered URLs. Handles `<sitemapindex>` recursively (depth limit 2) and both namespaced and bare XML.
- **Export command:** `scrapingbee export --input-dir <dir> [--format ndjson|txt]` merges numbered batch/crawl output files into a single stream. NDJSON mode enriches each record with `_url` when a `manifest.json` is present; TXT mode emits `# URL` headers followed by page text. Output respects `--output-file`.
- **CI:** GitHub Actions workflow (`.github/workflows/ci.yml`) runs unit tests across Python 3.10–3.13 on every push and pull request.
- **Tests:** Unit tests for `validate_batch_run` (credit and concurrency checks).
- **Tests:** Unit tests for `_find_main_list`, `_flatten_value`, and `export --format csv` (17 tests covering flat objects, list expansion, non-JSON skipping, manifest URL enrichment, and empty-input error).
- **Tests:** Unit tests for `_find_completed_n` (nonexistent dir, numbered files, ignores `.err`, ignores non-numeric stems, finds files in subdirectories).
- **Tests:** Unit tests for `run_batch_async` skip-n (resume) behaviour: skipped items are marked `skipped=True` with empty body; empty `skip_n` processes all items.
- **Tests:** Unit tests for the crawl double-fetch discovery mechanism (`parse()` triggers discovery when no links; `_parse_discovery_links_only()` follows links without saving).
- **Tests:** Help-output tests for every command (youtube-search, youtube-metadata, walmart-search, walmart-product, amazon-product, amazon-search, fast-search, chatgpt, crawl, export, schedule, usage, scrape, google) — verifying key params appear in `--help`. YouTube choice constants tests. Global option reordering tests (15 edge cases). Total: 343 unit tests.
- **Claude Skill:** `reference/usage/patterns.md` — multi-step workflow recipes: crawl + AI extraction (Option A one-command; Option B crawl-then-batch), batch SERP pipeline.
- **Claude Skill:** Prerequisites section at the top of `SKILL.md` so AI agents install the CLI and authenticate before issuing commands.
- **Claude Skill:** Output schemas (truncated JSON examples) added to all API reference docs: `google`, `fast-search`, `amazon-product`, `amazon-search`, `walmart-product`, `walmart-search`, `youtube-search`, `youtube-metadata`, `chatgpt`.
- **Claude Skill:** `reference/troubleshooting.md` — decision tree covering empty responses, 403/429 errors, `.err` files, crawl stopping early, `--ai-query` returning null, missing output files, and proxy recommendations.
- **Claude Skill:** `reference/batch/export.md` — documents the `export` command and `--resume` flag with examples.
- **Claude Skill:** `reference/scrape/extraction.md` — documents `--ai-query` and `--ai-extract-rules` response formats with JSON examples.
- **Claude Skill:** `reference/scrape/strategies.md` — "Why use ScrapingBee instead of WebFetch or curl?" section explaining automatic proxy rotation, CAPTCHA handling, and JS rendering as reasons to prefer ScrapingBee for all web scraping tasks.
- **Claude Skill:** `reference/crawl/overview.md` — documents sitemap mode (`--from-sitemap`), resume (`--resume`), `manifest.json`, and the three crawl modes (Scrapy project, URL-based, sitemap-based).

### Fixed

- **Claude Skill:** `SKILL.md` frontmatter `version` corrected from `1.3.0` to `1.1.0` to match `pyproject.toml`.
- **Claude Skill:** `reference/crawl/overview.md` now accurately documents the double-fetch discovery mechanism: `--return-page-text` (and other non-HTML options) triggers a second plain-HTML fetch for link discovery, costing 2 credits per affected page. `--return-page-markdown` is exempt because markdown links are extracted directly.
- **Claude Skill:** Removed spurious `add_html` / `full_html` reference from `reference/chatgpt/overview.md` (the ChatGPT command has no `--add-html` option).
- **Claude Skill:** `reference/usage/patterns.md` Option B uses `--preset extract-links` for concrete URL discovery and documents that crawl output files are numbered (no URL manifest).
- **Tests:** `test_root_version` now asserts the exact `__version__` string instead of the fragile `"1.0" in out` substring check.

## [1.0.1] - Fixed SKILL.md

### Fixed

- **Claude Skill:** Removed invalid `tags` key from `SKILL.md` frontmatter so it validates against allowed properties (`name`, `description`, `version`, etc.).

## [1.0.0] - Initial release

### Added

- CLI for ScrapingBee API: `scrapingbee` with subcommands for scrape, batch, crawl, usage, auth, and specialized tools (Google, Fast Search, Amazon, Walmart, YouTube, ChatGPT).
- Space-separated option syntax (`--option value`); `--option=value` is rejected.
- Claude Skill documentation under `skills/scrapingbee-cli/` for AI-assisted usage.
