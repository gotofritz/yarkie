"""Module providing a YouTube downloader utility."""

from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Any

from yt_dlp import YoutubeDL, postprocessor

from tools.config.app_config import YarkieSettings
from tools.data_access.file_repository import FileRepository, file_repository
from tools.data_access.video_logger import SilentVideoLogger
from tools.data_access.video_repository import VideoRepository
from tools.helpers.hooks import downloading_hook


# error: Class cannot subclass "PostProcessor" (has type "Any")
# probably due to MetaClass
class MovePP(postprocessor.PostProcessor):
    """YoutubeDL post-processor, called after download."""

    def __init__(
        self,
        file_repo: FileRepository,
        video_repository: VideoRepository,
        logger: Logger,
        *args: tuple[Any],
        **kwargs: dict[str, Any],
    ):
        """Move downloaded videos to the final destination."""
        super().__init__(*args, **kwargs)
        self.file_repo = file_repo
        self.video_repository = video_repository
        self.logger = logger

    def run(self, information):
        """Run the post-processing steps after a video is downloaded."""
        moved_to = self.file_repo.move_video_after_download(Path(information["_filename"]))
        self.video_repository.mark_video_downloaded(key=information.get("id"), local_file=moved_to)
        self.logger.debug(f"Moved from {Path(information['_filename'])} to {moved_to}")
        return [], information


def youtube_downloader(
    *,
    keys: list[str],
    video_repository: VideoRepository,
    file_repo: FileRepository | None = None,
    config: YarkieSettings,
    logger: Logger | None = None,
) -> None:
    """Download videos from YouTube using provided keys.

    Args:
        keys: A list of video keys to download.
        video_repository: A VideoRepository instance for marking downloads.
        file_repo: An optional FileRepository instance (default is created).
        config: Application configuration settings.
        logger: Optional logger instance for consistent logging across the app.
    """
    log = logger or getLogger(__name__)
    if not file_repo:
        file_repo = file_repository(config=config, logger=log)

    ydl_settings = {
        "logger": SilentVideoLogger(),
        "progress_hooks": [partial(downloading_hook, logger=log)],
        "merge_output_format": config.video_ext,
        "remux_video": config.video_ext,
        "format_sort": {"vcodec": "h264,lang,quality,res,fps", "hdr": 12, "acodec": "aac"},
        "concurrent_fragment_downloads": 8,
        "ignore_no_formats_error": True,
        "outtmpl": f"{config.download_path}/%(id)s.%(ext)s",
        "retries": 3,
        "extractor_args": {
            "youtube:player-client": "default,-web_safari",
            "player_js_version": "actual",
        },
        "js_runtimes": {"node": {"path": "/opt/homebrew/bin/node"}},
    }

    with YoutubeDL(ydl_settings) as ydl:
        ydl.add_post_processor(
            MovePP(file_repo=file_repo, video_repository=video_repository, logger=log),
            when="after_move",
        )
        try:
            ydl.download(keys)
        except Exception as e:  # noqa: BLE001 - the next step still runs without the videos
            log.error(f"Downloading failed {e}")
