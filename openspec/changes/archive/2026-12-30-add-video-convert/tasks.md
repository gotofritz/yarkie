# Tasks

Each task starts with failing tests for the scenarios it covers.

## 1. Search by id and title

- [x] 1.1 Add id and title filters to `VideoRepository.get_videos` (exact id; every title text, literal and ignoring case, accented letters too; limit applied last); verify with tests in `test_video_repository.py` on a temporary database
- [x] 1.2 Add `VideoSearchService` and its factory, and make `video search` use it; verify with `test_video_search_service.py` and the existing cases in `test_search.py`
- [x] 1.3 Add `--id` and a repeatable `--title` to `video search`, with examples in its help; verify that `test_search.py` covers every `video-search` scenario

- [x] 1.4 Print plain lines from `video search` when its output is not a terminal; verify with new cases in `test_search.py`, with the existing ones run as on a terminal

- [x] 1.5 Leave deleted videos out of `VideoSearchService.search` unless asked for; verify with `test_video_search_service.py`, `test_search.py` and `test_convert.py`
- [x] 1.6 Add `--full/--no-full` to `video search`; verify with `test_search.py`, and with a test that no column of the table is missing

## 2. Choose the videos

- [x] 2.1 Add the lookups for `convert` to `VideoSearchService` (id first, then title; a list of piped ids; only files on disk); verify with `test_video_search_service.py`
- [x] 2.2 Add `commands/video/picker.py` (nine per list, narrowing, quit, answers from `/dev/tty`) on top of `prompt_numbered_choice`; verify that `test_picker.py` covers every list and narrowing scenario

## 3. Convert them

- [x] 3.1 Add `VideoConversionService` (ffmpeg present, format check, temporary file, rename) and its factory; verify with `test_video_conversion_service.py`, with ffmpeg mocked
- [x] 3.2 Add `video convert` for one video, from `-i` or a pipe (overwrite prompt, error messages); verify with `test_convert.py`
- [x] 3.3 Add `commands/video/output_names.py` (placeholders, safe names, length, clashes); verify with `test_output_names.py`
- [x] 3.4 Convert every video when the path has a placeholder (skip existing files, carry on after a failure, exit status); verify with `test_convert.py`
- [x] 3.5 Describe `video convert`, the pipe and the new `video search` options in `tools/README.md`; verify that the documented commands run as written

## 4. Check the whole

- [x] 4.1 Run `video convert` with the real ffmpeg on a generated video and a temporary database, for `mp3`, `mkv` and `xyz`; verify the two files with `ffprobe` and the error for the third
- [x] 4.2 Run `video search | video convert` in a real shell with the same videos, once with a list to pick from and once with `{title}`; verify the files
- [x] 4.3 Run `make -C tools qa`; verify that it passes with coverage of at least 95%

## Workflow follow-up

- Archive the change in the same pull request, then mark it ready for review.
