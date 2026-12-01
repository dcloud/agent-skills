# linkcheck

## Goal
Check every URL listed in a text file and report which are broken, for use in CI.

## Non-Goals
- Crawling pages to discover links
- Checking anything but HTTP(S)

## Requirements
- R1: Read URLs from a file, one per line; blank lines and `#` comments ignored
- R2: Report each broken URL as `BROKEN <status> <url>` on stdout
- R3: Exit 0 if all links are OK, 1 if any is broken

## Tech Stack
- Language: Python 3.12 / Framework: none / Dependency philosophy: minimal (requests only) / Package manager: uv
- Test runner: pytest / Linter: ruff / Mutation testing: none

## Architecture
`cli.py` parses args and reads the file; `checker.py` checks one URL and returns a `Result`.

## Success Criteria
Runs in the docs repo CI job and fails the build on broken links.
