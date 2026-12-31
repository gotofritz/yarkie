"""Tests for VideoConversionService, with ffmpeg faked."""

import subprocess
from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from tools.services.video_conversion_service import (
    ConversionError,
    VideoConversionService,
    create_video_conversion_service,
)


@pytest.fixture
def service() -> VideoConversionService:
    """Provide the service under test."""
    return create_video_conversion_service()


@pytest.fixture
def ffmpeg(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Fake an ffmpeg that writes its output file."""

    def run(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        Path(command[-1].removeprefix("file:")).write_text("converted")
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    fake = MagicMock(side_effect=run)
    monkeypatch.setattr("tools.services.video_conversion_service.subprocess.run", fake)
    return fake


@pytest.fixture
def broken_ffmpeg(ffmpeg: MagicMock) -> MagicMock:
    """Fake an ffmpeg that fails after writing part of its output file."""

    def run(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        Path(command[-1].removeprefix("file:")).write_text("part")
        return subprocess.CompletedProcess(command, 1, stdout="", stderr="it broke\n")

    ffmpeg.side_effect = run
    return ffmpeg


@pytest.fixture
def source(tmp_path: Path) -> Path:
    """Provide a video to convert."""
    path = tmp_path / "library" / "abc.mp4"
    path.parent.mkdir()
    path.write_text("original")
    return path


def test_check_format_supported_accepts_it(
    service: VideoConversionService, ffmpeg: MagicMock
) -> None:
    """Should try the extension out on a file elsewhere."""
    service.check_format(extension=".mp3")

    ffmpeg.assert_called_once()
    assert ffmpeg.call_args.args[0][-1].endswith(".mp3")


def test_check_format_unsupported_names_the_extension(
    service: VideoConversionService, broken_ffmpeg: MagicMock
) -> None:
    """Should say which format it is, and why."""
    with pytest.raises(ConversionError, match=r"(?s)'xyz'.*it broke"):
        service.check_format(extension=".xyz")


@pytest.mark.parametrize(
    "call",
    [
        lambda service: service.check_format(extension=".mp3"),
        lambda service: service.convert(source=Path("a.mp4"), output=Path("a.mp3")),
    ],
    ids=["check_format", "convert"],
)
def test_ffmpeg_not_installed_says_it_is_required(
    service: VideoConversionService,
    ffmpeg: MagicMock,
    call: Callable[[VideoConversionService], None],
) -> None:
    """Should explain that ffmpeg is missing."""
    ffmpeg.side_effect = FileNotFoundError

    with pytest.raises(ConversionError, match="ffmpeg is required"):
        call(service)


def test_convert_success_writes_the_output_only(
    service: VideoConversionService, ffmpeg: MagicMock, source: Path, tmp_path: Path
) -> None:
    """Should leave the source as it was, and no other file."""
    output = tmp_path / "song.mp3"

    service.convert(source=source, output=output)

    assert output.read_text() == "converted"
    assert source.read_text() == "original"
    assert set(tmp_path.iterdir()) == {source.parent, output}


def test_convert_keeps_ffmpeg_away_from_standard_input(
    service: VideoConversionService, ffmpeg: MagicMock, source: Path, tmp_path: Path
) -> None:
    """Should not let ffmpeg read the ids that are piped in."""
    service.convert(source=source, output=tmp_path / "song.mp3")

    assert ffmpeg.call_args.kwargs["stdin"] == subprocess.DEVNULL


@pytest.mark.parametrize("existing", [None, "before"])
def test_convert_failure_leaves_the_output_as_it_was(
    service: VideoConversionService,
    broken_ffmpeg: MagicMock,
    source: Path,
    tmp_path: Path,
    existing: str | None,
) -> None:
    """Should report ffmpeg's message and leave no partial file."""
    output = tmp_path / "song.mp3"
    if existing:
        output.write_text(existing)

    with pytest.raises(ConversionError, match="it broke"):
        service.convert(source=source, output=output)

    assert (output.read_text() if output.exists() else None) == existing
    assert set(tmp_path.iterdir()) - {output} == {source.parent}


def test_convert_interrupted_leaves_no_partial_file(
    service: VideoConversionService, ffmpeg: MagicMock, source: Path, tmp_path: Path
) -> None:
    """Should clean up when the user stops it."""

    def run(command: list[str], **_: object) -> None:
        Path(command[-1].removeprefix("file:")).write_text("part")
        raise KeyboardInterrupt

    ffmpeg.side_effect = run

    with pytest.raises(KeyboardInterrupt):
        service.convert(source=source, output=tmp_path / "song.mp3")

    assert list(tmp_path.iterdir()) == [source.parent]


def test_convert_output_cannot_be_replaced_reports_it(
    service: VideoConversionService, ffmpeg: MagicMock, source: Path, tmp_path: Path
) -> None:
    """Should turn an error of the file system into one for the user."""
    output = tmp_path / "folder.mp3"
    output.mkdir()

    with pytest.raises(ConversionError, match=r"folder\.mp3"):
        service.convert(source=source, output=output)
