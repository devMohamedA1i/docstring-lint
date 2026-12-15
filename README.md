# dev-docstring-lint

Checks Google/NumPy-style Python docstrings for missing docstrings, undocumented arguments, missing Returns, and missing Raises sections. Built with Python for developer tooling, ASTs, code generators, and linters, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Docstrings drift from signatures silently. This linter compares each public function's docstring against its parameters, return statements, and raise statements.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Lint a module:

```bash
dev-docstring-lint src/ --fail-on-issues
```

3. JSON output for CI annotations:

```bash
dev-docstring-lint src/ --format json
```

## Architecture

Public functions/classes (single-underscore privates skipped) need docstrings; documented Args are extracted from `Args:` sections or NumPy `Parameters` blocks. Return/Raise requirements trigger only when the body actually returns a value or raises.

## Usage

```python
from dev_docstring_lint import lint_source

issues = lint_source(source)
print(issues)
```

CLI flags: positional `paths` (files or directories), `--format {text,json}`, and `--fail-on-issues`.

## License

Apache-2.0. See [LICENSE](LICENSE).
