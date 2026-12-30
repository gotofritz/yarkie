"""Service for finding videos in the library."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from tools.data_access.video_repository import VideoRepository
from tools.models.models import Video, VideoRow


@dataclass
class VideoLookup:
    """The videos found that can be used, and what had to be left out."""

    videos: list[Video] = field(default_factory=list)
    without_file: list[Video] = field(default_factory=list)
    unknown_ids: list[str] = field(default_factory=list)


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
        deleted: bool = False,
        limit: int | None = None,
    ) -> list[VideoRow]:
        """Return the videos that match every filter; deleted ones only if asked for."""
        return self.video_repository.get_videos(
            video_id=video_id,
            titles=titles,
            downloaded=downloaded,
            deleted=deleted,
            limit=limit,
        )

    def find_with_file(self, *, text: str) -> VideoLookup:
        """Find the video with this id or, if there is none, those with this text in the title."""
        video = self.video_repository.get_video_by_id(video_id=text)
        if video is None:
            return VideoLookup(videos=[v for v in self.search(titles=[text]) if _has_file(v)])
        if _has_file(video):
            return VideoLookup(videos=[video])
        return VideoLookup(without_file=[video])

    def find_ids_with_file(self, *, video_ids: Iterable[str]) -> VideoLookup:
        """Find the videos with these ids, each of them once."""
        found = VideoLookup()
        for video_id in dict.fromkeys(video_ids):
            video = self.video_repository.get_video_by_id(video_id=video_id)
            if video is None:
                found.unknown_ids.append(video_id)
            elif _has_file(video):
                found.videos.append(video)
            else:
                found.without_file.append(video)
        return found


def _has_file(video: Video) -> bool:
    return bool(video.video_file) and Path(video.video_file).is_file()


def create_video_search_service(*, video_repository: VideoRepository) -> VideoSearchService:
    """Create a VideoSearchService."""
    return VideoSearchService(video_repository=video_repository)
