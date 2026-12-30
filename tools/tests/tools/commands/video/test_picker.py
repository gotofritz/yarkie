"""Tests for picking one of several videos."""

from collections.abc import Callable

import click
import pytest
from click.testing import CliRunner

from tools.commands.video.picker import pick_video
from tools.models.models import Video


@pytest.fixture
def pick(runner: CliRunner) -> Callable[[list[str], str], tuple[Video | None, str]]:
    """Provide a function that picks from titles with the given answers."""

    def run(titles: list[str], answers: str) -> tuple[Video | None, str]:
        picked: list[Video | None] = []

        @click.command()
        def command() -> None:
            picked.append(pick_video(videos=[Video(id=t, title=t) for t in titles]))

        result = runner.invoke(command, input=answers)
        assert result.exception is None, result.output
        return picked[0], result.output

    return run


def test_pick_video_only_one_returns_it_without_asking(pick) -> None:
    """Should not ask when there is nothing to choose."""
    video, output = pick(["So What"], "")

    assert video.title == "So What"
    assert output == ""


def test_pick_video_number_returns_that_line_of_the_sorted_list(pick) -> None:
    """Should list videos by title, in any case, and take the number."""
    video, output = pick(["d", "B", "c", "a"], "2\n")

    assert output.splitlines()[:4] == ["1. a", "2. B", "3. c", "4. d"]
    assert video.title == "B"


def test_pick_video_more_than_nine_lists_nine_and_invites_to_narrow(pick) -> None:
    """Should say on the last line how many are not shown."""
    video, output = pick([f"Song {n:02}" for n in range(1, 13)], "9\n")

    lines = output.splitlines()
    assert lines[8] == "9. Song 09"
    assert lines[9].startswith("3 more")
    assert "type more text to narrow the list" in lines[9]
    assert len(lines) == 10
    assert video.title == "Song 09"


@pytest.mark.parametrize("answer", ["q\n", "\n"])
def test_pick_video_quit_returns_none(pick, answer: str) -> None:
    """Should pick nothing when the user quits."""
    video, _ = pick(["a", "b"], answer)

    assert video is None


def test_pick_video_text_narrows_the_list_until_a_number(pick) -> None:
    """Should list again only the titles that also contain the text."""
    video, output = pick(["Miles 1", "Miles LIVE 1", "Miles live 2"], "live\n2\n")

    assert output.count("1. Miles 1") == 1
    assert "1. Miles LIVE 1\n2. Miles live 2" in output
    assert video.title == "Miles live 2"


def test_pick_video_text_leaves_one_returns_it(pick) -> None:
    """Should not ask again when one video is left."""
    video, _ = pick(["Miles", "Miles live"], "live\n")

    assert video.title == "Miles live"


def test_pick_video_text_leaves_none_shows_the_list_again(pick) -> None:
    """Should keep the previous list when the text matches nothing."""
    video, output = pick(["a", "b"], "xyz\n1\n")

    assert "xyz" in output.splitlines()[3]
    assert output.count("1. a\n2. b") == 2
    assert video.title == "a"


def test_pick_video_number_outside_the_list_narrows_it(pick) -> None:
    """Should use a number that is not on the list as text."""
    video, _ = pick(["Live 1959", "Live 1960"], "1959\n")

    assert video.title == "Live 1959"
