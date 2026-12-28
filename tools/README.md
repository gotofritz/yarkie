# Yarkie Tools

![Tools PR Checks](https://github.com/gotofritz/yarkie/actions/workflows/tools-pr.yml/badge.svg)
![Tools Main QA](https://github.com/gotofritz/yarkie/actions/workflows/tools-main.yml/badge.svg)
![Tools Coverage](https://raw.githubusercontent.com/gotofritz/yarkie/badges/tools/coverage.svg)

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

## Tasks

The tasks every Python repository shares (linting, testing, code formatting, and more) are in `mk/`, kept in step by [frip](https://github.com/gotofritz/fripouille). What only this project needs goes in the [Makefile](Makefile).

## Contributing

Contributions are welcome! If you find issues or have suggestions for improvements, please open an issue or submit a pull request.

## License

This project is licensed under the [MIT License](LICENSE).
