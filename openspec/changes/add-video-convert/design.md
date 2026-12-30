# Design

## Context

See proposal.md for the motivation. What shapes the approach:

- `video search` calls `VideoRepository.get_videos`, which filters by downloaded and deleted
  status. It prints its results and asks nothing, so it can be used in a pipe.
- `VideosTable.video_file` holds the path of the downloaded file. The file may since have gone.
- `prompt_numbered_choice` in `commands/helpers.py` already prints a numbered list and accepts a
  number, free text or `q`.

## Goals / Non-Goals

**Goals:**

- `search` and `convert` find videos with the same code, so they cannot disagree on what matches.

**Non-Goals:**

- Making `video search` interactive, or changing how it prints its results.

## Decisions

### One search, used by both commands

```
commands/video/search.py ------------------+
                                           v
commands/video/convert.py --> picker.py --> VideoSearchService --> VideoRepository.get_videos
          |                   (list, prompt, narrow)                (new: id and title filters)
          |
          +-----------------> VideoConversionService --> ffmpeg
```

`get_videos` gets the id and title filters. `VideoSearchService` calls it for `video search`, and
adds what `convert` needs: id first, then title, and only files on disk. `video search` moves to
the service because commands should not call repositories.

`picker.py` prompts and returns a `Video` or nothing. It knows nothing about ffmpeg, so another
command can use it. `VideoConversionService` takes a source path and an output path, and knows
nothing about searching.

Alternative: `convert` runs its own title query. Two queries could then drift apart.

### Match titles with `instr`

SQLite's `LIKE` ignores the case of ASCII letters and gives `%` and `_` a meaning. `instr` does
neither. There is one `instr` condition for each text.

### Ask ffmpeg whether it can write the format

The service converts a tenth of a second of generated picture and sound to a file with the wanted
extension, in a temporary folder. If ffmpeg fails, the format is not supported.

Alternatives: a fixed list of extensions goes out of date and ignores what the local build has.
`ffmpeg -muxers` lists format names, not extensions: `.mkv` is `matroska` there.

### Write to a temporary file, then rename

ffmpeg writes to a temporary file in the folder of Y, which replaces Y only on success. An
existing Y survives a failed or interrupted conversion.

### Let ffmpeg choose the codecs

No codec options are passed: ffmpeg picks its defaults for the extension.

## Risks / Trade-offs

- [ffmpeg re-encodes even when copying the streams would do, for example MP4 to MKV, which is
  slower and loses some quality] → Accepted for now; an option can be added later.
- [An ffmpeg build without the `lavfi` input would fail the check for every format] → The error
  includes ffmpeg's own message.
- [Image and subtitle formats such as PNG and SRT fail the check, though ffmpeg knows them] →
  Accepted: a whole video cannot be converted to them. The error includes ffmpeg's own message.
