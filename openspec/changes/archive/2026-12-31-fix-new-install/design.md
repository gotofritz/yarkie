# Design

## Context

See proposal.md for the motivation. What shapes the approach:

- `VideoRepository.update_videos` builds a fake video to fill in the fields a record lacks, then
  validates the two together. The fake values win over the record's, so only `id` is checked.
- When the folder exists, SQLite makes an empty file as soon as a command reads the database. So a
  file that exists is not proof of a database.
- The first migration copies from tables that it expects to exist. Merged migrations are not
  edited, so the migrations cannot build a database from nothing.
- `Base.metadata.create_all` gives the same tables as the latest migration: `alembic check` finds
  no difference.
- `tools/alembic/` is not in the installed package.
- `test_debug_shows_db_path` runs the whole command with the default settings. Once commands make
  the database, that test would make one in the user's `~/.yarkie`.

## Goals / Non-Goals

**Goals:**

- Nothing to run before the first command.

**Non-Goals:**

- Noticing that an existing database is behind the migrations.

## Decisions

### Make the database at start-up, not with a command

`cli.py` calls a new method of `SQLClient`, `create_tables_if_empty`, before it makes the
repositories. For a database that has tables this is one short read.

`tools --help` and `tools --version` stop before that point. `tools video --help` does not, so it
makes the database too, which is harmless.

Alternative: `tools db init`. It is explicit, but it is one more step to know about, and every
other command would still need an error that points to it.

### Make the tables in one transaction

The method makes the folder, then runs `BEGIN IMMEDIATE`, checks that there are no tables, makes
them and commits. SQLite lets one process at a time past `BEGIN IMMEDIATE`, so in
`tools video search | tools video convert …` the second waits, then finds the tables. An error
rolls everything back.

To keep the everyday case free of write locks, it checks for tables once before the transaction
as well.

### Record the latest migration as a constant

A new database gets the `alembic_version` table with the id of the latest migration. Without it, a
later `alembic upgrade head` would start from the first migration and fail. The id is a constant
beside the tables in `orm/schema.py`, and a test compares it with the latest file in
`alembic/versions/`, so whoever adds a migration is told to update it.

Alternative: put the migrations in the package and ask Alembic for the id. That is worth doing if
the installed command ever applies migrations. Here it would only move files.

### Check only the id in `update_videos`

The fake video goes, and the method checks what it checks today: that each record has an `id` that
is text. Validating the other fields for real could refuse records that are saved now, which is a
different change.

`models/fakes.py` stays where it is, because the tests use it. A test starts the command with
`faker` and `polyfactory` blocked, so that no import can bring them back.

Alternative: make `faker` and `polyfactory` runtime dependencies. It is one line, but everyone
would install test tools to fill in values that are then ignored.

### Let yt-dlp find Node.js

yt-dlp looks for `node` on the `PATH` when it is given no path. ffmpeg has to be on the `PATH`
already, and Homebrew puts both in the same folder, so an install that works now keeps working.

Alternative: a `NODE_PATH` setting. Nobody has needed one, and Node.js itself uses that name for
something else.

## Risks / Trade-offs

- [A mistyped `DB_PATH` now makes a new, empty database instead of failing] → The message on
  standard error gives the path of every database that is made.
- [A scheduled job whose `PATH` lacks Homebrew's folder no longer finds Node.js] → It does not find
  ffmpeg either. The user guide says that both must be on the `PATH`.
- [A database made with the user guide's script has no migration id, so the next migration fails on
  it] → The developer guide gives the command that marks it, `alembic stamp 82a71c181aee`.
- [A test could make a database in the user's home] → Every test gets a `DB_PATH` in a temporary
  folder, from a fixture that applies by itself.
