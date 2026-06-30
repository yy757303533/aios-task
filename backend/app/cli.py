from __future__ import annotations

import argparse
import json
from typing import Any

from backend.app.app import AiosTaskApp


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aios-task")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("health")
    subparsers.add_parser("workspace")

    create = subparsers.add_parser("create")
    create.add_argument("--type", dest="task_type", default=None)
    create.add_argument("--input", dest="raw_input", required=True)
    create.add_argument("--source-id", default=None)

    collect = subparsers.add_parser("collect")
    collect.add_argument("task_id")

    analyze = subparsers.add_parser("analyze")
    analyze.add_argument("task_id")

    show = subparsers.add_parser("show")
    show.add_argument("task_id")

    args = parser.parse_args(argv)
    app = AiosTaskApp()

    if args.command == "health":
        _print_json(app.health())
        return 0
    if args.command == "workspace":
        _print_json(app.workspace_status())
        return 0
    if args.command == "create":
        if args.task_type:
            task = app.create_task(args.task_type, args.raw_input, args.source_id)
        else:
            task = app.create_task_from_input(args.raw_input, args.source_id)
        _print_json(task.to_dict())
        return 0
    if args.command == "collect":
        _print_json(app.collect_task(args.task_id).to_dict())
        return 0
    if args.command == "analyze":
        _print_json(app.analyze_task(args.task_id).to_dict())
        return 0
    if args.command == "show":
        _print_json(app.get_task(args.task_id))
        return 0
    parser.error(f"unknown command: {args.command}")
    return 2


def _print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
