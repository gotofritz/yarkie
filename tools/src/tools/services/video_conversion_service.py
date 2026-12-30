"""Service for converting video files with ffmpeg."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4


class ConversionError(Exception):
    """A file cannot be converted. The message is for the user."""


class VideoConversionService:
    """Convert video files with ffmpeg."""

    def check_format(self, *, extension: str) -> None:
        """Raise ConversionError unless ffmpeg can write files with this extension.

        It converts a moment of generated picture and sound, because ffmpeg has no
        list of the extensions that it knows.
        """
        picture = ["-f", "lavfi", "-i", "color=size=64x64"]
        sound = ["-f", "lavfi", "-i", "anullsrc"]
        with TemporaryDirectory() as folder:
            try:
                _ffmpeg(*picture, *sound, "-t", "0.1", output=Path(folder) / f"probe{extension}")
            except _FfmpegFailed as e:
                name = extension.removeprefix(".")
                raise ConversionError(f"ffmpeg cannot write '{name}' files:\n{e}") from e

    def convert(self, *, source: Path, output: Path) -> None:
        """Convert the source to the format of the output's extension.

        The output is replaced only once the conversion has succeeded.
        """
        partial = output.with_name(f".{uuid4().hex}{output.suffix}")
        try:
            _ffmpeg("-i", f"file:{source}", output=partial)
            partial.replace(output)
        except (_FfmpegFailed, OSError) as e:
            raise ConversionError(f"Could not write {output}:\n{e}") from e
        finally:
            partial.unlink(missing_ok=True)


class _FfmpegFailed(Exception):
    """The ffmpeg command failed. The message is ffmpeg's own."""


def _ffmpeg(*arguments: str, output: Path) -> None:
    # "file:" keeps ffmpeg from reading a protocol or an option into a path
    command = ["ffmpeg", "-v", "error", *arguments, f"file:{output}"]
    try:
        result = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        )
    except FileNotFoundError as e:
        raise ConversionError(
            "ffmpeg is required, but it is not installed or not on the PATH."
        ) from e
    if result.returncode != 0:
        raise _FfmpegFailed(result.stderr.strip())


def create_video_conversion_service() -> VideoConversionService:
    """Create a VideoConversionService."""
    return VideoConversionService()
