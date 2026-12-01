# Plan: envcfg
Spec: .ignis/project-spec.md  ·  Branch: worktree-ignis-envcfg

## B1 — loading and overrides · tests-first
### B1.1 `load_toml(path: str) -> dict`
- Purpose: read and parse the TOML file (R1)
- Files: src/envcfg/load.py, src/envcfg/errors.py
- Done when: returns the parsed dict; raises ConfigNotFound / ConfigSyntaxError as specified
- Examples: R1 typical, R1 fails (missing), R1 fails (invalid)
### B1.2 `apply_env(config: dict, environ: Mapping[str, str]) -> dict`
- Purpose: overlay APP_ env vars with type coercion (R2)
- Files: src/envcfg/env.py
- Done when: returns a new dict with overrides applied; input dict not mutated
- Examples: R2 typical, R2 coercion, R2 fails (uncoercible)

## B2 — validation · tests-first
### B2.1 `validate(config: dict) -> dict`
- Purpose: check required keys and ranges (R3)
- Files: src/envcfg/validate.py
- Done when: returns config unchanged or raises ConfigInvalid listing all problems
### B2.2 `load_config(path: str, environ: Mapping[str, str]) -> dict`
- Purpose: compose the pipeline
- Files: src/envcfg/__init__.py
- Done when: valid file + env → validated dict
