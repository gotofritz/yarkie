# Tasks

Each task starts with failing tests for the scenarios it covers.

## 1. Search by id and title

- [ ] 1.1 Add id and title filters to `VideoRepository.get_videos` (exact id; every title text, literal and case-sensitive; limit applied last); verify with tests in `test_video_repository.py` on a temporary database
- [ ] 1.2 Add `VideoSearchService` and its factory, and make `video search` use it; verify with `test_video_search_service.py` and the existing cases in `test_search.py`
- [ ] 1.3 Add `--id` and a repeatable `--title` to `video search`, with examples in its help; verify that `test_search.py` covers every `video-search` scenario

## 2. Pick a video

- [ ] 2.1 Add the lookup for `convert` to `VideoSearchService` (id first, then title, only files on disk); verify with `test_video_search_service.py`
- [ ] 2.2 Add `commands/video/picker.py` (nine per list, narrowing, quit) on top of `prompt_numbered_choice`; verify that `test_picker.py` covers every list and narrowing scenario

## 3. Convert it

- [ ] 3.1 Add `VideoConversionService` (ffmpeg present, format check, temporary file, rename) and its factory; verify with `test_video_conversion_service.py`, with ffmpeg mocked
- [ ] 3.2 Add the `video convert` command (`-i`, output path, overwrite prompt, error messages); verify with `test_convert.py`
- [ ] 3.3 Describe `video convert` and the new `video search` options in `tools/README.md`; verify that the documented commands run as written

## 4. Check the whole

- [ ] 4.1 Run `video convert` with the real ffmpeg on a generated video and a temporary database, for `mp3`, `mkv` and `xyz`; verify the two files with `ffprobe` and the error for the third
- [ ] 4.2 Run `make -C tools qa`; verify that it passes with coverage of at least 95%

## Workflow follow-up

- Archive the change in the same pull request, then mark it ready for review.
