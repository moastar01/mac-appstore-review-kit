#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pace.py - used only when recording the README animation.

Runs the REAL script (preflight.py / explain.py from skills/appstore-review/scripts)
and prints its output line by line with a short pause, so a viewer can follow it
on screen. It never changes, adds or removes a character of the output; it also
keeps colours only when the real script would print them (stdout is a terminal).

  python3 pace.py preflight.py BadMac.app --top 4
"""
import os
import pty
import subprocess
import sys
import time

SCRIPTS = os.path.join(os.path.dirname(os.path.realpath(sys.argv[0])), "..", "..", "skills", "appstore-review", "scripts")


def emit(line):
    sys.stdout.write(line)
    sys.stdout.flush()
    plain = line.strip()
    # a short beat after each finding, a quick pace for everything else
    time.sleep(0.5 if "FAIL" in plain else (0.03 if not plain else 0.07))


def main():
    name, args = sys.argv[1], sys.argv[2:]
    cmd = [sys.executable, "-u", os.path.join(SCRIPTS, name)] + args
    if sys.stdout.isatty():
        master, slave = pty.openpty()
        p = subprocess.Popen(cmd, stdout=slave, stderr=subprocess.STDOUT, stdin=sys.stdin)
        os.close(slave)
        buf = b""
        while True:
            try:
                chunk = os.read(master, 4096)
            except OSError:
                break
            if not chunk:
                break
            buf += chunk
            while b"\n" in buf:
                one, buf = buf.split(b"\n", 1)
                emit(one.decode("utf-8", "replace").rstrip("\r") + "\n")
        if buf:
            emit(buf.decode("utf-8", "replace"))
        return p.wait()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=sys.stdin)
    try:
        for raw in p.stdout:
            emit(raw.decode("utf-8", "replace"))
    finally:
        p.stdout.close()
    return p.wait()


if __name__ == "__main__":
    try:
        code = main()
        sys.stdout.flush()
        sys.exit(code)
    except BrokenPipeError:
        # the reader (for example head) closed early: stay silent
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
