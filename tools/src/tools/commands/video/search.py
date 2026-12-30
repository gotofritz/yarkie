"""Search for videos with filters."""

import re

import click

from tools.app_context import AppContext
from tools.commands.helpers import output_is_terminal
from tools.services.video_search_service import create_video_search_service


@click.command()
@click.option("--id", "video_id", help="Find the video with exactly this id.")
@click.option(
    "--title",
    "titles",
    multiple=True,
    help="Filter by text in the title, in any case. Repeat it to narrow the results.",
)
@click.option(
    "--downloaded",
    type=click.Choice(["0", "1"], case_sensitive=False),
    help="Filter by downloaded status (0=not downloaded, 1=downloaded).",
)
@click.option(
    "--deleted",
    type=click.Choice(["0", "1"], case_sensitive=False),
    help="Filter by deleted status (0=not deleted, 1=deleted).",
)
@click.option(
    "--limit",
    type=int,
    help="Maximum number of videos to return.",
)
@click.pass_context
def search(
    ctx: click.Context,
    *,
    video_id: str | None = None,
    titles: tuple[str, ...] = (),
    downloaded: str | None = None,
    deleted: str | None = None,
    limit: int | None = None,
) -> None:
    """Search for videos with optional filters.

    When the output is piped, each video is one line: its id, a tab and its title.

    Examples:

        # Find all videos not yet downloaded
        tools video search --downloaded 0

        # Find deleted videos
        tools video search --deleted 1

        # Find first 10 non-downloaded videos
        tools video search --downloaded 0 --limit 10

        # Find videos with both texts in the title
        tools video search --title miles --title live

        # Convert the video that is found
        tools video search --title watermelon | tools video convert watermelon-man.mp3

    Args:
        ctx: Click context object.
        video_id: Find the video with exactly this id.
        titles: Texts that the title must all contain.
        downloaded: Filter by downloaded status (0 or 1).
        deleted: Filter by deleted status (0 or 1).
        limit: Maximum number of videos to return.
    """
    app_context: AppContext = ctx.obj

    # Convert string options to boolean
    downloaded_bool = None if downloaded is None else (downloaded == "1")
    deleted_bool = None if deleted is None else (deleted == "1")

    service = create_video_search_service(video_repository=app_context.video_repository)
    videos = service.search(
        video_id=video_id,
        titles=titles,
        downloaded=downloaded_bool,
        deleted=deleted_bool,
        limit=limit,
    )

    piped = not output_is_terminal()

    if not videos:
        click.echo("No videos found matching the criteria.", err=piped)
        return

    if piped:
        for video in videos:
            # A tab or line break in the title would break up the line
            title = re.sub(r"[\t\n\v\f\r\x85\u2028\u2029]", " ", video.title)
            click.echo(f"{video.id}\t{title}")
        return

    click.echo(f"Found {len(videos)} video(s):\n")
    for video in videos:
        status_flags = []
        if video.downloaded:
            status_flags.append("downloaded")
        if video.deleted:
            status_flags.append("deleted")
        status = f" [{', '.join(status_flags)}]" if status_flags else ""

        click.echo(f"  {video.id}: {video.title}{status}")
