# Design

## Context

See proposal.md for the motivation. What shapes the approach:

- `video search` calls `VideoRepository.get_videos`, which filters by downloaded and deleted
  status. It prints a count, then indented lines with status flags, which are awkward to parse.
- `VideosTable.video_file` holds the path of the downloaded file. The file may since have gone.
- `prompt_numbered_choice` in `commands/helpers.py` already prints a numbered list and accepts a
  number, free text or `q`.

## Goals / Non-Goals

**Goals:**

- `search` and `convert` find videos with the same code, so they cannot disagree on what matches.

**Non-Goals:**

- Making `video search` interactive, or changing what it shows on screen.
- Running several ffmpeg processes at once. ffmpeg already uses several cores.

## Decisions

### One search, used by both commands

```
commands/video/search.py ------------------+
          :                                v
          : ids, by pipe              VideoSearchService --> VideoRepository.get_videos
          v                                ^                 (new: id and title filters)
commands/video/convert.py -----------------+
          |
          +--> picker.py                (list, prompt, narrow)
          +--> output_names.py          (placeholders, safe and distinct names)
          +--> VideoConversionService   (ffmpeg)
```

`get_videos` gets the id and title filters. `VideoSearchService` calls it for `video search`, and
adds what `convert` needs: id first, then title, a lookup of piped ids, and only files on disk.
`video search` moves to the service because commands should not call repositories.

`picker.py` prompts and returns a `Video` or nothing. It narrows the videos it was given, so it
works the same for `-i` and for a pipe. `VideoConversionService` converts one source path to one
output path, and `convert` loops over it.

Alternative: `convert` runs its own title query. Two queries could then drift apart.

### The output path decides between one video and all

A search is allowed to find many videos, so `search` never limits them. A plain output path can
hold one video, so `convert` asks which. A path with `{title}` or `{id}` can hold them all, so it
does not ask.

Alternative: an `--all` flag. It would still need a rule for naming the files.

### `video search` prints plain lines when piped

It checks whether standard output is a terminal, as `ls` and `git` do. The id comes first and a tab
ends it, so `cut -f1` works too. Click's test runner is not a terminal, so the existing
`test_search.py` tests need a fixture that says it is.

Alternative: a `--plain` flag. The pipe would then fail for anyone who forgets it.

### Read answers from `/dev/tty`

In a pipe, standard input holds the ids. `convert` reads them to the end, then opens `/dev/tty`
for the list and for the overwrite question. If it cannot be opened, there is nobody to ask, and
the command stops with an error. This covers macOS and Linux, not Windows.
ffmpeg gets no standard input, so that it cannot swallow either.

### Skip existing files when converting them all

A question for each file would interrupt a long run. Skipping also makes it cheap to run the same
command again after a failure.

### `VideoSearchService.search` leaves out deleted videos

The default is in the service, so `video search` and the title search of `convert` share it.
`get_videos` in the repository still returns every video by default. A lookup by id in `convert`
is not a search, so `video search --deleted 1 | video convert` works.

### `--full` reads a `VideoRow`

`Video` has no `discogs_track_id` or `is_tune`. Adding them there would be a trap: `add_video` and
the sync write a `Video` back whole, and would reset both. `get_videos` therefore returns a
subclass, `VideoRow`, that has them.

In a pipe the fields are separated by tabs, with the id first, so `convert` can still read them.
JSON would be easier to read for other tools, but `convert` would have to know both forms.

### Match titles in Python

SQLite's `LIKE` and `lower()` ignore case only for ASCII letters, so `ÉTUDE` would not find
`Étude`. `get_videos` therefore compares titles in Python with `str.casefold`, after the other
filters, and applies the limit last. The library holds one person's videos, so reading the titles
is cheap. The picker narrows its list with the same function.

Alternative: register a Python function with SQLite. It does the same work with more code.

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
- [A broad search with `{title}` converts many videos] → The command says how many before it
  starts, and Ctrl-C keeps the finished files.
- [The shell can expand `{title}`] → Common shells leave a single word in braces alone. The examples
  quote it anyway.
- [An ffmpeg build without the `lavfi` input would fail the check for every format] → The error
  includes ffmpeg's own message.
- [Image and subtitle formats such as PNG and SRT fail the check, though ffmpeg knows them] →
  Accepted: a whole video cannot be converted to them. The error includes ffmpeg's own message.
