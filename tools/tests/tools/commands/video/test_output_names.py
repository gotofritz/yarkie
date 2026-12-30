"""Tests for naming the converted files."""

from pathlib import Path

import pytest

from tools.commands.video.output_names import has_placeholder, output_paths
from tools.models.models import Video


@pytest.mark.parametrize(
    ("text", "expected"),
    [("{title}", True), ("a {id} b", True), ("song", False), ("{artist}", False)],
)
def test_has_placeholder_finds_title_and_id(text: str, expected: bool) -> None:
    """Should know only the two placeholders."""
    assert has_placeholder(text) is expected


def names(template: str, *videos: tuple[str, str]) -> list[str]:
    """Return the names for videos given as id and title."""
    paths = output_paths(
        template=Path("/tmp") / template, videos=[Video(id=i, title=t) for i, t in videos]
    )
    assert {path.parent for path in paths} <= {Path("/tmp")}
    return [path.name for path in paths]


def test_output_paths_placeholders_are_replaced() -> None:
    """Should put each video's own title and id in the name."""
    assert names("{title}.mp3", ("a", "So What"), ("b", "Blue")) == ["So What.mp3", "Blue.mp3"]
    assert names("x-{id} {title}.mkv", ("a", "So What")) == ["x-a So What.mkv"]


def test_output_paths_title_with_a_placeholder_is_kept() -> None:
    """Should not replace what comes from the title."""
    assert names("{title}.mp3", ("a", "The {id} song")) == ["The {id} song.mp3"]


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("AC/DC live", "AC_DC live.mp3"),
        ("one\ntwo\x00", "one_two_.mp3"),
        ("Vol. 2", "Vol. 2.mp3"),
        ("..", "...mp3"),
        ("", "abc.mp3"),
    ],
)
def test_output_paths_awkward_title_gives_a_valid_name(title: str, expected: str) -> None:
    """Should stay in the folder and keep the extension."""
    assert names("{title}.mp3", ("abc", title)) == [expected]


def test_output_paths_long_title_is_cut_to_fit() -> None:
    """Should count bytes, and keep the extension."""
    [name] = names("{title}.mp3", ("a", "é" * 200))

    assert name == "é" * 125 + ".mp3"


def test_output_paths_same_name_adds_the_ids() -> None:
    """Should tell apart names that differ only in case, and leave the others alone."""
    videos = [("a", "Watermelon Man"), ("b", "WATERMELON man"), ("c", "Maiden Voyage")]

    assert names("{title}.mp3", *videos) == [
        "Watermelon Man [a].mp3",
        "WATERMELON man [b].mp3",
        "Maiden Voyage.mp3",
    ]


def test_output_paths_same_long_name_still_has_the_ids() -> None:
    """Should cut the title, not the id."""
    result = names("{title}.mp3", ("aaa", "x" * 300), ("bbb", "x" * 300))

    assert [name[-10:] for name in result] == [" [aaa].mp3", " [bbb].mp3"]
    assert {len(name) for name in result} == {255}
