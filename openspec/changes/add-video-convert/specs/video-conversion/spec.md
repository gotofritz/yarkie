# Spec Delta

## Purpose

Lets the user turn a downloaded video into a file of another format, at a path they choose,
without touching the library.

## ADDED Requirements

### Requirement: Convert a video
The system SHALL accept `tools video -i X Y.{ext}`, select a video from X as the
`video-selection` capability describes, and write it to the path Y in the format that `ext` names.

#### Scenario: Convert to audio
- **WHEN** the user runs `tools video -i yv3dtaM_x3U song.mp3`
- **THEN** `song.mp3` holds the audio of that video as MP3, and the command prints its path

#### Scenario: Other video commands
- **WHEN** the user runs `tools video search` or `tools video delete`
- **THEN** they work as before

#### Scenario: Output path missing
- **WHEN** the user runs `tools video -i yv3dtaM_x3U`
- **THEN** the command exits with a usage error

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
