#!/usr/bin/env python3
"""pj — open a project workspace from a .pj.json config."""

import argparse
import os
import sys

from config import init_config, load_config
from window_manager import (
    ensure_workspace_exists,
    get_windows_by_workspace,
    launch_and_place,
    move_window_to_workspace,
    run_command,
)


def main():
    parser = argparse.ArgumentParser(
        description="Open a project workspace defined by .pj.json"
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to a project directory containing .pj.json (default: current directory)",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Create a default .pj.json in the project directory",
    )
    args = parser.parse_args()

    project_path = os.path.abspath(args.path)

    if not os.path.isdir(project_path):
        print(f"Error: {project_path} is not a directory")
        sys.exit(1)

    if args.init:
        init_config(project_path)
        return

    config = load_config(project_path)
    workspaces = config["workspaces"]

    # Ensure all needed workspaces exist up front (plus workspace 6 for stashing)
    max_ws = max(int(ws) for ws in workspaces)
    ensure_workspace_exists(max(max_ws, 6))

    # Check workspaces 2-5 for existing windows first (before moving anything)
    current_windows = get_windows_by_workspace()
    existing = []
    for ws in range(1, 5):  # 0-indexed: 1-4 = user workspaces 2-5
        existing.extend(current_windows.get(ws, []))

    if existing:
        print(f"Found {len(existing)} window(s) in workspaces 2-5.")
        response = input("(m)ove to workspace 6, (c)lose, or (q)uit? ").strip().lower()
        if response == "m":
            for wid in existing:
                run_command(f"wmctrl -i -r {wid} -t 5")
            print("Moved to workspace 6.")
        elif response == "c":
            for wid in existing:
                run_command(f"wmctrl -ic {wid}")
            print("Closed.")
        else:
            print("Cancelled.")
            sys.exit(0)

    # Move workspace 1 windows to workspace 6
    ws1_windows = current_windows.get(0, [])  # 0-indexed
    if ws1_windows:
        print(f"Moving {len(ws1_windows)} window(s) from workspace 1 to workspace 6...")
        for wid in ws1_windows:
            run_command(f"wmctrl -i -r {wid} -t 5")  # 0-indexed

    # Open windows workspace by workspace, in order
    for ws_key in sorted(workspaces, key=int):
        ws_num = int(ws_key)
        windows = workspaces[ws_key]

        for window in windows:
            name = window.get("name", window["command"])
            command = window["command"]
            position = window["position"]

            print(f"Opening {name} on workspace {ws_num} ({position})...")
            success = launch_and_place(command, ws_num, position, project_path)
            if not success:
                print(f"  Warning: Failed to open {name}")

    print("Done.")


if __name__ == "__main__":
    main()
