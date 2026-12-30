"""Let the user pick one of several videos."""

import click

from tools.commands.helpers import prompt_numbered_choice
from tools.models.models import Video

MAX_LISTED = 9


def pick_video(*, videos: list[Video]) -> Video | None:
    """Ask the user for one of the videos, or return None if they quit.

    Text that is not a number on the list narrows it to the titles that contain
    that text too.
    """
    candidates = sorted(videos, key=lambda video: video.title.casefold())

    while len(candidates) > 1:
        more = len(candidates) - MAX_LISTED
        choice = prompt_numbered_choice(
            candidates[:MAX_LISTED],
            formatter=lambda idx, video: f"{idx}. {video.title}",
            prompt_text=(f"{more} more: type" if more > 0 else "Type")
            + " more text to narrow the list, or pick one",
            allow_custom=True,
            allow_quit=True,
        )
        if choice is None:
            return None
        if isinstance(choice, Video):
            return choice

        narrowed = [video for video in candidates if video.title_contains([choice])]
        if narrowed:
            candidates = narrowed
        else:
            click.echo(f"None of these titles contains '{choice}'.")

    return candidates[0] if candidates else None
