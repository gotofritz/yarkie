# AGENTS.md

Read these first. They apply here, and frip manages them: don't edit them in this
repository.

@.agents/rules/common.md
@.agents/rules/tdd.md
@.agents/rules/openspec.md
@.agents/rules/python.md

## Architecture

A command-line tool that keeps YouTube playlists on disk and in a local SQLite database, and
finds the music in them on Discogs. All of it is in `tools/`, a uv project of its own.

```
tools/
  src/tools/
    cli.py           makes the config, repositories and services, and puts them in AppContext
    commands/        thin click commands: playlist, video, discogs, db
    services/        the rules: sync, archive, download, Discogs search and matching
    data_access/     repositories over SQLAlchemy, files, and the YouTube client
    models/, orm/    pydantic models, database schema
    helpers/         yt-dlp and thumbnail downloaders
    config/          settings, read from the environment or .env
  alembic/versions/  database migrations
  tests/
```

- A command makes its service with a `create_…` factory from `AppContext`, and calls it. A few
  old commands still reach into the repositories: do not copy them. See
  `tools/docs/testing-guide.md`.
- The database and the videos are the user's own, in `~/.yarkie`. No test touches them.
- Never edit a migration that is merged; add one.

Before merging a change to the architecture, boundaries or core patterns, update this section.

## Only here

- Run make with `make -C tools <target>`, and any other command in `tools/`. Paths in `ARGS` are
  relative to it.
- Coverage must be at least 95% (`make test-cov`, part of `make qa`).
- Python 3.13 is supported, so `except (ValueError, TypeError):` keeps its brackets.
- `click` for the command line, `pydantic` for models. New tests are functions, not classes, with
  the mocks in `conftest.py`.
- `tools/docs/project-plan.md` is a plan from before OpenSpec that is not finished: songs instead
  of videos at the centre of the data. Read it only to work on it.
- frip manages `tools/mk/`, `infra/` except `main.tf` and `imports.tf`, and the workflows
  `audit-python.yml`, `pr-title.yml` and `terraform.yml`: don't edit them here. This
  repository's own make targets go in `tools/Makefile`.
- The repository's settings are in `infra/main.tf` (Terraform): change them there, not on
  GitHub. A PR that touches it gets a plan, and the merge to `main` applies it.
