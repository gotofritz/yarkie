# Tasks

Each task starts with failing tests for the scenarios it covers.

## 1. Start without the development packages

- [ ] 1.1 Remove the fake video from `VideoRepository.update_videos` and check only the id; verify with a test that starts the command in a new process with `faker` and `polyfactory` blocked, and with the existing `test_video_repository.py`

## 2. Make the database

- [ ] 2.1 Give every test a `DB_PATH` in a temporary folder, from an automatic fixture in `tests/conftest.py`; verify that the settings in a test never point to the home folder
- [ ] 2.2 Add the id of the latest migration to `orm/schema.py`; verify with a test that compares it with `alembic/versions/`
- [ ] 2.3 Add `SQLClient.create_tables_if_empty` (folder, one transaction, migration id); verify with `test_sql_client.py`: missing file, empty file, existing tables untouched, several processes at once, error half way, and `alembic upgrade head` on the result
- [ ] 2.4 Call it from `cli.py`, with the message on standard error and an error that names the path; verify with tests that run `video search` on a missing, an existing and an unwritable database

## 3. Find Node.js

- [ ] 3.1 Stop giving yt-dlp a path for Node.js; verify in `test_youtube_downloader.py` that a `node` in a temporary folder on the `PATH` is the one yt-dlp finds

## 4. Documentation

- [ ] 4.1 Remove the workarounds from `docs/user-guide.md`, and ask for Node.js 22 or newer on the `PATH`; verify by following the guide in an empty home folder
- [ ] 4.2 Say in `docs/developer-guide.md` how a new database is made, what to update with a new migration, and how to mark a database made by hand; verify that the documented commands run as written

## 5. Check the whole

- [ ] 5.1 Run `uv tool install .` with an empty home folder, then `tools video search` and `tools video search | tools video convert x.mp3`; verify the database and the messages
- [ ] 5.2 Run `make -C tools qa`; verify that it passes with coverage of at least 95%

## Workflow follow-up

- Archive the change in the same pull request, then mark it ready for review.
