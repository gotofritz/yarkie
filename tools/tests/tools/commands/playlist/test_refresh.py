from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from sqlalchemy.orm import Session

from tools.cli import cli
from tools.data_access.sql_client import SQLClient
from tools.orm.schema import Base, PlaylistsTable


def test_help(runner):
    """Verify that help can be called with both --help and -h options."""
    # Test invoking the 'refresh' command with the '--help' option
    result = runner.invoke(cli, ["playlist", "refresh", "--help"])
    assert result.exit_code == 0
    assert result.output.startswith("Usage:")

    # Test invoking the 'refresh' command with the '-h' option
    result = runner.invoke(cli, ["playlist", "refresh", "-h"])
    assert result.exit_code == 0
    assert result.output.startswith("Usage:")


def test_happy_path(runner, faker):
    """Test that the refresh command completes successfully."""
    # Mock the create_archiver_service to return a mock service
    with patch("tools.commands.playlist.refresh.create_archiver_service") as mock_factory:
        mock_archiver = mock_factory.return_value
        mock_archiver.refresh_playlist.return_value = None

        # Run the command with a playlist key
        playlist_key = faker.word()
        result = runner.invoke(cli, ["playlist", "refresh", playlist_key])

        # Verify command completed successfully
        assert result.exit_code == 0
        assert "Finished" in result.output

        # Verify the archiver service was called with the correct keys
        mock_archiver.refresh_playlist.assert_called_once()
        call_kwargs = mock_archiver.refresh_playlist.call_args.kwargs
        assert "keys" in call_kwargs
        assert call_kwargs["keys"] == (playlist_key,)


@pytest.mark.parametrize("interrupt_at", ["fetch", "download"])
def test_refresh_interrupted_run_retries_unfinished_playlists_first(
    runner: CliRunner, tmp_path: Path, request: pytest.FixtureRequest, interrupt_at: str
) -> None:
    client = SQLClient(db_url=tmp_path / "yarkie.db")
    request.addfinalizer(client.engine.dispose)
    Base.metadata.create_all(client.engine)
    with Session(client.engine) as session:
        for day, key in enumerate(("a", "b", "c"), start=1):
            session.add(PlaylistsTable(id=key, title=key, last_updated=f"2024-01-0{day}"))
        session.commit()

    first = {"id": "a", "title": "A", "description": "", "entries": []}
    second = {**first, "id": "b", "entries": [{"id": "v", "title": "Video"}]}
    with (
        patch("tools.cli.create_sql_client", return_value=client),
        patch("tools.data_access.youtube_dao.YoutubeDL.extract_info") as fetch,
        patch(
            "tools.services.video_downloader_service.VideoDownloaderService.download_videos"
        ) as download,
    ):
        fetch.side_effect = [first, KeyboardInterrupt() if interrupt_at == "fetch" else second]
        download.side_effect = KeyboardInterrupt()
        interrupted = runner.invoke(cli, ["playlist", "refresh"])
        assert interrupted.exit_code == 1
        assert "Aborted" in interrupted.output
        assert download.called == (interrupt_at == "download")
        assert [call.args[0] for call in fetch.call_args_list] == ["a", "b"]

        client.engine.dispose()
        fetch.reset_mock()
        fetch.side_effect = [{**first, "id": key} for key in ("b", "c", "a")]
        retry = runner.invoke(cli, ["playlist", "refresh"])
        assert retry.exit_code == 0
        assert [call.args[0] for call in fetch.call_args_list] == ["b", "c", "a"]
