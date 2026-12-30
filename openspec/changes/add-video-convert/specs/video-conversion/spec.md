# Spec Delta

## Purpose

Lets the user pick a downloaded video and turn it into a file of another format, at
a path they choose, without touching the library.

## ADDED Requirements

### Requirement: Convert a video
The system SHALL accept `tools video convert -i X Y.{ext}`, select a video from X, and write it to
the path Y in the format that `ext` names.

#### Scenario: Convert to audio
- **WHEN** the user runs `tools video convert -i yv3dtaM_x3U song.mp3`
- **THEN** `song.mp3` holds the audio of that video as MP3, and the command prints its path

#### Scenario: Argument missing
- **WHEN** the user leaves out `-i X` or the output path
- **THEN** the command exits with a usage error

### Requirement: Select the video by id or title
The system SHALL treat X as a video id first, and as a piece of the title only when no video has
exactly that id. Titles match as the `video-search` capability describes, and only videos whose
file is on disk are considered.

#### Scenario: X is an id
- **WHEN** X equals the id of a downloaded video
- **THEN** that video is selected without a prompt, even if titles contain the same text

#### Scenario: Id has no file
- **WHEN** X equals the id of a video whose file is not on disk
- **THEN** the command exits with an error saying that the video has no file on disk

#### Scenario: One title matches
- **WHEN** X is no id and exactly one title with a file on disk contains it
- **THEN** that video is selected without a prompt

#### Scenario: Matching video has no file
- **WHEN** a title contains X but the video's file is not on disk
- **THEN** that video is not offered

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
- **THEN** the command stops without converting anything

### Requirement: Narrow the list
The system SHALL treat any other text entered at the list as a further filter. A video stays only
if its title contains every text entered so far.

#### Scenario: Several still match
- **WHEN** X was `Miles` and the user enters `live`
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

### Requirement: Refuse unsupported formats
The system SHALL check that ffmpeg can write the output format before it searches for the video,
and exit with an error message if it cannot.

#### Scenario: Unknown extension
- **WHEN** the output is `song.xyz`
- **THEN** the command exits with an error that names `xyz`, shows no list and writes nothing

#### Scenario: No extension
- **WHEN** the output is `song`
- **THEN** the command exits with an error saying that the output needs an extension

#### Scenario: ffmpeg not installed
- **WHEN** ffmpeg is not on the `PATH`
- **THEN** the command exits with an error saying that ffmpeg is required

### Requirement: Protect existing files
The system SHALL ask before it replaces an existing output file, and never write over the video it
is converting.

#### Scenario: Overwrite declined
- **WHEN** Y exists and the user declines to replace it
- **THEN** the command stops and Y is unchanged

#### Scenario: Overwrite accepted
- **WHEN** Y exists and the user agrees to replace it
- **THEN** Y holds the converted video

#### Scenario: Output is the source
- **WHEN** Y is the selected video's own file
- **THEN** the command exits with an error and the file is unchanged

#### Scenario: Output folder missing
- **WHEN** the folder of Y does not exist
- **THEN** the command exits with an error that names the folder

### Requirement: Leave nothing behind on failure
If ffmpeg fails, the system SHALL exit with an error that includes ffmpeg's message, and leave no
partial file at Y.

#### Scenario: Conversion fails
- **WHEN** ffmpeg stops with an error during the conversion
- **THEN** the command shows the error, and Y is absent or, if it existed, unchanged

### Requirement: Leave the library unchanged
The system SHALL NOT change the source video or the database.

#### Scenario: After a conversion
- **WHEN** a conversion succeeds
- **THEN** the source file and the video's database record are the same as before
