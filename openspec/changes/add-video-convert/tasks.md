# Tasks

Each task starts with failing tests for the scenarios it covers.

## 1. Find a video

- [ ] 1.1 Add a title query to `VideoRepository` (every text, case-sensitive, literal, ordered by title); verify with tests in `test_video_repository.py` on a temporary database
- [ ] 1.2 Add `VideoSearchService` (id first, then title, only files on disk) and its factory; verify with `test_video_search_service.py`
- [ ] 1.3 Add `commands/video/picker.py` (nine per list, narrowing, quit) on top of `prompt_numbered_choice`; verify that `test_picker.py` covers every list and narrowing scenario

## 2. Convert it

- [ ] 2.1 Add `VideoConversionService` (ffmpeg present, format check, temporary file, rename) and its factory; verify with `test_video_conversion_service.py`, with ffmpeg mocked
- [ ] 2.2 Add `commands/video/convert.py` (overwrite prompt, error messages) and route `video -i` to it; verify with `test_convert.py`, including that `video search` and `video delete` still work
- [ ] 2.3 Describe the command in `tools/README.md`; verify that the documented command runs as written

## 3. Check the whole

- [ ] 3.1 Run the command with the real ffmpeg on a generated video and a temporary database, for `mp3`, `mkv` and `xyz`; verify the two files with `ffprobe` and the error for the third
- [ ] 3.2 Run `make -C tools qa`; verify that it passes with coverage of at least 95%

## Workflow follow-up

- Archive the change in the same pull request, then mark it ready for review.
