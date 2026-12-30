# Design

## Context

See proposal.md for the motivation. What shapes the approach:

- `video` is a click group. An output path given straight after it would be read as the name of a
  subcommand.
- `VideoRepository.get_videos` cannot filter by title. `VideosTable.video_file` holds the path of
  the downloaded file.
- `prompt_numbered_choice` in `commands/helpers.py` already prints a numbered list and accepts a
  number, free text or `q`.

## Goals / Non-Goals

**Goals:**

- Finding and picking a video can move to a command of its own without changing its code.

**Non-Goals:**

- Adding that command, or changing `video search`.

## Decisions

### Keep selection and conversion apart

```
commands/video/convert.py ----> commands/video/picker.py ----> VideoSearchService
          |                     (list, prompt, narrow)         (id, then title)
          |                                                           |
          +-------------------> VideoConversionService         VideoRepository
                                (ffmpeg)                       (title query)
```

`VideoSearchService` finds videos and does not prompt. `picker.py` prompts and returns a `Video`
or nothing. Neither knows about ffmpeg, so a later search command can call either one.
`VideoConversionService` takes a source path and an output path, and knows nothing about searching.

Alternative: extend `video search`. It prints and does not return a choice, and its filters serve
another purpose.

### Route `video -i` to a `convert` subcommand

A small `click.Group` subclass puts `convert` in front of the arguments when they start with `-i`
or `--input`. `tools video convert -i X Y` therefore works too, and gives the command its own help.

Alternative: put the option and the output argument on the group. The argument would then swallow
`search` and `delete`.

### Match titles with `instr`

SQLite's `LIKE` ignores the case of ASCII letters and gives `%` and `_` a meaning. `instr` does
neither. There is one `instr` condition for each text entered.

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
