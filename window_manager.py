#!/usr/bin/env python3
"""Core window management functions for pj."""

import subprocess
import time


def run_command(command):
    """Execute a shell command and return its output."""
    try:
        return subprocess.check_output(command, shell=True, stderr=subprocess.PIPE).decode('utf-8').strip()
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {e.stderr.decode('utf-8')}")
        return ""


def get_current_windows():
    """Return the set of current window IDs."""
    output = run_command("wmctrl -l")
    return set(line.split()[0] for line in output.split('\n') if line)


def wait_for_new_window(initial_windows, max_attempts=50):
    """Wait for a new window to appear, returns set of new window IDs."""
    for attempt in range(max_attempts):
        current_windows = get_current_windows()
        new_windows = current_windows - initial_windows
        if new_windows:
            return new_windows
        time.sleep(0.2)
    print("Warning: No new window appeared within timeout")
    return set()


def ensure_workspace_exists(workspace_number):
    """Ensure the requested workspace exists (1-indexed), creating if needed."""
    try:
        current = int(run_command("gsettings get org.cinnamon.desktop.wm.preferences num-workspaces"))
        if workspace_number > current:
            run_command(f"gsettings set org.cinnamon.desktop.wm.preferences num-workspaces {workspace_number}")
            time.sleep(0.25)
        return True
    except Exception as e:
        print(f"Failed to ensure workspace exists: {e}")
        return False


def move_window_to_workspace(window_id, workspace):
    """Move a window to the specified workspace (0-indexed)."""
    try:
        if not ensure_workspace_exists(workspace + 1):
            return False

        run_command(f"wmctrl -i -a {window_id}")
        time.sleep(0.2)

        run_command(f"wmctrl -i -r {window_id} -t {workspace}")
        time.sleep(0.2)

        # Remove fullscreen if set, but don't maximize — positioning handles that
        run_command(f"wmctrl -i -r {window_id} -b remove,fullscreen")
        return True
    except Exception as e:
        print(f"Failed to move window: {e}")
        return False


SNAP_KEYS = {
    "left": "super+Left",
    "right": "super+Right",
}


def position_window(window_id, position):
    """Position a window using Cinnamon snap keybinds or wmctrl for maximize."""
    if position == "maximize":
        run_command(f"wmctrl -i -r {window_id} -b add,maximized_vert,maximized_horz")
        return True

    key = SNAP_KEYS.get(position)
    if not key:
        print(f"Unknown position: {position}")
        return False

    # Focus the window first, then send the keybind
    run_command(f"wmctrl -i -a {window_id}")
    time.sleep(0.15)
    run_command(f"xdotool key {key}")
    time.sleep(0.15)
    return True


def get_windows_by_workspace():
    """Return a dict of workspace (0-indexed) -> list of window IDs."""
    result = {}
    output = run_command("wmctrl -l")
    for line in output.split('\n'):
        if not line.strip():
            continue
        parts = line.split(None, 3)
        if len(parts) >= 3:
            window_id = parts[0]
            workspace_num = int(parts[1])
            if workspace_num not in result:
                result[workspace_num] = []
            result[workspace_num].append(window_id)
    return result


def launch_and_place(command, workspace, position, cwd):
    """Launch a command, move its window to a workspace, and position it.

    Args:
        command: Shell command to run.
        workspace: Target workspace (1-indexed, user-facing).
        position: One of "left", "right", "maximize".
        cwd: Working directory for the command.
    """
    initial_windows = get_current_windows()

    # Launch the process from the project directory
    subprocess.Popen(
        command,
        shell=True,
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )

    new_windows = wait_for_new_window(initial_windows)
    if not new_windows:
        print(f"  No window appeared for: {command}")
        return False

    # Use the newest window (highest ID)
    window_id = max(new_windows, key=lambda wid: int(wid, 16))

    if not move_window_to_workspace(window_id, workspace - 1):
        print(f"  Failed to move window to workspace {workspace}")
        return False

    if not position_window(window_id, position):
        print(f"  Failed to position window: {position}")
        return False

    return True
