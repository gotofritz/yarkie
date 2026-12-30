# Spec Delta

## Purpose

Lets a command find one downloaded video from an id or part of its title, asking the user to
choose when several videos match.

## ADDED Requirements

### Requirement: Match by id first
The system SHALL treat the search text as a video id first, and search titles only when no video
has exactly that id.

#### Scenario: Text is an id
- **WHEN** the text equals the id of a downloaded video
- **THEN** that video is selected without a prompt, even if titles contain the same text

#### Scenario: Id has no file
- **WHEN** the text equals the id of a video whose file is not on disk
- **THEN** the command exits with an error saying that the video has no file on disk

### Requirement: Match by title
The system SHALL match the text literally and case-sensitively against any part of the title, and
consider only videos whose file is on disk.

#### Scenario: Case differs
- **WHEN** the text is `blue` and the only similar title is `Blue in Green`
- **THEN** that video does not match

#### Scenario: Text has wildcard characters
- **WHEN** the text is `100%`
- **THEN** only titles that contain `100%` match

#### Scenario: Matching video has no file
- **WHEN** a title contains the text but the video's file is not on disk
- **THEN** that video is not offered

#### Scenario: One title matches
- **WHEN** exactly one video matches
- **THEN** it is selected without a prompt

#### Scenario: Nothing matches
- **WHEN** no id or title matches
- **THEN** the command exits with an error saying that no video was found

### Requirement: Choose from a numbered list
When several videos match, the system SHALL list the first nine, ordered by title, one per line
with a number, and ask the user to pick one.

#### Scenario: Pick a number
- **WHEN** four videos match and the user enters `2`
- **THEN** the second video in the list is selected

#### Scenario: More than nine match
- **WHEN** twelve videos match
- **THEN** nine are listed, and the last line says that there are three more and invites the user to type more text to narrow the list

#### Scenario: Quit
- **WHEN** the user enters `q` or nothing at the list
- **THEN** the command stops without selecting a video

### Requirement: Narrow the list
The system SHALL treat any other text entered at the list as a further filter. A video stays only
if its title contains every text entered so far.

#### Scenario: Several still match
- **WHEN** the user searched for `Miles` and enters `live`
- **THEN** the list is shown again with only the titles that contain both `Miles` and `live`

#### Scenario: One still matches
- **WHEN** the further text leaves one video
- **THEN** that video is selected

#### Scenario: Nothing still matches
- **WHEN** the further text leaves no video
- **THEN** the command says so and shows the previous list again

#### Scenario: Number outside the list
- **WHEN** four videos are listed and the user enters `1959`
- **THEN** `1959` is used as a further filter
