"""Tests for VideoSearchService."""

from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from tools.data_access.video_repository import VideoRepository
from tools.models.models import Video
from tools.services.video_search_service import (
    VideoLookup,
    VideoSearchService,
    create_video_search_service,
)


@pytest.fixture
def video_repository() -> MagicMock:
    """Provide a repository without videos."""
    repository = MagicMock(spec=VideoRepository)
    repository.get_videos.return_value = []
    repository.get_video_by_id.return_value = None
    return repository


@pytest.fixture
def service(video_repository: MagicMock) -> VideoSearchService:
    """Provide the service under test."""
    return create_video_search_service(video_repository=video_repository)


def test_search_filters_returns_what_the_repository_finds(
    service: VideoSearchService, video_repository: MagicMock
) -> None:
    """Should pass every filter on to the repository."""
    video = Video(id="a", title="A")
    video_repository.get_videos.return_value = [video]

    found = service.search(video_id="a", titles=["x", "y"], downloaded=True, deleted=False, limit=3)

    assert found == [video]
    video_repository.get_videos.assert_called_once_with(
        video_id="a", titles=["x", "y"], downloaded=True, deleted=False, limit=3
    )


def test_search_deleted_videos_only_when_asked_for(
    service: VideoSearchService, video_repository: MagicMock
) -> None:
    """Should leave out deleted videos by default."""
    service.search(titles=["x"])
    assert video_repository.get_videos.call_args.kwargs["deleted"] is False

    service.search(titles=["x"], deleted=True)
    assert video_repository.get_videos.call_args.kwargs["deleted"] is True


@pytest.fixture
def downloaded(tmp_path: Path) -> Callable[[str, str], Video]:
    """Provide a maker of videos whose file is on disk."""

    def make(video_id: str, title: str) -> Video:
        file = tmp_path / f"{video_id}.mp4"
        file.touch()
        return Video(id=video_id, title=title, video_file=str(file))

    return make


def test_find_with_file_id_returns_that_video_only(
    service: VideoSearchService,
    video_repository: MagicMock,
    downloaded: Callable[[str, str], Video],
) -> None:
    """Should not look at titles when there is a video with that id."""
    video = downloaded("abc", "So What")
    video_repository.get_video_by_id.return_value = video
    video_repository.get_videos.return_value = [downloaded("def", "The abc song")]

    assert service.find_with_file(text="abc") == VideoLookup(videos=[video])


@pytest.mark.parametrize("video_file", [None, "", "/nowhere/abc.mp4"])
def test_find_with_file_id_without_file_reports_it(
    service: VideoSearchService, video_repository: MagicMock, video_file: str | None
) -> None:
    """Should not fall back on titles when the file is not there."""
    video = Video(id="abc", title="So What", video_file=video_file)
    video_repository.get_video_by_id.return_value = video

    assert service.find_with_file(text="abc") == VideoLookup(without_file=[video])


def test_find_with_file_title_returns_videos_on_disk(
    service: VideoSearchService,
    video_repository: MagicMock,
    downloaded: Callable[[str, str], Video],
) -> None:
    """Should search titles, and leave out videos without a file."""
    video = downloaded("abc", "So What")
    video_repository.get_videos.return_value = [Video(id="def", title="So Near"), video]

    assert service.find_with_file(text="So").videos == [video]
    assert video_repository.get_videos.call_args.kwargs["titles"] == ["So"]
    assert video_repository.get_videos.call_args.kwargs["deleted"] is False


def test_find_ids_with_file_sorts_out_what_cannot_be_used(
    service: VideoSearchService,
    video_repository: MagicMock,
    downloaded: Callable[[str, str], Video],
) -> None:
    """Should keep the order of the ids, and use each one once."""
    first, second = downloaded("b", "B"), downloaded("a", "A")
    gone = Video(id="gone", title="Gone", video_file="/nowhere/gone.mp4")
    library = {v.id: v for v in (first, second, gone)}
    video_repository.get_video_by_id.side_effect = lambda *, video_id: library.get(video_id)

    found = service.find_ids_with_file(video_ids=["b", "nope", "a", "gone", "b"])

    assert found == VideoLookup(videos=[first, second], without_file=[gone], unknown_ids=["nope"])
