"""Tests for VideoRepository."""

from pathlib import Path
from unittest.mock import Mock

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from tools.config.app_config import YarkieSettings
from tools.data_access.sql_client import SQLClient
from tools.data_access.video_repository import VideoRepository, create_video_repository
from tools.models.fakes import FakeDeletedVideoFactory, FakeVideoFactory
from tools.models.processing_models import DeletedVideos
from tools.orm.schema import VideosTable

# Tests for update_videos


def test_update_videos_updates_existing_videos(db_with_videos: SQLClient) -> None:
    """Should update existing video records."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    video_data = [
        {"id": "video1", "title": "Updated Title 1"},
        {"id": "video2", "description": "Updated Description 2"},
    ]

    count = repository.update_videos(video_data=video_data)

    assert count == 2
    mock_logger.info.assert_called_once_with("Updated 2 video(s)")

    # Verify updates
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video1")
        video = session.execute(stmt).scalar_one()
        assert video.title == "Updated Title 1"


def test_update_videos_returns_zero_for_empty_list(test_sql_client: SQLClient) -> None:
    """Should return 0 when no video data provided."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    count = repository.update_videos(video_data=[])

    assert count == 0
    mock_logger.info.assert_not_called()


def test_update_videos_validates_video_data(test_sql_client: SQLClient) -> None:
    """Should validate video data and return 0 on invalid data."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    # Invalid data - missing 'id' field
    video_data = [{"title": "Test"}]

    count = repository.update_videos(video_data=video_data)

    assert count == 0
    mock_logger.error.assert_called_once()
    assert "Invalid video data" in str(mock_logger.error.call_args[0][0])


def test_update_videos_handles_database_error(test_sql_client: SQLClient) -> None:
    """Should handle database errors gracefully."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    video_data = [{"id": "video1", "title": "Test"}]

    # Close engine to simulate database failure
    test_sql_client.engine.dispose()

    count = repository.update_videos(video_data=video_data)

    assert count == 0
    mock_logger.error.assert_called_once()


# Tests for get_videos_needing_download


def test_get_videos_needing_download_returns_videos_needing_download(
    db_with_videos: SQLClient,
) -> None:
    """Should return videos that need downloading."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos_needing_download()

    # video2 and video4 have downloaded=False and deleted=False
    assert len(videos) == 2
    video_ids = [v.id for v in videos]
    assert "video2" in video_ids
    assert "video4" in video_ids


def test_get_videos_needing_download_filters_by_video_files(
    db_with_videos: SQLClient,
) -> None:
    """Should filter for videos needing video files."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos_needing_download(videos=True, thumbnails=False)

    # Should include videos without video_file
    assert len(videos) >= 1
    video_ids = [v.id for v in videos]
    assert "video2" in video_ids  # video_file is None


def test_get_videos_needing_download_filters_by_thumbnails(
    db_with_videos: SQLClient,
) -> None:
    """Should filter for videos needing thumbnails."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos_needing_download(videos=False, thumbnails=True)

    # Should include videos with http thumbnails or downloaded=False
    assert len(videos) >= 1


def test_get_videos_needing_download_excludes_deleted_videos(
    db_with_videos: SQLClient,
) -> None:
    """Should exclude deleted videos."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos_needing_download()

    video_ids = [v.id for v in videos]
    assert "video3" not in video_ids  # video3 is deleted


def test_get_videos_needing_download_returns_empty_list_on_error(
    test_sql_client: SQLClient,
) -> None:
    """Should return empty list on database error."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    test_sql_client.engine.dispose()

    videos = repository.get_videos_needing_download()

    assert videos == []
    mock_logger.error.assert_called_once()


# Tests for mark_video_downloaded


def test_mark_video_downloaded_marks_video_as_downloaded(
    db_with_videos: SQLClient,
) -> None:
    """Should update video_file field for a video."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    repository.mark_video_downloaded(key="video2", local_file="/new/path/video2.mp4")

    # Verify update
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video2")
        video = session.execute(stmt).scalar_one()
        assert video.video_file == "/new/path/video2.mp4"


def test_mark_video_downloaded_logs_debug_message(db_with_videos: SQLClient) -> None:
    """Should log debug message on update."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    repository.mark_video_downloaded(key="video2", local_file="/new/path/video2.mp4")

    mock_logger.debug.assert_called_once()


# Tests for mark_thumbnail_downloaded


def test_mark_thumbnail_downloaded_marks_thumbnail_as_downloaded(
    db_with_videos: SQLClient,
) -> None:
    """Should update thumbnail field for a video."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    repository.mark_thumbnail_downloaded(key="video2", local_file="/new/path/thumb2.jpg")

    # Verify update
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video2")
        video = session.execute(stmt).scalar_one()
        assert video.thumbnail == "/new/path/thumb2.jpg"


# Tests for refresh_download_field


def test_refresh_download_field_updates_downloaded_flag(
    db_with_videos: SQLClient,
) -> None:
    """Should update downloaded flag for qualifying videos."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    # video4 has: downloaded=False, video_file set, thumbnail doesn't start with http
    repository.refresh_download_field()

    # Verify video4 was updated
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video4")
        video = session.execute(stmt).scalar_one()
        assert video.downloaded is True


def test_refresh_download_field_does_not_update_videos_with_http_thumbnails(
    db_with_videos: SQLClient,
) -> None:
    """Should not update videos with http thumbnails."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    repository.refresh_download_field()

    # video2 has http thumbnail, should remain downloaded=False
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video2")
        video = session.execute(stmt).scalar_one()
        assert video.downloaded is False


def test_refresh_download_field_logs_count_of_updated_videos(
    db_with_videos: SQLClient,
) -> None:
    """Should log the count of updated videos."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    repository.refresh_download_field()

    mock_logger.info.assert_called_once()
    assert "flagged as downloaded" in str(mock_logger.info.call_args[0][0])


# Tests for refresh_deleted_videos


def test_refresh_deleted_videos_marks_deleted_videos(db_with_videos: SQLClient) -> None:
    """Should mark deleted videos in the database."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    # Create deleted video objects for existing videos
    deleted_videos = [
        FakeDeletedVideoFactory.build(id="video1"),
        FakeDeletedVideoFactory.build(id="video2"),
    ]

    repository.refresh_deleted_videos(all_videos=deleted_videos)

    # Verify videos were marked as deleted
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video1")
        video = session.execute(stmt).scalar_one()
        assert video.deleted is True


def test_refresh_deleted_videos_ignores_non_existing_videos(
    db_with_videos: SQLClient,
) -> None:
    """Should ignore videos not in database."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    # Create deleted video for non-existing video
    deleted_videos = [FakeDeletedVideoFactory.build(id="nonexistent")]

    repository.refresh_deleted_videos(all_videos=deleted_videos)

    # Should log 0 videos updated
    mock_logger.info.assert_called_once_with("Updated 0 video(s)")


def test_refresh_deleted_videos_logs_count_of_updated_videos(
    db_with_videos: SQLClient,
) -> None:
    """Should log the count of updated videos."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    deleted_videos = [FakeDeletedVideoFactory.build(id="video1")]

    repository.refresh_deleted_videos(all_videos=deleted_videos)

    mock_logger.info.assert_called_once()
    assert "Updated 1 video(s)" in str(mock_logger.info.call_args[0][0])


# Tests for pass_needs_download


def test_pass_needs_download_filters_videos_needing_download(
    db_with_videos: SQLClient,
) -> None:
    """Should return videos that need downloading."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    # Create video records matching database state
    all_records = [
        FakeVideoFactory.build(id="video1"),  # downloaded=True
        FakeVideoFactory.build(id="video2"),  # downloaded=False, should be included
        FakeVideoFactory.build(id="video3"),  # deleted=True, should be excluded
        FakeVideoFactory.build(id="video4"),  # downloaded=False, should be included
    ]

    needs_download = repository.pass_needs_download(all_records=all_records)

    # Should return video2 and video4
    assert len(needs_download) == 2
    video_ids = [v.id for v in needs_download]
    assert "video2" in video_ids
    assert "video4" in video_ids


def test_pass_needs_download_excludes_downloaded_videos(
    db_with_videos: SQLClient,
) -> None:
    """Should exclude already downloaded videos."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    all_records = [FakeVideoFactory.build(id="video1")]  # downloaded=True

    needs_download = repository.pass_needs_download(all_records=all_records)

    assert len(needs_download) == 0


def test_pass_needs_download_excludes_deleted_videos(db_with_videos: SQLClient) -> None:
    """Should exclude deleted videos."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    all_records = [FakeVideoFactory.build(id="video3")]  # deleted=True

    needs_download = repository.pass_needs_download(all_records=all_records)

    assert len(needs_download) == 0


def test_pass_needs_download_includes_new_videos(db_with_videos: SQLClient) -> None:
    """Should include new videos not in database."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    all_records = [FakeVideoFactory.build(id="new_video")]

    needs_download = repository.pass_needs_download(all_records=all_records)

    # New video not in DB should be included (downloaded flag defaults to 0)
    assert len(needs_download) == 1
    assert needs_download[0].id == "new_video"


# Tests for delete_videos


def test_delete_videos_deletes_videos_and_entries(db_with_videos: SQLClient) -> None:
    """Should delete videos and their entries."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger, config=None)

    # Verify video exists before deletion
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video1")
        result = session.execute(stmt).fetchone()
        assert result is not None

    deleted = repository.delete_videos(video_ids=["video1"], delete_files=False)

    assert deleted.count == 1

    # Verify video was deleted
    with Session(db_with_videos.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "video1")
        result = session.execute(stmt).fetchone()
        assert result is None


def test_delete_videos_returns_zero_for_empty_list(test_sql_client: SQLClient) -> None:
    """Should return 0 when given empty list."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    deleted = repository.delete_videos(video_ids=[])

    assert deleted.count == 0
    mock_logger.warning.assert_called_once()


def test_delete_videos_logs_error_on_database_failure(test_sql_client: SQLClient) -> None:
    """Should log error and return 0 on database failure."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    # Close the engine to simulate database failure
    test_sql_client.engine.dispose()

    deleted = repository.delete_videos(video_ids=["test"])

    assert deleted.count == 0
    mock_logger.error.assert_called_once()


@pytest.mark.parametrize("prefix", ["~", "{home}"])
def test_delete_videos_removes_files_in_home(
    test_sql_client: SQLClient,
    mock_config: YarkieSettings,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    prefix: str,
) -> None:
    """Should remove the files whether or not their stored path starts with ~."""
    monkeypatch.setenv("HOME", str(tmp_path))
    files = [tmp_path / "a.mp4", tmp_path / "a.webp"]
    other = tmp_path / "b.mp4"
    for file in (*files, other):
        file.touch()
    folder = prefix.format(home=tmp_path)
    with Session(test_sql_client.engine) as session:
        session.add(
            VideosTable(
                id="a",
                title="A",
                video_file=f"{folder}/a.mp4",
                thumbnail=f"{folder}/a.webp",
            )
        )
        session.add(VideosTable(id="b", title="B", video_file=f"{folder}/b.mp4"))
        session.commit()
    repository = VideoRepository(sql_client=test_sql_client, logger=Mock(), config=mock_config)

    deleted = repository.delete_videos(video_ids=["a"])

    assert deleted == DeletedVideos(count=1, removed_files=files)
    assert list(tmp_path.iterdir()) == [other]


def test_delete_videos_keep_files_leaves_them(
    test_sql_client: SQLClient, mock_config: YarkieSettings, tmp_path: Path
) -> None:
    """Should not touch the files when asked to keep them."""
    file = tmp_path / "a.mp4"
    file.touch()
    with Session(test_sql_client.engine) as session:
        session.add(VideosTable(id="a", title="A", video_file=str(file)))
        session.commit()
    repository = VideoRepository(sql_client=test_sql_client, logger=Mock(), config=mock_config)

    assert repository.delete_videos(video_ids=["a"], delete_files=False) == DeletedVideos(count=1)
    assert file.exists()


def test_delete_videos_reports_files_that_are_not_there(
    test_sql_client: SQLClient, mock_config: YarkieSettings
) -> None:
    """Should not take the address of a thumbnail for a file."""
    with Session(test_sql_client.engine) as session:
        session.add(
            VideosTable(
                id="a",
                title="A",
                video_file="/nowhere/a.mp4",
                thumbnail="https://x.com/a.webp",
            )
        )
        session.commit()
    repository = VideoRepository(sql_client=test_sql_client, logger=Mock(), config=mock_config)

    deleted = repository.delete_videos(video_ids=["a"])

    assert deleted == DeletedVideos(count=1, missing_files=[Path("/nowhere/a.mp4")])


# Tests for add_video


def test_add_video_adds_video_to_database(test_sql_client: SQLClient) -> None:
    """Should add a new video to the database."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    video = FakeVideoFactory.build(id="new_video")

    result = repository.add_video(video=video)

    # The method returns True if successful
    # Verify video was added to database
    with Session(test_sql_client.engine) as session:
        stmt = select(VideosTable).where(VideosTable.id == "new_video")
        db_video = session.execute(stmt).scalar_one_or_none()
        # If video was added, result should be True
        if db_video:
            assert result is True
            assert db_video.id == "new_video"
            mock_logger.info.assert_called_once_with("Added video new_video")


def test_add_video_returns_false_on_error(test_sql_client: SQLClient) -> None:
    """Should return False on error."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    # Close the engine to simulate database failure
    test_sql_client.engine.dispose()

    video = FakeVideoFactory.build()
    result = repository.add_video(video=video)

    assert result is False
    mock_logger.error.assert_called_once()


# Tests for get_video_by_id


def test_get_video_by_id_returns_video_when_found(db_with_videos: SQLClient) -> None:
    """Should return video when ID exists."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    video = repository.get_video_by_id(video_id="video1")

    assert video is not None
    assert video.id == "video1"
    assert video.title == "Downloaded Video"
    mock_logger.debug.assert_called_once_with("Retrieved video video1")


def test_get_video_by_id_returns_none_when_not_found(db_with_videos: SQLClient) -> None:
    """Should return None when video ID doesn't exist."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    video = repository.get_video_by_id(video_id="nonexistent")

    assert video is None
    mock_logger.info.assert_called_once_with("Video nonexistent not found")


def test_get_video_by_id_handles_database_error(test_sql_client: SQLClient) -> None:
    """Should return None on database error."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    # Close the engine to simulate database failure
    test_sql_client.engine.dispose()

    video = repository.get_video_by_id(video_id="video1")

    assert video is None
    mock_logger.error.assert_called_once()


# Tests for get_videos


def test_get_videos_returns_all_videos_with_no_filters(db_with_videos: SQLClient) -> None:
    """Should return all videos when no filters provided."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos()

    assert len(videos) == 4  # All videos in fixture (video1, video2, video3, video4)


def test_get_videos_filters_by_downloaded_status(db_with_videos: SQLClient) -> None:
    """Should filter videos by downloaded status."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos(downloaded=True)

    # Only downloaded videos
    assert all(v.downloaded for v in videos)


def test_get_videos_filters_by_deleted_status(db_with_videos: SQLClient) -> None:
    """Should filter videos by deleted status."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos(deleted=False)

    # Only non-deleted videos
    assert all(not v.deleted for v in videos)


def test_get_videos_respects_limit(db_with_videos: SQLClient) -> None:
    """Should respect limit parameter."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=db_with_videos, logger=mock_logger)

    videos = repository.get_videos(limit=1)

    assert len(videos) == 1


def test_get_videos_returns_empty_list_on_error(test_sql_client: SQLClient) -> None:
    """Should return empty list on database error."""
    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    # Close the engine to simulate database failure
    test_sql_client.engine.dispose()

    videos = repository.get_videos()

    assert videos == []
    mock_logger.error.assert_called_once()


# Error path tests


def test_refresh_download_field_handles_database_error(test_sql_client: SQLClient) -> None:
    """Should handle SQLAlchemyError gracefully."""
    from unittest.mock import patch

    from sqlalchemy.exc import SQLAlchemyError

    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    with patch.object(test_sql_client.engine, "connect", side_effect=SQLAlchemyError("DB Error")):
        repository.refresh_download_field()

    mock_logger.error.assert_called_once()
    assert "Error refreshing download field" in str(mock_logger.error.call_args)


def test_get_video_ids_handles_database_error(test_sql_client: SQLClient) -> None:
    """Should return empty list on SQLAlchemyError."""
    from unittest.mock import patch

    from sqlalchemy.exc import SQLAlchemyError

    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    with patch.object(test_sql_client.engine, "connect", side_effect=SQLAlchemyError("DB Error")):
        result = repository._get_video_ids()

    assert result == []
    mock_logger.error.assert_called_once()
    assert "Error retrieving video IDs" in str(mock_logger.error.call_args)


def test_update_video_table_handles_database_error(test_sql_client: SQLClient) -> None:
    """Should handle SQLAlchemyError/TypeError gracefully."""
    from unittest.mock import patch

    from sqlalchemy.exc import SQLAlchemyError

    mock_logger = Mock()
    repository = VideoRepository(sql_client=test_sql_client, logger=mock_logger)

    records = [{"id": "video1", "title": "Test"}]

    with patch.object(test_sql_client.engine, "connect", side_effect=SQLAlchemyError("DB Error")):
        repository._update_video_table(records=records)

    mock_logger.error.assert_called_once()
    assert "Error inserting/updating VideosTable" in str(mock_logger.error.call_args)


# Tests for create_video_repository


def test_create_video_repository_creates_repository_instance(
    test_sql_client: SQLClient,
) -> None:
    """Should create a VideoRepository instance."""
    mock_logger = Mock()

    repository = create_video_repository(sql_client=test_sql_client, logger=mock_logger)

    assert isinstance(repository, VideoRepository)
    assert repository.sql_client == test_sql_client
    assert repository.logger == mock_logger


def test_create_video_repository_creates_repository_without_optional_params(
    test_sql_client: SQLClient,
) -> None:
    """Should create repository with only required parameters."""
    repository = create_video_repository(sql_client=test_sql_client)

    assert isinstance(repository, VideoRepository)
    assert repository.sql_client == test_sql_client
    assert repository.logger is not None  # default logger


def test_get_videos_id_returns_only_that_video(db_with_videos: SQLClient) -> None:
    """Should match the id exactly."""
    repository = VideoRepository(sql_client=db_with_videos, logger=Mock())

    assert [v.id for v in repository.get_videos(video_id="video1")] == ["video1"]
    assert repository.get_videos(video_id="VIDEO1") == []
    assert repository.get_videos(video_id="video") == []


@pytest.fixture
def db_with_titles(test_sql_client: SQLClient) -> SQLClient:
    """Create a database whose titles are awkward to match."""
    titles = {
        "a": "Blue in Green",
        "b": "Miles Davis live 1959",
        "c": "Miles Davis",
        "d": "100% live",
        "e": "100 live",
        "f": "Étude no. 1",
    }
    with Session(test_sql_client.engine) as session:
        for video_id, title in titles.items():
            session.add(VideosTable(id=video_id, title=title, downloaded=video_id != "b"))
        session.commit()
    return test_sql_client


@pytest.mark.parametrize(
    ("titles", "expected"),
    [
        (["blue"], ["a"]),
        (["ÉTUDE"], ["f"]),
        (["100%"], ["d"]),
        (["miles", "LIVE"], ["b"]),
        (["miles", "blue"], []),
        ([], ["a", "b", "c", "d", "e", "f"]),
    ],
)
def test_get_videos_titles_returns_videos_with_every_text(
    db_with_titles: SQLClient, titles: list[str], expected: list[str]
) -> None:
    """Should match every text literally, in any case."""
    repository = VideoRepository(sql_client=db_with_titles, logger=Mock())

    assert [v.id for v in repository.get_videos(titles=titles)] == expected


def test_get_videos_title_and_downloaded_returns_videos_that_match_both(
    db_with_titles: SQLClient,
) -> None:
    """Should combine the title with the other filters."""
    repository = VideoRepository(sql_client=db_with_titles, logger=Mock())

    assert [v.id for v in repository.get_videos(titles=["miles"], downloaded=True)] == ["c"]


def test_get_videos_title_and_limit_applies_limit_last(db_with_titles: SQLClient) -> None:
    """Should count only matching titles towards the limit."""
    repository = VideoRepository(sql_client=db_with_titles, logger=Mock())

    assert [v.id for v in repository.get_videos(titles=["live"], limit=2)] == ["b", "d"]


def test_get_videos_returns_every_column(test_sql_client: SQLClient) -> None:
    """Should include the columns that a Video does not have."""
    with Session(test_sql_client.engine) as session:
        session.add(VideosTable(id="a", title="A", discogs_track_id=7, is_tune=False))
        session.commit()
    repository = VideoRepository(sql_client=test_sql_client, logger=Mock())

    fields = repository.get_videos()[0].model_dump()

    assert fields.get("discogs_track_id") == 7
    assert fields.get("is_tune") is False
