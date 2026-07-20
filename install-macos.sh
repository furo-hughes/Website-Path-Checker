#!/usr/bin/env bash

set -euo pipefail

readonly REPOSITORY_URL="https://github.com/furo-hughes/Website-Path-Checker-PY.git"
readonly INSTALL_DIRECTORY="$HOME/Library/Application Support/Website-Path-Checker-PY"
readonly VIRTUAL_ENVIRONMENT="$INSTALL_DIRECTORY/.venv"
readonly EXECUTABLE_LINK="$HOME/.local/bin/website-path-checker"

status() {
    printf '[Website Path Checker] %s\n' "$1"
}

if ! xcode-select -p >/dev/null 2>&1; then
    xcode-select --install
    printf 'Finish the Xcode Command Line Tools installation prompt, then run this script again.\n' >&2
    exit 1
fi

if ! command -v brew >/dev/null 2>&1; then
    status "Installing Homebrew"
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    if [[ -x /opt/homebrew/bin/brew ]]; then
        eval "$(/opt/homebrew/bin/brew shellenv)"
    elif [[ -x /usr/local/bin/brew ]]; then
        eval "$(/usr/local/bin/brew shellenv)"
    else
        printf 'Homebrew installation did not complete successfully.\n' >&2
        exit 1
    fi
fi

status "Installing prerequisites"
brew install git python

if [[ -d "$INSTALL_DIRECTORY/.git" ]]; then
    status "Updating existing repository"
    git -C "$INSTALL_DIRECTORY" pull --ff-only
elif [[ -e "$INSTALL_DIRECTORY" ]]; then
    printf 'Installation directory exists but is not the expected Git repository: %s\n' "$INSTALL_DIRECTORY" >&2
    exit 1
else
    mkdir -p "$(dirname "$INSTALL_DIRECTORY")"
    status "Cloning repository"
    git clone "$REPOSITORY_URL" "$INSTALL_DIRECTORY"
fi

if [[ ! -f "$INSTALL_DIRECTORY/pyproject.toml" ]]; then
    printf 'The repository does not contain pyproject.toml and cannot be installed as this Python project.\n' >&2
    exit 1
fi

if [[ ! -x "$VIRTUAL_ENVIRONMENT/bin/python" ]]; then
    status "Creating virtual environment"
    python3 -m venv "$VIRTUAL_ENVIRONMENT"
fi

status "Installing Python dependencies"
"$VIRTUAL_ENVIRONMENT/bin/python" -m pip install --upgrade pip
"$VIRTUAL_ENVIRONMENT/bin/python" -m pip install --editable "$INSTALL_DIRECTORY"

if [[ -d "$INSTALL_DIRECTORY/tests" ]]; then
    "$VIRTUAL_ENVIRONMENT/bin/python" -m pip install pytest
    "$VIRTUAL_ENVIRONMENT/bin/python" -m pytest "$INSTALL_DIRECTORY/tests"
fi

mkdir -p "$HOME/.local/bin"
cat > "$EXECUTABLE_LINK" <<EOF
#!/usr/bin/env bash
exec "$VIRTUAL_ENVIRONMENT/bin/python" -m website_path_checker "\$@"
EOF
chmod +x "$EXECUTABLE_LINK"

status "Installation completed"
printf 'Program: %s\n' "$EXECUTABLE_LINK"
"$VIRTUAL_ENVIRONMENT/bin/python" -m website_path_checker --help
