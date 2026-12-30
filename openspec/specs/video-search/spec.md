# video-search Specification

## Purpose

Lets the user, and other commands, find videos in the library by their id or by pieces of their
title.

## Requirements

### Requirement: Search by id
The system SHALL accept `--id` on `tools video search` and list only the video with exactly that
id.

#### Scenario: Id exists
- **WHEN** the user runs `tools video search --id yv3dtaM_x3U` and that video is in the library
- **THEN** only that video is listed

#### Scenario: Id does not exist
- **WHEN** no video has that id
- **THEN** the command says that no videos were found

### Requirement: Search by title
The system SHALL accept `--title` on `tools video search` and list only videos whose title
contains that text, matched literally and ignoring case.

#### Scenario: Case differs
- **WHEN** the text is `blue` and a title is `Blue in Green`
- **THEN** that video is listed

#### Scenario: Case differs in an accented letter
- **WHEN** the text is `ÉTUDE` and a title is `Étude no. 1`
- **THEN** that video is listed

#### Scenario: Text has wildcard characters
- **WHEN** the text is `100%`
- **THEN** only videos whose title contains `100%` are listed

#### Scenario: Several texts
- **WHEN** the user runs `tools video search --title Miles --title live`
- **THEN** only videos whose title contains both `Miles` and `live` are listed

### Requirement: Combine filters
The system SHALL list only the videos that match every option given, and apply `--limit` after the
other options.

#### Scenario: Title and downloaded
- **WHEN** the user runs `tools video search --title Miles --downloaded 1`
- **THEN** only downloaded videos whose title contains `Miles` are listed

#### Scenario: Title and limit
- **WHEN** the user runs `tools video search --title Miles --limit 2` and three titles match
- **THEN** two of those three are listed

#### Scenario: No new options
- **WHEN** the user runs `tools video search` without `--id` or `--title`
- **THEN** it lists every video that is not marked as deleted

### Requirement: Leave out deleted videos
The system SHALL leave out videos that are marked as deleted, whatever the other options, unless
the user gives `--deleted 1`, which lists only deleted videos.

#### Scenario: Deleted video matches
- **WHEN** the user runs `tools video search` with an `--id` or `--title` that matches a deleted video
- **THEN** that video is not listed

#### Scenario: Deleted videos asked for
- **WHEN** the user runs `tools video search --title Miles --deleted 1`
- **THEN** only deleted videos whose title contains `Miles` are listed

### Requirement: Print plain lines to a pipe
When its output is not a terminal, `tools video search` SHALL print one line per video, with the
id, a tab and the title, and nothing else. Messages go to standard error.

#### Scenario: Output is piped
- **WHEN** two videos match and the output goes to another command
- **THEN** that command receives exactly two lines, each with an id, a tab and a title

#### Scenario: Nothing found
- **WHEN** no video matches and the output goes to another command
- **THEN** that command receives no lines, and the message that no videos were found goes to standard error

#### Scenario: Title has a tab or line break
- **WHEN** a title contains a tab or a line break
- **THEN** it is printed as a space, so that each video stays on one line

#### Scenario: Output is a terminal
- **WHEN** the output is a terminal
- **THEN** the count, titles and status flags are shown as before this change
