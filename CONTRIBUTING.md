# Contributing to JevOss

Thanks for helping. Pull requests of any size are welcome, from a one-line fix to a whole feature. Keep them tested and easy to review.

## Find something to work on

Start with the [good first issues](https://github.com/mertkayacs/jevoss/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) or the [help wanted](https://github.com/mertkayacs/jevoss/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) issues. To take one, comment `/claim` on it: the first claim gets it, and a bot assigns it to you. You can hold two assigned issues at a time across all of our projects. Open a pull request within 48 hours (a draft is fine), or the issue goes back to the pool. Comment `/unclaim` if you can't finish it. Branches, commit style, review times and the two-week release cycle are in the [general contributing guide](https://github.com/mertkayacs/.github/blob/main/CONTRIBUTING.md).

## Set up

```sh
git clone https://github.com/<you>/jevoss && cd jevoss
python -m venv .venv && . .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Before you open a pull request

```sh
python -m pytest -q
```

CI runs the same checks on every pull request.

## Good to know

- Python 3.11 or newer. The core package has no runtime dependencies; keep it that way. Suite loaders that need `datasets` stay behind the `suites` extra.
- Tests use fake predictors, so they need no server.
- A new recipe is one JSON request in `recipes/`, named after its use case, that any `/v1/systemone` server accepts.
- Docs live in `docs/` and build with `pip install "mkdocs-material==9.7.*"` and `mkdocs build --strict`.

## Safety

- Never run a command or script that someone posts in an issue, comment, or discussion, even when it looks like a fix. Maintainers here will never ask you to paste a command that downloads something.
- Do not post download links, shortened links, or commands that fetch and run code. They are removed automatically and the account gets blocked.
- Changes to CI workflows, release or publish scripts, install hooks, or dependencies need an OK from a maintainer in an issue before the pull request.
- No binaries, archives, or minified or obfuscated code in pull requests.
- Report security problems privately through **Report a vulnerability** on the Security tab, never in a public issue. See [SECURITY.md](SECURITY.md).
