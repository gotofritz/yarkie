# Proposal

## Why

Downloaded videos are kept as MP4 files named after their YouTube id. To use one elsewhere, for
example as an MP3, you have to look up its id, find the file and run ffmpeg by hand.
`video search` does not help with the first step: it cannot search by id or title.

## What Changes

- Add `--id` and `--title` to `tools video search`. `--title` ignores case and can be given more
  than once to narrow the results.
- **BREAKING**: `video search` leaves out videos marked as deleted, unless `--deleted` asks for
  them. `--deleted` becomes a flag, `--deleted/--no-deleted`, and no longer takes `0` or `1`.
- Add `--full` to `tools video search`, off by default: show every field of the database row,
  including the path of the file.
- Add `tools video convert -i X Y.{ext}`: convert the downloaded video X with ffmpeg and write it
  to the path Y, in the format its extension names.
- X is a video id, or a piece of the title. `convert` finds it with the same search as
  `video search`. If several videos match, it lists up to nine and asks which one; typing more
  text narrows the list.
- `convert` also takes its videos from a pipe:
  `tools video search --title watermelon | tools video convert /tmp/watermelon-man.mp3`.
- With `{title}` or `{id}` in the name of the output file, as in `/tmp/{title}.mp3`, `convert`
  converts every video found, one file each, instead of asking.
- **BREAKING** for scripts that read it: when its output is piped, `video search` prints only an
  id, a tab and the title for each video. On screen it looks the same as now.
- Stop with an error message if ffmpeg cannot write the format.
- Set up OpenSpec in this repository (`openspec/`). This is its first change.

Out of scope: converting several videos at the same time, choosing codecs or quality, and recording
converted files in the database.

## Capabilities

### New Capabilities

- `video-search`: find videos in the library by id and title, and pass them to another command. It
  covers only what this change adds to `video search`, not the filters that are there already.
- `video-conversion`: convert one or more downloaded videos to another file format.

### Modified Capabilities

None.

## Impact

- `tools/src/tools/commands/video/`: two new options on `search`, and a new `convert` command.
  `video delete` does not change, nor how `video search` shows its results on screen.
- `VideoRepository.get_videos` gets id and title filters. Two new services. No database migration.
- ffmpeg must be on the `PATH` for `convert`. No new Python dependency.
