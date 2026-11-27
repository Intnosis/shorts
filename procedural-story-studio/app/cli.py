"""Command line interface: python -m app.cli --help"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from core.config import Settings
from core.event_bus import EventBus, Progress
from core.exceptions import StudioError
from core.logging_config import setup_logging
from engine import diagnostics
from engine.models import Story
from engine.project_store import ProjectStore
from engine.rendering.export_manager import export_video, preview_still
from engine.story.story_generator import generate_story


def describe(story: Story) -> str:
    lines = [f"{story.title}  [{story.pattern}, {story.genre}, seed {story.random_seed}]"]
    lines += [f"  note: {w}" for w in story.warnings]
    lines.append("Cast: " + ", ".join(f"{c.name} ({c.role})" for c in story.characters))
    for number, scene in enumerate(story.scenes, 1):
        lines.append(f"{number}. {scene.title} - {scene.location}, {scene.shot} shot")
        for line in scene.dialogue:
            who = ("Narrator" if line.speaker_id == "narrator"
                   else story.character(line.speaker_id).name)
            lines.append(f"     {who}: {line.text}")
    return "\n".join(lines)


def _print_progress(event: Progress) -> None:
    eta = f" (about {event.eta_seconds / 60:.1f} min left)" if event.eta_seconds else ""
    print(f"\r{event.fraction:6.1%}  {event.message}{eta}".ljust(90), end="", flush=True)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="python -m app.cli", description=__doc__)
    root.add_argument("--verbose", action="store_true")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="check dependencies")
    commands.add_parser("list", help="list projects")
    for name, text in (("new", "create a project from a prompt"),
                       ("make", "create a project and render it")):
        sub = commands.add_parser(name, help=text)
        sub.add_argument("prompt")
        sub.add_argument("--seed", type=int)
        sub.add_argument("--landscape", action="store_true")
        if name == "make":
            _render_options(sub)
    show = commands.add_parser("show", help="print a project's storyboard")
    show.add_argument("project")
    render = commands.add_parser("render", help="render a project to MP4")
    render.add_argument("project")
    _render_options(render)
    still = commands.add_parser("still", help="render one preview image of a scene")
    still.add_argument("project")
    still.add_argument("scene", type=int, help="scene number, starting at 1")
    still.add_argument("--engine", choices=("eevee", "cycles", "workbench"))
    return root


def _render_options(sub: argparse.ArgumentParser) -> None:
    sub.add_argument("--quality", default="preview", choices=("draft", "preview", "final"))
    sub.add_argument("--engine", choices=("eevee", "cycles", "workbench"))
    sub.add_argument("--output", type=Path)
    sub.add_argument("--overwrite", action="store_true")


def run(args: argparse.Namespace) -> int:
    settings = Settings.load()
    if getattr(args, "engine", None):
        settings.render_engine = args.engine
    if args.command == "doctor":
        checks = diagnostics.run_checks(settings)
        print(diagnostics.format_report(checks))
        return 0 if diagnostics.all_required_ok(checks) else 1

    store = ProjectStore()
    if args.command == "list":
        for row in store.list():
            print(f"{row['id']}  {row['updated']}  {row['title']}")
        return 0
    if args.command in ("new", "make"):
        story = generate_story(args.prompt, args.seed)
        if args.landscape:
            story.output.orientation = "landscape"
        project = store.create(story)
        print(describe(story))
        print(f"\nProject id: {project}\nFolder: {store.folder(project)}")
        if args.command == "new":
            return 0
    else:
        project = args.project
        story = store.load(project)

    if args.command == "show":
        print(describe(story))
    elif args.command == "still":
        if not 1 <= args.scene <= len(story.scenes):
            raise StudioError(f"Scene must be between 1 and {len(story.scenes)}.")
        print(preview_still(story, args.scene - 1, store.folder(project), settings))
    else:
        events = EventBus()
        events.subscribe(_print_progress)
        video = export_video(story, store.folder(project), settings, args.quality,
                             args.output, events, overwrite=args.overwrite)
        store.set_video(project, video)
        print(f"\nVideo: {video}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    setup_logging(args.verbose)
    try:
        return run(args)
    except StudioError as error:
        print(f"\nError: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nStopped. Run the same command again to resume.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
