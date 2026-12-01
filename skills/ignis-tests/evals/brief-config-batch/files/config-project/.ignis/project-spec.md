# envcfg

## Goal
Load a service's configuration from a TOML file, overlay environment variables, and validate it, so services fail fast at startup with a clear message instead of failing later.

## Non-Goals
- Hot reloading
- Config formats other than TOML

## Requirements
- R1: Load a TOML file into a dict
  - `server.toml` containing `[server]\nport = 8080` → `{"server": {"port": 8080}}`
  - Fails: path does not exist → `ConfigNotFound`, message contains the path
  - Fails: invalid TOML → `ConfigSyntaxError`, message contains the line number
- R2: Environment variables prefixed `APP_` override file values; `__` separates nesting
  - file `port = 8080`, env `APP_SERVER__PORT=9090` → `{"server": {"port": 9090}}`
  - env value `"9090"` is coerced to the type of the existing file value (int)
  - Fails: env value can't be coerced (`APP_SERVER__PORT=abc`) → `ConfigTypeError` naming the key `server.port`
- R3: Validate required keys: `server.port` (int, 1–65535) and `server.host` (str)
  - `{"server": {"port": 8080, "host": "0.0.0.0"}}` → returns it unchanged
  - Fails: missing `server.host` → `ConfigInvalid` listing every missing key, not just the first
  - Fails: port 70000 → `ConfigInvalid` naming `server.port` and the allowed range

## Tech Stack
- Language: Python 3.12 / Framework: none / Dependency philosophy: minimal (stdlib only) / Package manager: uv
- Test runner: pytest / Linter: ruff / Mutation testing: mutmut

## Architecture
`load_toml` → `apply_env` → `validate`; `load_config(path, environ)` composes them. All errors subclass `ConfigError`.

## Success Criteria
Services call `load_config` at startup and get either a valid dict or one exception that says exactly what to fix.

## Assumptions
- A1: Env vars for keys not present in the file are added as strings (no type to coerce to)
- A2: Keys are case-insensitive in env vars and lowercased

## Clarifications
- Q: Should env vars be able to add new keys? → A: Yes, as strings
- Q: Report all validation errors or the first? → A: All
