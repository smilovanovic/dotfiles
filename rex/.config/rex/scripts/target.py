"""Turn selected text into something `open` can handle, or print nothing.

Reads the selection on stdin and the pane's working directory from PANE_CWD
(a path or a file:// URL, as Rex reports it). Handles:
  * URLs (any scheme) and bare www. hosts, even when wrapped across lines
  * absolute, ~ and relative paths, resolved against the pane's cwd
  * trailing :line[:col] as printed by compilers, grep and Claude Code
"""
import os
import re
import sys
from urllib.parse import unquote, urlparse

WRAP = "<>()[]{}\"'`,;"


def trim(text):
    # drop surrounding brackets/quotes; a trailing period is sentence punctuation,
    # a leading one is part of ./ or ../
    return text.strip(WRAP).rstrip(".").strip(WRAP)


def pane_cwd():
    cwd = os.environ.get("PANE_CWD") or ""
    if cwd.startswith("file://"):
        cwd = unquote(urlparse(cwd).path)
    return cwd or os.path.expanduser("~")


def as_url(text):
    text = trim(re.sub(r"\s+", "", text))  # rejoin URLs wrapped across lines
    if text.startswith("www."):
        text = "https://" + text
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://\S+$", text):
        return text
    return None


def as_path(text, cwd):
    # Try the selection as-is first (paths may contain spaces), then with
    # whitespace removed in case it wrapped across lines.
    for candidate in (trim(text.strip()), trim(re.sub(r"\s+", "", text))):
        if not candidate:
            continue
        # file.md:12 or file.md:12:4 -> file.md
        for path in (candidate, re.sub(r"(:\d+){1,2}$", "", candidate)):
            path = os.path.expanduser(path)
            if not os.path.isabs(path):
                path = os.path.join(cwd, path)
            if os.path.exists(path):
                return os.path.normpath(path)
    return None


text = sys.stdin.read()
target = as_url(text) or as_path(text, pane_cwd())
if target:
    print(target)
