# yarkie user guide

How to install yarkie, fill it with your playlists, and use what is in it. The command is
called `tools`; `tools --help`, and `--help` after any command, says what it takes.

## Contents

- [Install](#install)
- [First steps](#first-steps)
- [Everyday tasks](#everyday-tasks)
  - [Keep playlists up to date](#keep-playlists-up-to-date)
  - [Find videos](#find-videos)
  - [Convert videos](#convert-videos)
  - [Add details from Discogs](#add-details-from-discogs)
  - [Delete videos](#delete-videos)
  - [Match the database to the files](#match-the-database-to-the-files)
- [Settings](#settings)

## Install

You need:

- [uv](https://docs.astral.sh/uv/), which brings the right Python (3.13 or newer)
- [ffmpeg](https://ffmpeg.org) on your `PATH`, to put downloads together and to convert them
- [Node.js](https://nodejs.org) at `/opt/homebrew/bin/node`, which is where Homebrew puts it on a
  Mac with Apple silicon. yt-dlp uses it, and the path cannot be changed yet

```bash
git clone https://github.com/gotofritz/yarkie.git
cd yarkie/tools
uv tool install --with faker --with polyfactory .
tools --version
```

If `tools` is not found, run `uv tool update-shell` and open a new terminal.

The two `--with` are needed for now, and yarkie does not make its database yet either
([#117](https://github.com/gotofritz/yarkie/issues/117)). Make an empty one once, in
`yarkie/tools`:

```bash
uv run python - <<'PY'
from sqlalchemy import create_engine
from tools.config.app_config import YarkieSettings
from tools.orm.schema import Base

path = YarkieSettings().db_path
path.parent.mkdir(parents=True, exist_ok=True)
Base.metadata.create_all(create_engine(f"sqlite:///{path}"))
PY
```

It adds the tables that are missing, and leaves the ones that are there alone.

## First steps

Give yarkie the id of a public playlist, which is the part after `list=` in its address on YouTube:

```bash
tools playlist refresh PLZ6Ih9wLHQ2ERz4K8fHzyvvdxG0pxlMQL
```

It records the playlist and its videos, and downloads each video and its thumbnail. That takes a
while. Then look at what you have:

```bash
tools video search
```

Everything is in `~/.yarkie`: the database in `db/`, the videos in `videos/` and the thumbnails in
`thumbnails/`.

## Everyday tasks

### Keep playlists up to date

```bash
tools playlist refresh                 # every playlist you have
tools playlist refresh PLAYLIST_ID     # one, or several ids
tools playlist disable PLAYLIST_ID     # leave it out when all are refreshed
tools playlist delete PLAYLIST_ID      # forget it
```

A refresh downloads only what you do not have yet. `delete` removes the playlist and its list of
videos from the database, without asking. The videos stay.

### Find videos

`tools video search` lists videos by id, by text in the title, or by status. `--title` ignores case,
and you can repeat it to narrow the results:

```bash
tools video search --id yv3dtaM_x3U
tools video search --title miles --title live --downloaded 1
```

It leaves out videos marked as deleted. `--deleted` lists only those.

`--full` shows every field of each video, including `video_file`, the path of its file.

When you pipe its output, each video is one line: its id, a tab and its title. With `--full` the
line has every field, separated by tabs, in this order: `id`, `title`, `description`, `uploader`,
`duration`, `upload_date`, `width`, `height`, `video_file`, `thumbnail`, `deleted`,
`discogs_track_id`, `last_updated`, `downloaded`, `is_tune`. To get only the paths:

```bash
tools video search --title miles --full | cut -f 9
```

### Convert videos

`tools video convert` turns a downloaded video into another format, which it takes from the
extension of the output file. It needs [ffmpeg](https://ffmpeg.org) on your `PATH`.

```bash
# By id, or by text in the title
tools video convert -i yv3dtaM_x3U /tmp/so-what.mp3
tools video convert -i watermelon /tmp/watermelon-man.mp3

# From a search
tools video search --title watermelon | tools video convert /tmp/watermelon-man.mp3

# Every video that is found, one file each
tools video search --title watermelon | tools video convert '/tmp/{title}.mp3'
```

If several videos are found, it lists up to nine and asks for one. Type its number, or more text to
narrow the list. With `{title}` or `{id}` in the file name it converts them all instead, and skips
files that exist already.

### Add details from Discogs

yarkie can find the music in your videos on [Discogs](https://www.discogs.com) and keep the
release, the artists and the track. It needs a token, in [`DISCOGS_TOKEN`](#settings).

```bash
tools discogs postprocess            # every video that has no details yet, one after another
tools discogs postprocess --random   # the same, in random order
tools discogs update yv3dtaM_x3U     # one video, by its id
```

For each video it shows what it found, and you choose the release, the artists and the track.

### Delete videos

```bash
tools video delete yv3dtaM_x3U               # with its video file and thumbnail
tools video delete yv3dtaM_x3U --no-files    # from the database only
```

It does not ask first, and files that are deleted are gone.

### Match the database to the files

If you moved or restored files in `~/.yarkie` by hand, this brings the database up to date:

```bash
tools db sync-local
tools db sync-local --download    # download the videos whose file is missing
```

## Settings

Each is an environment variable, or a line in a `.env` file in the folder you run `tools` from.

| Variable | Default | What it is |
|---|---|---|
| `DISCOGS_TOKEN` | none | your token, from [Discogs' developer settings](https://www.discogs.com/settings/developers) |
| `DB_PATH` | `~/.yarkie/db/yarkie.db` | the database |
| `DOWNLOAD_PATH` | `~/.yarkie/tmp` | where a video is while it downloads |
| `VIDEO_EXT` | `mp4` | the format videos are kept in |
| `THUMBNAIL_EXT` | `webp` | the ending of thumbnail files |
