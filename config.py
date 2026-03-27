#!/usr/bin/env python3
"""Load and validate .pj.json config files."""

import json
import os
import sys

CONFIG_FILENAME = ".pj.json"
VALID_POSITIONS = {"left", "right", "maximize"}

DEFAULT_CONFIG = {
    "workspaces": {
        "2": [
            {"name": "terminal", "command": "gnome-terminal", "position": "maximize"}
        ]
    }
}


def init_config(project_path):
    """Create a default .pj.json in the given directory."""
    config_path = os.path.join(project_path, CONFIG_FILENAME)

    if os.path.exists(config_path):
        print(f"Error: {CONFIG_FILENAME} already exists in {project_path}")
        sys.exit(1)

    with open(config_path, 'w') as f:
        json.dump(DEFAULT_CONFIG, f, indent=2)
        f.write('\n')

    print(f"Created {config_path}")


def load_config(project_path):
    """Load and validate .pj.json from a project directory."""
    config_path = os.path.join(project_path, CONFIG_FILENAME)

    if not os.path.isfile(config_path):
        print(f"Error: No {CONFIG_FILENAME} found in {project_path}")
        sys.exit(1)

    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {config_path}: {e}")
        sys.exit(1)

    validate_config(config, config_path)
    return config


def validate_config(config, config_path):
    """Validate the structure of a .pj.json config."""
    if "workspaces" not in config:
        print(f"Error: {config_path} must contain a 'workspaces' key")
        sys.exit(1)

    workspaces = config["workspaces"]
    if not isinstance(workspaces, dict):
        print(f"Error: 'workspaces' must be an object")
        sys.exit(1)

    for ws_key, windows in workspaces.items():
        try:
            ws_num = int(ws_key)
            if ws_num < 1:
                raise ValueError
        except ValueError:
            print(f"Error: Workspace key '{ws_key}' must be a positive integer")
            sys.exit(1)

        if not isinstance(windows, list):
            print(f"Error: Workspace '{ws_key}' must contain a list of windows")
            sys.exit(1)

        for i, window in enumerate(windows):
            if "command" not in window:
                name = window.get("name", f"window {i}")
                print(f"Error: Window '{name}' in workspace {ws_key} is missing 'command'")
                sys.exit(1)

            if "position" not in window:
                name = window.get("name", f"window {i}")
                print(f"Error: Window '{name}' in workspace {ws_key} is missing 'position'")
                sys.exit(1)

            if window["position"] not in VALID_POSITIONS:
                print(f"Error: Invalid position '{window['position']}' — must be one of: {', '.join(sorted(VALID_POSITIONS))}")
                sys.exit(1)
