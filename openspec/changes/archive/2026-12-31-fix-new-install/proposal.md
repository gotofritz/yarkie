# Proposal

## Why

Someone who clones yarkie and follows the obvious steps cannot use it
([#117](https://github.com/gotofritz/yarkie/issues/117)). The installed command stops with
`No module named 'faker'`, nothing makes the database, and downloads look for Node.js only where
Homebrew puts it on a Mac with Apple silicon. The user guide has a way round the first two.

## What Changes

- `uv tool install .` is enough: the command no longer needs packages that are only for
  development.
- The first command you run makes the database, with its folder, if there is none, and says where
  it is. A database that has tables already is never changed.
- A new database is marked as up to date with the migrations, so that a later migration can be
  applied to it.
- Downloads use the `node` that is on the `PATH`. `/opt/homebrew/bin/node` is no longer built in.
- The user guide and the developer guide lose their workarounds.

Out of scope: applying migrations from the installed command, a setting for the path of Node.js,
and marking databases that were made by hand with the user guide's script.

## Capabilities

### New Capabilities

- `installation`: what a new install needs, and what yarkie sets up by itself the first time it
  runs.

### Modified Capabilities

None.

## Impact

- `tools/src/tools/data_access/`: `sql_client.py` makes the database, and `video_repository.py`
  stops using the test factories. `cli.py` makes the database before it builds the repositories.
- `tools/src/tools/helpers/youtube_downloader.py`: one setting for yt-dlp.
- `docs/user-guide.md` and `docs/developer-guide.md`.
- No new dependency and no new migration. Existing databases are not touched.
