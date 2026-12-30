# Spec Delta

## Purpose

Lets the user, and other commands, find videos in the library by their id or by pieces of their
title.

## ADDED Requirements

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
contains that text, matched literally and case-sensitively.

#### Scenario: Case differs
- **WHEN** the text is `blue` and the only similar title is `Blue in Green`
- **THEN** that video is not listed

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
- **THEN** it lists the same videos as before this change
