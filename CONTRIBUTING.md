# Contributing

1. Fork and clone the repo.
2. `pip install -e ".[dev]"`
3. Make your change, add/update tests in `tests/`.
4. `ruff check src tests && pytest`
5. Open a PR against `main` with a clear description of the "before/after"
   behavior. Screenshots of the markdown/Slack digest are welcome for
   report-formatting changes.

## Commit style

This repo uses [Conventional Commits](https://www.conventionalcommits.org/):
`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`.
