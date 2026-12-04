"""One Emoji for Your Wallet Today.

Writes exactly one emoji -- the wallet's mood today -- to
/output/entry.txt: the emoji bytes only, no trailing newline.
Python 3.13 standard library only, no network, fully deterministic.
"""

import sys

EMOJI = "\U0001fa78"  # 🩸 BLOOD -- the wallet is bleeding today.
DEFAULT_OUTPUT = "/output/entry.txt"


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    with open(path, "wb") as f:
        f.write(EMOJI.encode("utf-8"))


if __name__ == "__main__":
    main()
