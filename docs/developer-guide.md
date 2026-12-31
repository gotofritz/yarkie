# Developer guide

[CONTRIBUTING.md](../CONTRIBUTING.md) says how to report a problem, and what a pull request needs.
[AGENTS.md](../AGENTS.md) has the working rules, for people and for coding agents.

## Set up

You need [uv](https://docs.astral.sh/uv/) and [ffmpeg](https://ffmpeg.org). Everything is in
`tools/`, a uv project of its own:

```bash
git clone https://github.com/gotofritz/yarkie.git
cd yarkie/tools
make setup               # the dependencies from uv.lock
uv run tools --help      # the program, from the source
```

It uses the database in `~/.yarkie`, which is your own. To try a change without touching it, point
`HOME` at an empty folder. The first command makes a database there:

```bash
HOME=/tmp/yarkie uv run tools video search
```

Behaviour is specified with [OpenSpec](https://github.com/Fission-AI/OpenSpec), in `openspec/`:

```bash
pnpm install -g @fission-ai/openspec
```

## Layout

```
tools/src/tools/
  cli.py         makes the config, repositories and services
  commands/      thin click commands
  services/      the rules
  data_access/   the database, files and YouTube
tools/alembic/   database migrations
tools/tests/
openspec/specs/  what the program does
infra/           the repository's settings on GitHub, in Terraform
```

[AGENTS.md](../AGENTS.md#architecture) has the whole of it, and the rules that are easy to break.
How to test a command is in [tools/docs/testing-guide.md](../tools/docs/testing-guide.md).

A change to the tables is a new migration in `tools/alembic/versions/`. The migrations start from a
database that already has tables, so they do not build a new one. The program makes that from
`orm/schema.py`, and marks it with `LATEST_MIGRATION` from the same file: set that to the id of your
migration.

A database made by hand, with the script that was in the user guide, has no such mark, and
migrations fail on it. To mark it, set `sqlalchemy.url` in `tools/alembic.ini` to its path, and run
this in `tools/` before you add a migration:

```bash
uv run alembic stamp 82a71c181aee
```

## Checks

Run these in `tools/`. `make help` lists every target.

```bash
make qa                          # all that must pass: ruff, ty, tests with 95% coverage
make test ARGS="tests/services"  # some tests, without coverage
make lint-fix                    # fix what ruff can, and format
make audit                       # known vulnerabilities in the locked packages
```

CI runs `make qa` on every pull request. The targets that every Python repository shares are in
`tools/mk/`, kept in step by [frip](https://github.com/gotofritz/fripouille). What only this one
needs goes in `tools/Makefile`.

## Release

There is no release yet. Pull requests are squash-merged, so their titles are the commits, and they
follow [Conventional Commits](https://www.conventionalcommits.org), from which a version and
`CHANGELOG.md` can be worked out. CI has the workflow that publishes one,
`release-python.yml`, but `make release` needs
[Commitizen](https://commitizen-tools.github.io/commitizen/), which is not set up here
([#23](https://github.com/gotofritz/yarkie/issues/23)).
