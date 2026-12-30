"""Convert downloaded videos to another file format."""

from pathlib import Path

import click

from tools.app_context import AppContext
from tools.commands.helpers import answers_from_terminal, input_is_terminal
from tools.commands.video.output_names import has_placeholder, output_paths
from tools.commands.video.picker import pick_video
from tools.models.models import Video
from tools.services.video_conversion_service import (
    ConversionError,
    VideoConversionService,
    create_video_conversion_service,
)
from tools.services.video_search_service import VideoSearchService, create_video_search_service


@click.command()
@click.option("-i", "--input", "text", help="Video id, or text in the title in any case.")
@click.argument("output", type=click.Path(path_type=Path))
@click.pass_context
def convert(ctx: click.Context, *, text: str | None, output: Path) -> None:
    """Convert downloaded videos to the format of the OUTPUT file.

    Without -i, it converts the videos that `tools video search` pipes to it. If
    there are several, it asks for one, unless the name of the OUTPUT file contains
    {title} or {id}: then it converts them all, one file each.

    \b
    Examples:
      # Convert one video, by its id or by text in the title
      tools video convert -i yv3dtaM_x3U so-what.mp3
      tools video convert -i watermelon watermelon-man.mp3

    \b
      # Convert the video that a search finds
      tools video search --title watermelon | tools video convert man.mp3

    \b
      # Convert every video that is found
      tools video convert -i watermelon '/tmp/{title}.mp3'
    """
    app_context: AppContext = ctx.obj

    if text is None and input_is_terminal():
        raise click.UsageError("Say which video with -i, or pipe in 'tools video search'.")

    output = output.expanduser()
    if not output.suffix:
        raise click.ClickException(f"'{output}' needs an extension, such as .mp3.")
    if has_placeholder(str(output.parent)):
        raise click.ClickException("{title} and {id} can only be in the file name.")
    if not output.parent.is_dir():
        raise click.ClickException(f"There is no folder '{output.parent}'.")

    converter = create_video_conversion_service()
    try:
        converter.check_format(extension=output.suffix)
        videos = _find_videos(
            text=text,
            search=create_video_search_service(video_repository=app_context.video_repository),
        )
        if has_placeholder(output.stem):
            _convert_all(videos=videos, template=output, converter=converter)
        else:
            _convert_one(videos=videos, output=output, converter=converter)
    except ConversionError as e:
        raise click.ClickException(str(e)) from e


def _find_videos(*, text: str | None, search: VideoSearchService) -> list[Video]:
    """Return the videos to choose from, and name those that cannot be used."""
    if text is None:
        lines = click.get_text_stream("stdin")
        ids = [line.split("\t")[0].strip() for line in lines]
        found = search.find_ids_with_file(video_ids=[video_id for video_id in ids if video_id])
        nothing = "There is no video to convert."
    else:
        found = search.find_with_file(text=text)
        nothing = f"No video found for '{text}'."

    for video_id in found.unknown_ids:
        click.echo(f"Left out {video_id}: it is not in the library.", err=True)
    for video in found.without_file:
        click.echo(f"Left out {video.id} ({video.title}): it has no file on disk.", err=True)

    if not found.videos:
        raise click.ClickException(nothing)
    return found.videos


def _convert_one(*, videos: list[Video], output: Path, converter: VideoConversionService) -> None:
    """Convert one of the videos, asking the user which one if there are several."""
    if len(videos) == 1:
        video = videos[0]
    else:
        with answers_from_terminal(
            error=f"Found {len(videos)} videos and there is no terminal to ask for one: narrow the"
            " search, or put {title} or {id} in the output path to convert them all."
        ):
            picked = pick_video(videos=videos)
        if picked is None:
            return
        video = picked

    source = Path(str(video.video_file))
    if output.exists():
        if output.samefile(source):
            raise click.ClickException(f"'{output}' is the video itself.")
        with answers_from_terminal(error=f"'{output}' already exists."):
            if not click.confirm(f"'{output}' already exists. Replace it?"):
                return

    converter.convert(source=source, output=output)
    click.echo(output)


def _convert_all(*, videos: list[Video], template: Path, converter: VideoConversionService) -> None:
    """Convert every video, and leave files that exist already as they are."""
    click.echo(f"Converting {len(videos)} video(s).", err=True)
    failures: list[str] = []

    for video, output in zip(videos, output_paths(template=template, videos=videos), strict=True):
        if output.exists():
            click.echo(f"Skipped '{output}': it already exists.", err=True)
            continue
        try:
            converter.convert(source=Path(str(video.video_file)), output=output)
        except ConversionError as e:
            failures.append(f"{video.id} ({video.title}): {e}")
        else:
            click.echo(output)

    if failures:
        raise click.ClickException(
            "\n".join([f"{len(failures)} of {len(videos)} videos failed.", *failures])
        )
