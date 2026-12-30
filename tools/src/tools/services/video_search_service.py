"""Service for finding videos in the library."""

from collections.abc import Sequence

from tools.data_access.video_repository import VideoRepository
from tools.models.models import Video


class VideoSearchService:
    """Find videos in the library."""

    def __init__(self, *, video_repository: VideoRepository) -> None:
        """Initialize the service with the repository it searches."""
        self.video_repository = video_repository

    def search(
        self,
        *,
        video_id: str | None = None,
        titles: Sequence[str] = (),
        downloaded: bool | None = None,
        deleted: bool | None = None,
        limit: int | None = None,
    ) -> list[Video]:
        """Return the videos that match every filter given."""
        return self.video_repository.get_videos(
            video_id=video_id,
            titles=titles,
            downloaded=downloaded,
            deleted=deleted,
            limit=limit,
        )


def create_video_search_service(*, video_repository: VideoRepository) -> VideoSearchService:
    """Create a VideoSearchService."""
    return VideoSearchService(video_repository=video_repository)
