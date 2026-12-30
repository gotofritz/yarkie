"""Tests for video search command."""

from unittest.mock import MagicMock, patch

import pytest

from tools.cli import cli
from tools.models.models import Video


@pytest.fixture(autouse=True)
def on_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Show results as on a terminal, which click's test runner is not."""
    monkeypatch.setattr("tools.commands.video.search.output_is_terminal", lambda: True)


@pytest.fixture
def piped(monkeypatch: pytest.MonkeyPatch, on_terminal: None) -> None:
    """Send the results to another command."""
    monkeypatch.setattr("tools.commands.video.search.output_is_terminal", lambda: False)


def test_help(runner):
    """Verify help displays with --help and -h."""
    result = runner.invoke(cli, ["video", "search", "--help"])
    assert result.exit_code == 0
    assert "Usage:" in result.output
    assert "Search for videos" in result.output

    result = runner.invoke(cli, ["video", "search", "-h"])
    assert result.exit_code == 0
    assert "Usage:" in result.output


def test_search_with_no_filters(runner, faker):
    """Test searching for videos without any filters."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        videos = [
            Video(id=faker.uuid4(), title=faker.sentence(), downloaded=True, deleted=False),
            Video(id=faker.uuid4(), title=faker.sentence(), downloaded=False, deleted=False),
        ]
        mock_repository.get_videos.return_value = videos

        result = runner.invoke(cli, ["video", "search"])

        assert result.exit_code == 0
        assert "Found 2 video(s)" in result.output
        assert videos[0].title in result.output
        assert videos[1].title in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=None, deleted=False, limit=None
        )


def test_search_downloaded_videos(runner, faker):
    """Test searching for downloaded videos."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        video = Video(id=faker.uuid4(), title=faker.sentence(), downloaded=True, deleted=False)
        mock_repository.get_videos.return_value = [video]

        result = runner.invoke(cli, ["video", "search", "--downloaded", "1"])

        assert result.exit_code == 0
        assert "Found 1 video(s)" in result.output
        assert video.title in result.output
        assert "[downloaded]" in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=True, deleted=False, limit=None
        )


def test_search_not_downloaded_videos(runner, faker):
    """Test searching for videos not yet downloaded."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        video = Video(id=faker.uuid4(), title=faker.sentence(), downloaded=False, deleted=False)
        mock_repository.get_videos.return_value = [video]

        result = runner.invoke(cli, ["video", "search", "--downloaded", "0"])

        assert result.exit_code == 0
        assert "Found 1 video(s)" in result.output
        assert video.title in result.output
        assert "[downloaded]" not in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=False, deleted=False, limit=None
        )


def test_search_deleted_videos(runner, faker):
    """Test searching for deleted videos."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        video = Video(id=faker.uuid4(), title=faker.sentence(), downloaded=False, deleted=True)
        mock_repository.get_videos.return_value = [video]

        result = runner.invoke(cli, ["video", "search", "--deleted", "1"])

        assert result.exit_code == 0
        assert "Found 1 video(s)" in result.output
        assert video.title in result.output
        assert "[deleted]" in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=None, deleted=True, limit=None
        )


def test_search_with_limit(runner, faker):
    """Test searching with a limit parameter."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        videos = [Video(id=faker.uuid4(), title=faker.sentence()) for _ in range(5)]
        mock_repository.get_videos.return_value = videos

        result = runner.invoke(cli, ["video", "search", "--limit", "5"])

        assert result.exit_code == 0
        assert "Found 5 video(s)" in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=None, deleted=False, limit=5
        )


def test_search_combined_filters(runner, faker):
    """Test searching with multiple filters."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        videos = [
            Video(id=faker.uuid4(), title=faker.sentence(), downloaded=False, deleted=False),
            Video(id=faker.uuid4(), title=faker.sentence(), downloaded=False, deleted=False),
        ]
        mock_repository.get_videos.return_value = videos

        result = runner.invoke(
            cli, ["video", "search", "--downloaded", "0", "--deleted", "0", "--limit", "2"]
        )

        assert result.exit_code == 0
        assert "Found 2 video(s)" in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=False, deleted=False, limit=2
        )


def test_search_no_results(runner):
    """Test searching when no videos match the criteria."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository
        mock_repository.get_videos.return_value = []

        result = runner.invoke(cli, ["video", "search", "--downloaded", "0"])

        assert result.exit_code == 0
        assert "No videos found matching the criteria" in result.output
        mock_repository.get_videos.assert_called_once_with(
            video_id=None, titles=(), downloaded=False, deleted=False, limit=None
        )


def test_search_video_with_multiple_flags(runner, faker):
    """Test displaying a video with multiple status flags."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_repository = MagicMock()
        mock_factory.return_value = mock_repository

        video = Video(id=faker.uuid4(), title=faker.sentence(), downloaded=True, deleted=True)
        mock_repository.get_videos.return_value = [video]

        result = runner.invoke(cli, ["video", "search"])

        assert result.exit_code == 0
        assert "Found 1 video(s)" in result.output
        assert video.title in result.output
        assert "[downloaded, deleted]" in result.output


def test_search_id_passes_the_id_on(runner):
    """Test searching by id."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        get_videos = mock_factory.return_value.get_videos
        get_videos.return_value = [Video(id="yv3dtaM_x3U", title="So What")]

        result = runner.invoke(cli, ["video", "search", "--id", "yv3dtaM_x3U"])

        assert result.exit_code == 0
        assert "yv3dtaM_x3U: So What" in result.output
        get_videos.assert_called_once_with(
            video_id="yv3dtaM_x3U", titles=(), downloaded=None, deleted=False, limit=None
        )


def test_search_unknown_id_says_nothing_was_found(runner):
    """Test searching for an id that is not in the library."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_factory.return_value.get_videos.return_value = []

        result = runner.invoke(cli, ["video", "search", "--id", "nope"])

        assert result.exit_code == 0
        assert "No videos found" in result.output


def test_search_titles_combines_every_option(runner):
    """Test repeating --title, along with the other filters."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        get_videos = mock_factory.return_value.get_videos
        get_videos.return_value = [Video(id="a", title="Miles live")]

        result = runner.invoke(
            cli,
            "video search --title Miles --title live --downloaded 1 --limit 2".split(),
        )

        assert result.exit_code == 0
        get_videos.assert_called_once_with(
            video_id=None, titles=("Miles", "live"), downloaded=True, deleted=False, limit=2
        )


@pytest.mark.usefixtures("piped")
def test_search_piped_prints_one_plain_line_per_video(runner):
    """Test that a pipe gets an id, a tab and a title, and nothing else."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_factory.return_value.get_videos.return_value = [
            Video(id="a", title="So What", downloaded=True),
            Video(id="b", title="Two\tlines\nhere"),
        ]

        result = runner.invoke(cli, ["video", "search"])

        assert result.exit_code == 0
        assert result.stdout == "a\tSo What\nb\tTwo lines here\n"


@pytest.mark.usefixtures("piped")
def test_search_piped_no_results_leaves_the_pipe_empty(runner):
    """Test that the message for no results does not go down the pipe."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_factory.return_value.get_videos.return_value = []

        result = runner.invoke(cli, ["video", "search"])

        assert result.exit_code == 0
        assert result.stdout == ""
        assert "No videos found" in result.stderr
