"""Tests for video search command."""

from unittest.mock import MagicMock, patch

import pytest

from tools.cli import cli
from tools.commands.video.search import ROW_FIELDS
from tools.models.models import Video, VideoRow
from tools.orm.schema import VideosTable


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

        result = runner.invoke(cli, ["video", "search", "--deleted"])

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
            cli, ["video", "search", "--downloaded", "0", "--no-deleted", "--limit", "2"]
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
            [
                "video",
                "search",
                "--title",
                "Miles",
                "--title",
                "live",
                "--downloaded",
                "1",
                "--limit",
                "2",
            ],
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


@pytest.fixture
def row() -> VideoRow:
    """Provide a video with awkward fields."""
    return VideoRow.model_validate(
        {
            "id": "abc",
            "title": "So What",
            "description": "First\nSecond\tpart",
            "uploader": None,
            "duration": 9.5,
            "upload_date": "20260101",
            "width": 640,
            "height": 480,
            "video_file": "/videos/a/abc.mp4",
            "thumbnail": "/thumbnails/a/abc.webp",
            "deleted": False,
            "discogs_track_id": 7,
            "last_updated": "2026-12-30T10:00:00",
            "downloaded": True,
            "is_tune": False,
        }
    )


def test_row_fields_are_the_columns_of_the_table():
    """Test that --full keeps up with the database."""
    assert list(ROW_FIELDS) == [column.name for column in VideosTable.__table__.columns]


def test_search_full_shows_a_line_per_field(runner, row):
    """Test --full on a terminal."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_factory.return_value.get_videos.return_value = [row, row]

        result = runner.invoke(cli, ["video", "search", "--full"])

        assert result.exit_code == 0, result.output
        block = (
            "id: abc\n"
            "title: So What\n"
            "description: First\n"
            "    Second\tpart\n"
            "uploader:\n"
            "duration: 9.5\n"
            "upload_date: 20260101\n"
            "width: 640\n"
            "height: 480\n"
            "video_file: /videos/a/abc.mp4\n"
            "thumbnail: /thumbnails/a/abc.webp\n"
            "deleted: 0\n"
            "discogs_track_id: 7\n"
            "last_updated: 2026-12-30 10:00:00\n"
            "downloaded: 1\n"
            "is_tune: 0\n"
        )
        assert result.output == f"Found 2 video(s):\n\n{block}\n{block}\n"


@pytest.mark.usefixtures("piped")
def test_search_full_piped_prints_one_line_per_video(runner, row):
    """Test --full in a pipe, where the id still comes first."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_factory.return_value.get_videos.return_value = [row]

        result = runner.invoke(cli, ["video", "search", "--full"])

        assert result.exit_code == 0, result.output
        assert result.stdout == (
            "abc\tSo What\tFirst Second part\t\t9.5\t20260101\t640\t480\t/videos/a/abc.mp4\t"
            "/thumbnails/a/abc.webp\t0\t7\t2026-12-30 10:00:00\t1\t0\n"
        )


def test_search_no_full_shows_results_as_without_it(runner, row):
    """Test that --no-full is the default."""
    with patch("tools.cli.create_video_repository") as mock_factory:
        mock_factory.return_value.get_videos.return_value = [row]

        plain = runner.invoke(cli, ["video", "search"]).output
        assert runner.invoke(cli, ["video", "search", "--no-full"]).output == plain
        assert "video_file" not in plain
