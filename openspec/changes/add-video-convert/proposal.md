# Proposal

## Why

Downloaded videos are kept as MP4 files named after their YouTube id. To use one elsewhere, for
example as an MP3, you have to look up its id, find the file and run ffmpeg by hand.

## What Changes

- Add `tools video -i X Y.{ext}`: convert the downloaded video X with ffmpeg and write it to the
  path Y, in the format its extension names.
- X is a video id, or a case-sensitive piece of the title. If several titles match, the command
  lists up to nine and asks which one; typing more text narrows the list.
- Stop with an error message if ffmpeg cannot write the format.
- Finding and picking a video is a capability of its own, so that it can later become a separate
  command.
- Set up OpenSpec in this repository (`openspec/`). This is its first change.

Out of scope: the separate search command, converting several videos at once, choosing codecs or
quality, and recording converted files in the database.

## Capabilities

### New Capabilities

- `video-selection`: find one downloaded video by id or by title, asking when several match.
- `video-conversion`: convert a downloaded video to another file format.

### Modified Capabilities

None.

## Impact

- `tools/src/tools/commands/video/`: a new command, and `-i` on the `video` group. `video search`
  and `video delete` do not change.
- A new title query in the video repository, and two new services. No database migration.
- ffmpeg must be on the `PATH`. No new Python dependency.
