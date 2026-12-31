"""Name the files that videos are converted to."""

import re
import unicodedata
from collections import Counter
from pathlib import Path

from tools.models.models import Video

PLACEHOLDER = re.compile(r"\{(title|id)\}")
MAX_NAME_BYTES = 255


def has_placeholder(text: str) -> bool:
    """Tell whether the text contains {title} or {id}."""
    return PLACEHOLDER.search(text) is not None


def output_paths(*, template: Path, videos: list[Video]) -> list[Path]:
    """Return a path for each video, with its title or id in the name of the template.

    Videos that would share a name get their id added to it.
    """
    names = [_name(template=template, video=video) for video in videos]
    uses = Counter(_same_file_key(name) for name in names)
    return [
        template.with_name(
            name
            if uses[_same_file_key(name)] == 1
            else _name(template=template, video=video, ending=f" [{video.id}]")
        )
        for name, video in zip(names, videos, strict=True)
    ]


def _name(*, template: Path, video: Video, ending: str = "") -> str:
    """Fill in the placeholders, and cut the title until the name is short enough."""
    title = re.sub(r"[\x00-\x1f\x7f/]", "_", video.title) or video.id
    while True:
        values = {"title": title, "id": video.id}
        stem = PLACEHOLDER.sub(lambda match, values=values: values[match[1]], template.stem)
        name = f"{stem}{ending}{template.suffix}"
        if len(name.encode()) <= MAX_NAME_BYTES or not title:
            return name
        title = title[:-1]


def _same_file_key(name: str) -> str:
    """Return the same key for names that some file systems take for the same file."""
    return unicodedata.normalize("NFC", name).casefold()
