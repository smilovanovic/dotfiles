#!/usr/bin/env python3
"""Unwrap terminal-captured text so it can be pasted into Slack, email, etc.

Reads stdin, writes stdout:
  * drops Claude Code TUI chrome (box borders, gutter glyphs)
  * removes the common left indentation
  * rejoins hard-wrapped lines back into paragraphs and list items,
    leaving code fences, indented code, tables, headings and quotes alone
"""

import re
import sys

BOX = "─━│┃┄┅┆┇┈┉┊┋┌┍┎┏┐┑┒┓└┕┖┗┘┙┚┛├┤┬┴┼═║╔╗╚╝╠╣╦╩╬╭╮╯╰▏▕▔▁"
GUTTER = "⏺⎿✻✽✢✳●○◉◆▪▶⏵⏸∴"

FENCE = re.compile(r"^\s*(?:```|~~~)")
BULLET = re.compile(r"^(\s*)(?:[-*+•▪]|\d+[.)])\s+\S")
HEADING = re.compile(r"^\s*#{1,6}\s")
TABLE = re.compile(r"^\s*\|")
QUOTE = re.compile(r"^\s*>")
HRULE = re.compile(r"^\s*(?:[-*_]\s*){3,}$")


def blank(match):
    """Chrome becomes spaces, not nothing, so columns stay lined up."""
    return " " * len(match.group(0))


def strip_chrome(lines):
    out = []
    for raw in lines:
        line = raw.rstrip()
        body = line.strip()
        if body and not body.strip(BOX + " "):
            continue                                          # pure border line
        line = re.sub(r"\s*│\s*$", "", line)                  # right box edge
        line = re.sub(r"^\s*│ ?", blank, line)                # left box edge
        line = re.sub(rf"^\s*[{GUTTER}] ?", blank, line)      # gutter glyph
        out.append(line.rstrip())
    return out


def dedent(lines):
    widths = [len(l) - len(l.lstrip(" ")) for l in lines if l.strip()]
    n = min(widths) if widths else 0
    return [l[n:] if l.strip() else "" for l in lines]


def reflow(lines):
    out, buf, cont, fenced = [], [], False, False

    def flush():
        nonlocal buf, cont
        if buf:
            out.append(" ".join(buf))
        buf, cont = [], False

    for line in lines:
        if FENCE.match(line):
            flush()
            out.append(line)
            fenced = not fenced
            continue
        if fenced:
            out.append(line)
            continue

        stripped = line.strip()
        indent = len(line) - len(line.lstrip(" "))

        if not stripped:
            flush()
            out.append("")
            continue

        if HEADING.match(line) or TABLE.match(line) or HRULE.match(line):
            flush()
            out.append(stripped)
            continue

        if QUOTE.match(line):
            flush()
            out.append(line)
            continue

        if BULLET.match(line):
            flush()
            buf, cont = [line.rstrip()], True
            continue

        # a wrapped list item continues while it stays indented
        if cont:
            if indent:
                buf.append(stripped)
                continue
            flush()

        if buf:
            if indent >= 4:                 # indented code after a paragraph
                flush()
                out.append(line)
            else:
                buf.append(stripped)
            continue

        if indent >= 4:
            out.append(line)
            continue

        buf = [stripped]

    flush()
    return out


def squeeze(lines):
    out = []
    for line in lines:
        if not line and (not out or not out[-1]):
            continue
        out.append(line)
    while out and not out[-1]:
        out.pop()
    return out


def main():
    lines = sys.stdin.read().split("\n")
    lines = squeeze(reflow(dedent(strip_chrome(lines))))
    sys.stdout.write("\n".join(lines) + ("\n" if lines else ""))


if __name__ == "__main__":
    main()
