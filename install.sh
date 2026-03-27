#!/bin/bash
# Installation script for pj

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
INSTALL_DIR="/usr/local/lib/pj"

echo "Installing pj..."

sudo mkdir -p "$INSTALL_DIR"

sudo cp "$SCRIPT_DIR/pj.py" "$INSTALL_DIR/pj.py"
sudo cp "$SCRIPT_DIR/config.py" "$INSTALL_DIR/config.py"
sudo cp "$SCRIPT_DIR/window_manager.py" "$INSTALL_DIR/window_manager.py"

sudo chmod +x "$INSTALL_DIR/pj.py"

sudo ln -sf "$INSTALL_DIR/pj.py" /usr/local/bin/pj

if [ -L /usr/local/bin/pj ] && [ -d "$INSTALL_DIR" ]; then
    echo "Installation successful! Usage:"
    echo "  pj /path/to/project   Open a project with .pj.json config"
    echo "  pj                    Open current directory's project"
else
    echo "Installation failed. Check permissions and try again."
fi
