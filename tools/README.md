# Yarkie Tools

![Tools PR Checks](https://github.com/gotofritz/yarkie/actions/workflows/tools-pr.yml/badge.svg)
![Tools Main QA](https://github.com/gotofritz/yarkie/actions/workflows/tools-main.yml/badge.svg)
![Tools Coverage](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fgotofritz%2Fyarkie%2Fmain%2Ftools%2FMakefile&search=COVERAGE_MIN%20%3A%3D%20(%5Cd%2B)&replace=%E2%89%A5%20%241%25&label=coverage&color=brightgreen)

Yarkie Tools is a collection of helper scripts and setup utilities designed to streamline tasks related to the Yarkie project.

## Current Status

The project is undergoing architectural cleanup to improve modularity and maintainability. See [docs/project-plan.md](docs/project-plan.md) for the detailed refactoring plan.

**Recent improvements:**

- ✅ Modernized project structure with `src/` layout
- ✅ Replaced mypy with ty for type checking
- ✅ Added GitHub Actions workflow for automated QA checks
- ✅ Unified configuration using Pydantic-based settings

## Current Status

The project is undergoing architectural cleanup to improve modularity and maintainability. See [docs/project-plan.md](docs/project-plan.md) for the detailed refactoring plan.

**Recent improvements:**

- ✅ Modernized project structure with `src/` layout
- ✅ Replaced mypy with ty for type checking
- ✅ Added GitHub Actions workflow for automated QA checks
- ✅ Unified configuration using Pydantic-based settings

## Table of Contents

- [Description](#description)
- [Installation](#installation)
- [Usage](#usage)
- [Tasks](#tasks)
- [Contributing](#contributing)
- [License](#license)

## Description

The Yarkie Tools project provides a set of command-line utilities and scripts to assist in various aspects of the Yarkie project. It includes functionalities for managing data, handling playlists, and incorporating testing and linting tools.

## Installation

To set up Yarkie Tools, follow these steps:

1. Clone the repository to your local machine:

   ```bash
   git clone https://github.com/gotofritz/yarkie.git
   ```

2. Navigate to the project directory:

   ```bash
   cd yarkie
   ```

3. Create a virtual environment and activate it:

   ```bash
   uv sync
   source .venv/bin/activate  # On Windows, use `venv\Scripts\activate`
   ```

## Usage

Run `uv run tools playlist refresh` in `tools/` to refresh enabled playlists,
starting with the one refreshed longest ago. Each playlist's timestamp is
saved when its refresh finishes. If you interrupt a run, repeat the command
to process the unfinished playlists before revisiting the completed ones.
To choose the order yourself, pass the playlist IDs after `refresh`.

Yarkie Tools provides a command-line interface (CLI) for executing various tasks. Here are some common commands:

- Run linting and tests:

  ```bash
  make qa
  ```

- Run specific linting tasks (ruff and ty):

  ```bash
  make lint
  make typecheck
  ```

- Run tests:

  ```bash
  make test
  ```

Run these in `tools/`. `make help` lists every target.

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

## Tasks

The tasks every Python repository shares (linting, testing, code formatting, and more) are in `mk/`, kept in step by [frip](https://github.com/gotofritz/fripouille). What only this project needs goes in the [Makefile](Makefile).

## Contributing

Contributions are welcome! If you find issues or have suggestions for improvements, please open an issue or submit a pull request.

## License

This project is licensed under the [MIT License](LICENSE).
