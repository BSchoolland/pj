#!/usr/bin/env python3
"""pj — open a project workspace from a .pj.json config."""

import argparse
import os
import sys

from config import init_config, load_config
from window_manager import ensure_workspace_exists, launch_and_place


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

    # Ensure all needed workspaces exist up front
    max_ws = max(int(ws) for ws in workspaces)
    ensure_workspace_exists(max_ws)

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
