# NOTE: use 'ydl_mock.__enter__().download' for mocks, because it's
# inside a context.

from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest
from yt_dlp import YoutubeDL

from tools.helpers.youtube_downloader import MovePP, youtube_downloader


# Reusable mock for FileRepository
@pytest.fixture()
def file_repo_mock():
    """Mock the file repository."""
    mock = MagicMock()
    mock.move_video_after_download.return_value = "/path/to/video.mp4"
    return mock


# Reusable mock for VideoRepository
@pytest.fixture()
def video_repository_mock():
    """Mock the video repository."""
    mock = MagicMock()
    return mock


# Reusable mock for YoutubeDL
@pytest.fixture()
def ydl_mock():
    """Mock YoutubeDL."""
    with patch("tools.helpers.youtube_downloader.YoutubeDL") as mock:
        yield mock.return_value


# Reusable mock for MovePP
# @pytest.fixture()
# def move_pp_mock():
#     with patch("tools.helpers.youtube_downloader.MovePP") as mock:
#         yield mock.return_value


# Unit tests for youtube_downloader function


def test_youtube_downloader_with_keys(
    file_repo_mock, video_repository_mock, ydl_mock, faker, mock_config
):
    """Download videos from YouTube using provided keys."""
    keys = [faker.uuid4(), faker.uuid4()]
    youtube_downloader(
        keys=keys,
        file_repo=file_repo_mock,
        video_repository=video_repository_mock,
        config=mock_config,
    )
    ydl_mock.__enter__().download.assert_called_with(keys)


@pytest.mark.asyncio()
@patch("tools.helpers.youtube_downloader.MovePP", autospec=True)
@patch("tools.helpers.youtube_downloader.file_repository")
async def test_youtube_downloader_di(
    file_repo_factory_mock, move_pp_mock, video_repository_mock, ydl_mock, faker, mock_config
):
    """Use dependency injection or defaults."""
    keys = [faker.uuid4(), faker.uuid4()]
    youtube_downloader(keys=keys, video_repository=video_repository_mock, config=mock_config)
    # Verify MovePP was called with logger
    assert move_pp_mock.call_count == 1


def test_youtube_downloader_handles_exception(
    ydl_mock, file_repo_mock, video_repository_mock, caplog, faker, mock_config
):
    """Handle exceptions during YouTube video download."""
    import logging

    logger = logging.getLogger("tools.helpers.youtube_downloader")

    with caplog.at_level(logging.ERROR, logger="tools.helpers.youtube_downloader"):
        keys = ["video_key_1", "video_key_2"]
        ydl_mock.__enter__().download.side_effect = Exception(faker.sentence())
        youtube_downloader(
            keys=keys,
            file_repo=file_repo_mock,
            video_repository=video_repository_mock,
            config=mock_config,
            logger=logger,
        )
        assert "Downloading failed" in caplog.text


def test_youtube_downloader_finds_node_on_the_path(
    file_repo_mock, video_repository_mock, mock_config, tmp_path, monkeypatch
):
    """Use the Node.js on the PATH, wherever it is."""
    node = tmp_path / "node"
    node.write_text("#!/bin/sh\necho v22.99.0\n")
    node.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))

    with patch("tools.helpers.youtube_downloader.YoutubeDL") as ydl_class:
        youtube_downloader(
            keys=["video_id"],
            file_repo=file_repo_mock,
            video_repository=video_repository_mock,
            config=mock_config,
        )

    # yt-dlp has no public way to say which Node.js it found
    settings = {"js_runtimes": ydl_class.call_args.args[0]["js_runtimes"]}
    found = YoutubeDL(settings)._js_runtimes["node"].info
    assert found is not None
    assert found.version == "22.99.0"


def test_move_pp_run(file_repo_mock, video_repository_mock):
    """Run the post-processing steps after a video is downloaded."""
    mock_logger = Mock()
    move_pp = MovePP(file_repo_mock, video_repository_mock, mock_logger)
    info = {"_filename": "downloaded_video.mp4", "id": "video_id"}

    move_pp.run(info)

    file_repo_mock.move_video_after_download.assert_called_with(Path("downloaded_video.mp4"))
    video_repository_mock.mark_video_downloaded.assert_called_with(
        key="video_id", local_file=file_repo_mock.move_video_after_download.return_value
    )
