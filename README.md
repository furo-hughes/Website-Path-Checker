# Website Path Checker

A fast, concurrent command-line tool for checking the availability of website paths using HTTP **HEAD** requests with an automatic **GET** fallback for servers that do not support the HEAD method.

The application is designed for developers, penetration testers, security professionals, and system administrators who need to quickly verify large numbers of website paths while minimizing bandwidth usage.

> **Disclaimer**
>
> This software must only be used against systems for which you have explicit authorization to perform automated HTTP requests. The author assumes no responsibility for misuse of this software.

---

# Features

* Fast concurrent HTTP requests using a configurable thread pool
* Uses **HEAD** requests by default to minimize bandwidth usage
* Automatically retries with **GET** when a server responds with **HTTP 405 (Method Not Allowed)**
* Supports local and remote path lists
* Automatic path normalization and duplicate removal
* Colorized console output
* HTTP redirect detection without following redirects
* Configurable request timeout
* Optional TLS certificate verification disable switch
* Thread-safe HTTP session reuse
* Comprehensive error handling
* Fully tested using `pytest`

---

# Requirements

* Python **3.11** or newer

---

# Installation

Clone the repository:

```bash
git clone https://github.com/your-name/website-path-checker.git
cd website-path-checker
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment.

### Windows CMD

```cmd
.venv\Scripts\activate.bat
```

### Windows PowerShell

```powershell
.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the project:

```bash
python -m pip install -e .
```

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

---

# Usage

The application is designed to be executed entirely from the command line.

The `-url` argument is **required**.

The `-list` argument is **optional**.

If no path list is specified, the application automatically loads:

```text
subdomains.txt
```

from the current working directory.

---

## Required arguments

### `-url`

Specifies the target website.

Example:

```text
-url=https://example.com/
```

---

## Optional arguments

### `-list`

Specifies the source of the path list.

The source may be either:

* a local UTF-8 text file
* an HTTP or HTTPS text file

Examples:

Local file:

```text
-list="Y:\Lists\subdomains.txt"
```

Remote file:

```text
-list=https://example.com/subdomains.txt
```

---

### `--workers`

Maximum number of concurrent worker threads.

Default:

```text
10
```

Example:

```text
--workers=20
```

---

### `--timeout`

HTTP request timeout in seconds.

Default:

```text
5
```

Example:

```text
--timeout=10
```

---

### `--no-tls-verification`

Disables TLS certificate verification.

This option should only be used in controlled environments.

Example:

```text
--no-tls-verification
```

---

# Examples

Use the default local path list:

```bash
website-path-checker -url=https://example.com/
```

Use a custom local path list:

```bash
website-path-checker \
-url=https://example.com/ \
-list="Y:\Lists\subdomains.txt"
```

Use a remote path list:

```bash
website-path-checker \
-url=https://example.com/ \
-list=https://raw.githubusercontent.com/user/project/main/subdomains.txt
```

Increase worker count:

```bash
website-path-checker \
-url=https://example.com/ \
--workers=25
```

Increase timeout:

```bash
website-path-checker \
-url=https://example.com/ \
--timeout=15
```

---

# Path List Format

The path list must be a UTF-8 encoded plain text file.

Example:

```text
/
admin
login
dashboard
contact
robots.txt
api
images
```

Lines beginning with `#` are treated as comments.

Example:

```text
# Administrative pages

admin
login

# API

api
```

Duplicate paths are automatically removed while preserving the original order.

Leading slashes are optional.

The following entries are considered equivalent:

```text
admin
/admin
///admin
```

---

# HTTP Behaviour

For every path the application performs the following steps:

1. Send an HTTP HEAD request.
2. If the server returns **405 Method Not Allowed**, automatically retry using GET.
3. Do not follow redirects.
4. Record:

* HTTP status code
* response time
* redirect target (if present)
* request method used
* network errors

---

# Console Output

Example:

```text
Website Path Checker

Base URL: https://example.com
Unique paths: 512
Workers: 10
Timeout: 5 seconds

[200] HEAD https://example.com/
[301] HEAD https://example.com/old -> https://example.com/new
[404] HEAD https://example.com/admin
[500] HEAD https://example.com/api
[NETWORK ERROR] HEAD https://example.com/login
```

Summary:

```text
Summary

Checked: 512
Successful: 421
Redirections: 28
Client errors: 52
Server errors: 6
Network errors: 5
```

---

# Exit Codes

| Exit Code | Description                                          |
| --------- | ---------------------------------------------------- |
| 0         | Successful execution                                 |
| 1         | Failed to load the specified path list               |
| 2         | Invalid or missing command-line arguments            |
| 3         | One or more network errors occurred during execution |

---

# Development

Run all tests:

```bash
pytest
```

Run tests with verbose output:

```bash
pytest -v
```

Generate coverage information:

```bash
pytest --cov=website_path_checker
```

Run Ruff:

```bash
ruff check .
```

Automatically format the code:

```bash
ruff format .
```

Run MyPy:

```bash
mypy src tests
```

Create a distribution package:

```bash
python -m build
```

---

# Project Structure

```text
website-path-checker/
├── src/
│   └── website_path_checker/
├── tests/
├── pyproject.toml
├── README.md
├── LICENSE
└── subdomains.txt
```

---

# Dependencies

Runtime:

* requests
* colorama

Development:

* pytest
* pytest-cov
* responses
* mypy
* ruff
* build

---

# License

This project is licensed under the MIT License.

See the `LICENSE` file for details.

# Website Path Checker Python Bootstrap Installers

The scripts clone `https://github.com/furo-hughes/Website-Path-Checker-PY.git`, install Git and Python where needed, create an isolated virtual environment, install the project, and run its tests when present.

## Windows

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install-windows.ps1
```

Installation directory:

```text
%LOCALAPPDATA%\Programs\Website-Path-Checker-PY
```

## Linux

```bash
chmod +x install-linux.sh
./install-linux.sh
```

Installation directory:

```text
${XDG_DATA_HOME:-~/.local/share}/Website-Path-Checker-PY
```

## macOS

```bash
chmod +x install-macos.sh
./install-macos.sh
```

Installation directory:

```text
~/Library/Application Support/Website-Path-Checker-PY
```

Windows can request winget confirmation. Linux can request a sudo password. macOS can display Xcode Command Line Tools or Homebrew prompts.
