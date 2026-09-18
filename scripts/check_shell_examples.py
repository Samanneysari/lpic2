#!/usr/bin/env python3
"""Parse Bash/sh Markdown examples without executing any command in them."""

import re
import shutil
import subprocess
import sys

from check_docs import ACTIVE_MARKDOWN, relative


def main():
    bash = shutil.which("bash")
    if bash is None:
        print("Cannot check examples: bash is not installed.")
        return 1
    failures = []
    count = 0
    pattern = re.compile(r"^[ \t]*(```|~~~)(?:bash|sh)[ \t]*\n(.*?)^[ \t]*\1[ \t]*$", re.MULTILINE | re.DOTALL)
    for path in ACTIVE_MARKDOWN:
        text = path.read_text(encoding="utf-8")
        for match in pattern.finditer(text):
            count += 1
            line = text[:match.start()].count("\n") + 1
            result = subprocess.run([bash, "--noprofile", "--norc", "-n"], input=match.group(2), text=True, capture_output=True, timeout=10)
            if result.returncode:
                failures.append(f"{relative(path)}:{line}: {result.stderr.strip()}")
    if failures:
        print("Shell syntax validation failed:\n" + "\n".join(failures))
        return 1
    print(f"Parsed {count} shell examples without execution. Service configuration/runtime behavior was not tested.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
