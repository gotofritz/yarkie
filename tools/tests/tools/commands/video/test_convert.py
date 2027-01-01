"""Tests for the video convert command."""

from collections.abc import Callable, Iterator
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import MagicMock, patch

import click
import pytest
from click.testing import CliRunner, Result

from tools.cli import cli
from tools.models.models import Video
from tools.services.video_conversion_service import ConversionError, VideoConversionService

MODULE = "tools.commands.video.convert"


@pytest.fixture
def library(tmp_path: Path) -> Iterator[Callable[..., Video]]:
    """Fake the library, and provide a function that adds a video to it."""
    videos: dict[str, Video] = {}
    folder = tmp_path / "library"
    folder.mkdir()

    def add(video_id: str, title: str, *, on_disk: bool = True, deleted: bool = False) -> Video:
        file = folder / f"{video_id}.mp4"
        if on_disk:
            file.write_text(f"original {video_id}")
        videos[video_id] = Video(id=video_id, title=title, video_file=str(file), deleted=deleted)
        return videos[video_id]

    with patch("tools.cli.create_video_repository") as mock_factory:
        repository = mock_factory.return_value
        repository.get_video_by_id.side_effect = lambda *, video_id: videos.get(video_id)
        repository.get_videos.side_effect = lambda *, titles, deleted, **_: [
            video
            for video in videos.values()
            if video.title_contains(titles) and deleted in (None, video.deleted)
        ]
        yield add


@pytest.fixture(autouse=True)
def converter() -> Iterator[MagicMock]:
    """Fake the conversion: the output says what it was made from."""
    service = MagicMock(spec=VideoConversionService)
    service.convert.side_effect = lambda *, source, output: output.write_text(
        source.read_text().replace("original", "converted")
    )
    with patch(f"{MODULE}.create_video_conversion_service", return_value=service):
        yield service


@pytest.fixture(autouse=True)
def terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Take answers from the test's input, as if it were a terminal."""
    monkeypatch.setattr(f"{MODULE}.answers_from_terminal", lambda **_: nullcontext())


@pytest.fixture
def no_terminal(monkeypatch: pytest.MonkeyPatch, terminal: None) -> None:
    """Have nobody to ask."""

    def stop(*, error: str) -> None:
        raise click.ClickException(error)

    monkeypatch.setattr(f"{MODULE}.answers_from_terminal", stop)


@pytest.fixture
def convert(runner: CliRunner) -> Callable[..., Result]:
    """Provide a function that runs the command."""

    def run(*args: str, stdin: str = "") -> Result:
        return runner.invoke(cli, ["video", "convert", *args], input=stdin)

    return run


def test_help(convert) -> None:
    """Verify help displays with --help and -h."""
    for option in ("--help", "-h"):
        result = convert(option)
        assert result.exit_code == 0
        assert "Usage:" in result.output


def test_convert_id_writes_the_output_and_prints_its_path(convert, library) -> None:
    """Should convert the video with that id, and leave the original alone."""
    video = library("abc", "So What")
    library("def", "The abc song")

    result = convert("-i", "abc", "song.mp3")

    assert result.exit_code == 0, result.output
    assert Path("song.mp3").read_text() == "converted abc"
    assert result.stdout == "song.mp3\n"
    assert Path(video.video_file).read_text() == "original abc"


def test_convert_changes_nothing_in_the_database(convert, library) -> None:
    """Should only read from the repository."""
    library("abc", "So What")

    with patch("tools.cli.create_video_repository") as mock_factory:
        repository = mock_factory.return_value
        repository.get_video_by_id.return_value = library("abc", "So What")
        convert("-i", "abc", "song.mp3")

    assert {name for name, *_ in repository.method_calls} == {"get_video_by_id"}


def test_convert_title_in_any_case_converts_the_only_match(convert, library) -> None:
    """Should not ask when one title matches."""
    library("abc", "Watermelon Man")
    library("def", "Watermelon Man (no file)", on_disk=False)

    result = convert("-i", "watermelon", "song.mp3")

    assert result.exit_code == 0, result.output
    assert Path("song.mp3").read_text() == "converted abc"


def test_convert_title_of_deleted_video_is_not_offered(convert, library) -> None:
    """Should leave deleted videos out, as a search does."""
    library("abc", "Watermelon Man")
    library("def", "Watermelon Man (deleted)", deleted=True)

    result = convert("-i", "watermelon", "song.mp3")

    assert result.exit_code == 0, result.output
    assert Path("song.mp3").read_text() == "converted abc"


@pytest.mark.parametrize(("args", "stdin"), [(["-i", "def"], ""), ([], "def\n")])
def test_convert_id_of_deleted_video_converts_it(convert, library, args, stdin) -> None:
    """Should take an id at its word."""
    library("def", "Watermelon Man", deleted=True)

    result = convert(*args, "song.mp3", stdin=stdin)

    assert result.exit_code == 0, result.output
    assert Path("song.mp3").read_text() == "converted def"


def test_convert_several_titles_converts_the_one_picked(convert, library) -> None:
    """Should list the titles and take the number."""
    library("a", "Miles 1")
    library("b", "Miles 2")

    result = convert("-i", "Miles", "song.mp3", stdin="2\n")

    assert "1. Miles 1\n2. Miles 2\n" in result.output
    assert Path("song.mp3").read_text() == "converted b"


def test_convert_quit_converts_nothing(convert, library, converter) -> None:
    """Should stop when the user picks nothing."""
    library("a", "Miles 1")
    library("b", "Miles 2")

    result = convert("-i", "Miles", "song.mp3", stdin="q\n")

    assert result.exit_code == 0
    converter.convert.assert_not_called()


@pytest.mark.usefixtures("no_terminal")
def test_convert_several_without_terminal_explains_what_to_do(convert, library, converter) -> None:
    """Should not hang or guess in a script."""
    library("a", "Miles 1")
    library("b", "Miles 2")

    result = convert("-i", "Miles", "song.mp3")

    assert result.exit_code == 1
    assert "narrow the search" in result.stderr
    assert "{title}" in result.stderr
    converter.convert.assert_not_called()


def test_convert_nothing_found_is_an_error(convert, library) -> None:
    """Should say that there is no such video."""
    result = convert("-i", "nope", "song.mp3")

    assert result.exit_code == 1
    assert "No video found" in result.stderr


def test_convert_id_without_file_is_an_error(convert, library) -> None:
    """Should say that the video has not got a file."""
    library("abc", "So What", on_disk=False)

    result = convert("-i", "abc", "song.mp3")

    assert result.exit_code == 1
    assert "So What" in result.stderr
    assert "no file on disk" in result.stderr


@pytest.mark.parametrize(
    "line", ["abc\tSo What\n", "abc\n", "\nabc\tSo What", "abc\tSo What\t\t9.5\t/a.mp4\n"]
)
def test_convert_one_piped_video_converts_it(convert, library, line: str) -> None:
    """Should read the id, with or without a title after it."""
    library("abc", "So What")

    result = convert("song.mp3", stdin=line)

    assert result.exit_code == 0, result.output
    assert Path("song.mp3").read_text() == "converted abc"


def test_convert_several_piped_videos_asks_for_one(convert, library) -> None:
    """Should list the videos that came through the pipe, and no others."""
    videos = [library(i, f"Song {i}") for i in "abcd"]
    library("e", "Song e")

    with patch(f"{MODULE}.pick_video", return_value=videos[2]) as pick:
        result = convert("song.mp3", stdin="a\nb\nc\nd\n")

    assert result.exit_code == 0, result.output
    pick.assert_called_once_with(videos=videos)
    assert Path("song.mp3").read_text() == "converted c"


def test_convert_piped_videos_that_cannot_be_used_are_named(convert, library) -> None:
    """Should carry on with the others."""
    library("abc", "So What")
    library("gone", "Lost Song", on_disk=False)

    result = convert("song.mp3", stdin="nope\ngone\nabc\n")

    assert result.exit_code == 0, result.output
    assert "nope" in result.stderr
    assert "Lost Song" in result.stderr
    assert result.stdout == "song.mp3\n"


@pytest.mark.parametrize("stdin", ["", "\n\n", "nope\n", "gone\n"])
def test_convert_nothing_usable_piped_is_an_error(convert, library, stdin: str) -> None:
    """Should say that there is nothing to convert."""
    library("gone", "Lost Song", on_disk=False)

    result = convert("song.mp3", stdin=stdin)

    assert result.exit_code == 1
    assert "no video to convert" in result.stderr


def test_convert_input_option_ignores_the_pipe(convert, library) -> None:
    """Should not mix the two."""
    library("abc", "So What")
    library("def", "Blue")

    convert("-i", "abc", "song.mp3", stdin="def\n")

    assert Path("song.mp3").read_text() == "converted abc"


def test_convert_no_input_is_a_usage_error(convert, monkeypatch: pytest.MonkeyPatch) -> None:
    """Should not wait for ids to be typed."""
    monkeypatch.setattr(f"{MODULE}.input_is_terminal", lambda: True)

    result = convert("song.mp3")

    assert result.exit_code == 2
    assert "-i" in result.stderr


def test_convert_no_output_is_a_usage_error(convert) -> None:
    """Should ask for the output path."""
    assert convert("-i", "abc").exit_code == 2


def test_convert_unsupported_format_stops_before_the_search(convert, library, converter) -> None:
    """Should show the error and no list."""
    library("a", "Miles 1")
    library("b", "Miles 2")
    converter.check_format.side_effect = ConversionError("ffmpeg cannot write 'xyz' files")

    result = convert("-i", "Miles", "song.xyz")

    assert result.exit_code == 1
    assert "cannot write 'xyz'" in result.stderr
    assert "Miles 1" not in result.output
    converter.check_format.assert_called_once_with(extension=".xyz")


@pytest.mark.parametrize(
    ("output", "message"),
    [("song", "extension"), ("nowhere/song.mp3", "nowhere")],
)
def test_convert_impossible_output_is_an_error(convert, library, output, message) -> None:
    """Should check the path before anything else."""
    library("abc", "So What")

    result = convert("-i", "abc", output)

    assert result.exit_code == 1
    assert message in result.stderr


def test_convert_quoted_home_folder_is_expanded(
    convert, library, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Should understand ~, which the shell leaves alone in quotes."""
    monkeypatch.setenv("HOME", str(tmp_path / "library"))
    library("abc", "So What")

    convert("-i", "abc", "~/song.mp3")

    assert (tmp_path / "library" / "song.mp3").exists()


@pytest.mark.parametrize(("answer", "expected"), [("n\n", "before"), ("y\n", "converted abc")])
def test_convert_existing_output_asks_first(convert, library, answer, expected) -> None:
    """Should replace the file only if the user agrees."""
    library("abc", "So What")
    Path("song.mp3").write_text("before")

    convert("-i", "abc", "song.mp3", stdin=answer)

    assert Path("song.mp3").read_text() == expected


@pytest.mark.usefixtures("no_terminal")
def test_convert_existing_output_without_terminal_is_an_error(convert, library) -> None:
    """Should not replace a file that nobody agreed to."""
    library("abc", "So What")
    Path("song.mp3").write_text("before")

    result = convert("-i", "abc", "song.mp3")

    assert result.exit_code == 1
    assert "already exists" in result.stderr
    assert Path("song.mp3").read_text() == "before"


def test_convert_output_is_the_source_is_an_error(convert, library) -> None:
    """Should not offer to replace the video itself."""
    video = library("abc", "So What")

    result = convert("-i", "abc", video.video_file, stdin="y\n")

    assert result.exit_code == 1
    assert "itself" in result.stderr
    assert Path(video.video_file).read_text() == "original abc"


def test_convert_failure_shows_the_message(convert, library, converter) -> None:
    """Should pass on what ffmpeg said."""
    library("abc", "So What")
    converter.convert.side_effect = ConversionError("it broke")

    result = convert("-i", "abc", "song.mp3")

    assert result.exit_code == 1
    assert "it broke" in result.stderr


@pytest.fixture
def three(library) -> list[Video]:
    """Put three videos in the library."""
    return [library("a", "Song 1"), library("b", "Song 2"), library("c", "Song 3")]


@pytest.mark.usefixtures("three", "no_terminal")
@pytest.mark.parametrize("args", [["-i", "song"], []])
def test_convert_title_placeholder_converts_every_video(convert, args: list[str]) -> None:
    """Should not ask, whether the videos come from -i or a pipe."""
    result = convert(*args, "{title}.mp3", stdin="a\nb\nc\n")

    assert result.exit_code == 0, result.output
    assert result.stdout == "Song 1.mp3\nSong 2.mp3\nSong 3.mp3\n"
    assert "3 video(s)" in result.stderr
    assert Path("Song 2.mp3").read_text() == "converted b"


@pytest.mark.usefixtures("three")
def test_convert_id_placeholder_uses_the_ids(convert) -> None:
    """Should name the files after the ids."""
    assert convert("-i", "song", "{id}.mp3").stdout == "a.mp3\nb.mp3\nc.mp3\n"


@pytest.mark.usefixtures("three")
def test_convert_placeholder_in_folder_is_an_error(convert, converter) -> None:
    """Should say where placeholders belong."""
    result = convert("-i", "song", "{title}/song.mp3")

    assert result.exit_code == 1
    assert "file name" in result.stderr
    converter.convert.assert_not_called()


@pytest.mark.usefixtures("three", "no_terminal")
def test_convert_every_video_skips_existing_files(convert) -> None:
    """Should name the file that was there, and convert the others."""
    Path("Song 2.mp3").write_text("before")

    result = convert("-i", "song", "{title}.mp3")

    assert result.exit_code == 0
    assert result.stdout == "Song 1.mp3\nSong 3.mp3\n"
    assert "Skipped 'Song 2.mp3'" in result.stderr
    assert Path("Song 2.mp3").read_text() == "before"


@pytest.mark.usefixtures("three")
def test_convert_every_video_carries_on_after_a_failure(convert, converter) -> None:
    """Should name the failed video at the end, with an error status."""
    write = converter.convert.side_effect

    def fail_on_second(*, source: Path, output: Path) -> None:
        if source.stem == "b":
            raise ConversionError("it broke")
        write(source=source, output=output)

    converter.convert.side_effect = fail_on_second

    result = convert("-i", "song", "{title}.mp3")

    assert result.exit_code == 1
    assert result.stdout == "Song 1.mp3\nSong 3.mp3\n"
    failure = result.stderr[result.stderr.index("1 of 3") :]
    assert "Song 2" in failure
    assert "it broke" in failure


@pytest.mark.parametrize("output", ["song.mp3", "{title}.mp3"])
@pytest.mark.parametrize(
    ("args", "stdin"), [(["-i", "abc"], ""), (["-i", "what"], ""), ([], "abc\n")]
)
def test_convert_file_path_starts_with_home_finds_it(
    convert, library, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, output, args, stdin
) -> None:
    """Should understand the ~ that older rows of the database have in the path."""
    monkeypatch.setenv("HOME", str(tmp_path))
    library("abc", "So What").video_file = "~/library/abc.mp4"

    result = convert(*args, output, stdin=stdin)

    assert result.exit_code == 0, result.output
    assert Path(output.format(title="So What")).read_text() == "converted abc"


def test_convert_output_is_the_source_in_home_is_an_error(
    convert, library, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Should recognise the video itself when its path starts with ~."""
    monkeypatch.setenv("HOME", str(tmp_path))
    library("abc", "So What").video_file = "~/library/abc.mp4"

    result = convert("-i", "abc", "~/library/abc.mp4", stdin="y\n")

    assert result.exit_code == 1
    assert "itself" in result.stderr
