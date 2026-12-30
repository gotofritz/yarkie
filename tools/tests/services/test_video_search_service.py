"""Tests for VideoSearchService."""

from unittest.mock import MagicMock

import pytest

from tools.data_access.video_repository import VideoRepository
from tools.models.models import Video
from tools.services.video_search_service import VideoSearchService, create_video_search_service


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
