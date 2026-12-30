# video-conversion Specification

## Purpose

Lets the user turn one or more downloaded videos into files of another format, at a path they
choose, without touching the library.

## Requirements

### Requirement: Convert a video
The system SHALL accept `tools video convert -i X Y.{ext}`, select a video from X, and write it to
the path Y in the format that `ext` names.

#### Scenario: Convert to audio
- **WHEN** the user runs `tools video convert -i yv3dtaM_x3U song.mp3`
- **THEN** `song.mp3` holds the audio of that video as MP3, and the command prints its path

#### Scenario: Output path missing
- **WHEN** the user leaves out the output path
- **THEN** the command exits with a usage error

### Requirement: Take videos from a pipe
Without `-i`, the system SHALL read video ids from standard input, one per line, using the text
before the first tab. With `-i`, it SHALL ignore standard input.

#### Scenario: One video piped in
- **WHEN** the user runs `tools video search --title watermelon | tools video convert /tmp/watermelon-man.mp3` and one video matches
- **THEN** that video is converted without a prompt

#### Scenario: Several videos piped in
- **WHEN** the search finds four videos and the output path has no placeholder
- **THEN** the four are shown as a numbered list, and the answer is read from the terminal, not from the pipe

#### Scenario: Plain ids
- **WHEN** the lines hold only ids
- **THEN** they are accepted in the same way

#### Scenario: Nothing piped in
- **WHEN** standard input is a pipe that holds no ids
- **THEN** the command exits with an error saying that there is no video to convert

#### Scenario: Unknown id
- **WHEN** an id is not in the library
- **THEN** the command names it on standard error and carries on with the others, or exits with an error if none is left

#### Scenario: No input at all
- **WHEN** the user gives no `-i` and standard input is a terminal
- **THEN** the command exits with a usage error

### Requirement: Select the video by id or title
The system SHALL treat X as a video id first, and as a piece of the title only when no video has
exactly that id. Titles match as the `video-search` capability describes, which leaves out deleted
videos, and only videos whose file is on disk are considered.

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

#### Scenario: Matching video is deleted
- **WHEN** a title contains X but the video is marked as deleted
- **THEN** that video is not offered

#### Scenario: Id of a deleted video
- **WHEN** X, or an id that was piped in, is the id of a deleted video whose file is on disk
- **THEN** that video is converted, because an id names one video and searches for nothing

#### Scenario: Piped video has no file
- **WHEN** the file of a video that was piped in is not on disk
- **THEN** the command names it on standard error and carries on with the others, or exits with an error if none is left

#### Scenario: Nothing matches
- **WHEN** no id or title matches
- **THEN** the command exits with an error saying that no video was found

### Requirement: Choose from a numbered list
When there are several videos and the output path has no placeholder, the system SHALL list the
first nine, ordered by title, one per line with a number, and ask the user to pick one.

#### Scenario: Pick a number
- **WHEN** four videos match and the user enters `2`
- **THEN** the second video in the list is selected

#### Scenario: More than nine match
- **WHEN** twelve videos match
- **THEN** nine are listed, and the last line says that there are three more and invites the user to type more text to narrow the list

#### Scenario: Quit
- **WHEN** the user enters `q` or nothing at the list
- **THEN** the command stops without converting anything

#### Scenario: No terminal to ask
- **WHEN** several videos match and there is no terminal, as in a scheduled job
- **THEN** the command exits with an error saying to narrow the search or use `{title}` or `{id}` in the output path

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

### Requirement: Convert every video found
When the name of the output file contains `{title}` or `{id}`, the system SHALL convert every
video found, one after the other and without a list, and put each video's own title or id in the
name.

#### Scenario: Several videos
- **WHEN** three videos are found and the output path is `/tmp/{title}.mp3`
- **THEN** `/tmp` holds three MP3 files named after the three titles, and the command prints their paths

#### Scenario: With -i
- **WHEN** the user runs `tools video convert -i watermelon '/tmp/{id}.mp3'` and three titles match
- **THEN** all three are converted without a prompt

#### Scenario: Placeholder in the folder
- **WHEN** the output path is `/tmp/{title}/song.mp3`
- **THEN** the command exits with an error saying that placeholders belong in the file name

### Requirement: Make safe, distinct file names
The system SHALL turn each title into a valid file name in the output folder, and give two videos
in one run different names.

#### Scenario: Title has a slash
- **WHEN** the title is `AC/DC live` and the output path is `/tmp/{title}.mp3`
- **THEN** the file is `/tmp/AC_DC live.mp3`

#### Scenario: Title is too long
- **WHEN** the name would be longer than the 255 bytes that file systems allow
- **THEN** the title is cut to fit, and the extension is kept

#### Scenario: Names clash
- **WHEN** two videos would get the same name, ignoring case
- **THEN** each of the two gets its id added, as in `Watermelon Man [yv3dtaM_x3U].mp3`

### Requirement: Carry on after a failure
When it converts every video found, the system SHALL carry on if one fails, name the failed videos
at the end, and exit with an error status if there were any.

#### Scenario: One of three fails
- **WHEN** ffmpeg fails on the second of three videos
- **THEN** the first and third are converted, the second is named with ffmpeg's message, and the exit status is not zero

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
The system SHALL ask before it replaces an existing output file, or skip that file when the output
path has a placeholder. It SHALL never write over a video that it is converting.

#### Scenario: Overwrite declined
- **WHEN** Y exists and the user declines to replace it
- **THEN** the command stops and Y is unchanged

#### Scenario: Overwrite accepted
- **WHEN** Y exists and the user agrees to replace it
- **THEN** Y holds the converted video

#### Scenario: File exists for one of several
- **WHEN** the output path is `/tmp/{title}.mp3` and the file for one of three videos exists
- **THEN** that file is unchanged and named as skipped, and the other two are converted

#### Scenario: No terminal to confirm
- **WHEN** Y exists, the path has no placeholder and there is no terminal
- **THEN** the command exits with an error and Y is unchanged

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
