"""One Emoji for Your Wallet Today.

Writes exactly one emoji -- the wallet's mood today -- to
/output/entry.txt: the emoji bytes only, no trailing newline.
Python 3.13 standard library only, no network, fully deterministic.

A runtime guard validates the emoji before anything is written: the
payload must be exactly one emoji grapheme cluster -- a single code
point, Unicode category Symbol-other, inside an emoji range, with no
combining mark, variation selector, ZWJ/ZWNJ, whitespace, or second
character. Any violation fails hard and writes nothing.
"""

import sys
import unicodedata

EMOJI = "\U0001fa78"  # 🩸 BLOOD -- the wallet is bleeding today.
DEFAULT_OUTPUT = "/output/entry.txt"

# Code-point ranges that contain emoji presentation characters.
_EMOJI_RANGES = (
    (0x1F000, 0x1FAFF),  # emoticons, symbols, pictographs, blood drop
    (0x2600, 0x27BF),  # miscellaneous symbols and dingbats
    (0x2B00, 0x2BFF),  # miscellaneous symbols and arrows
)

# Code points that can never stand alone as one emoji grapheme.
_FORBIDDEN = frozenset(
    (
        0x200C,  # ZERO WIDTH NON-JOINER
        0x200D,  # ZERO WIDTH JOINER
        0xFE0E,  # VARIATION SELECTOR-15
        0xFE0F,  # VARIATION SELECTOR-16
    )
)


def validate_emoji(text: str) -> str:
    """Return ``text`` iff it is exactly one emoji grapheme cluster.

    Raises ValueError otherwise, before any file is written.
    """
    if not text:
        raise ValueError("emoji must not be empty")
    if len(text) != 1:
        raise ValueError(
            f"expected exactly one grapheme cluster, got {len(text)} code points"
        )
    ch = text
    if ord(ch) in _FORBIDDEN:
        raise ValueError(f"U+{ord(ch):04X} cannot stand alone as an emoji")
    if unicodedata.category(ch).startswith("M"):
        raise ValueError(f"U+{ord(ch):04X} is a combining mark, not an emoji")
    if unicodedata.category(ch) != "So":
        raise ValueError(
            f"U+{ord(ch):04X} has Unicode category "
            f"{unicodedata.category(ch)!r}, expected 'So'"
        )
    if ch.isspace():
        raise ValueError("emoji must not be whitespace")
    code_point = ord(ch)
    if not any(lo <= code_point <= hi for lo, hi in _EMOJI_RANGES):
        raise ValueError(
            f"U+{code_point:04X} is outside the known emoji ranges"
        )
    return text


def encode_entry(text: str) -> bytes:
    """Validate ``text`` and return its exact UTF-8 bytes (no newline)."""
    payload = validate_emoji(text).encode("utf-8")
    # Round-trip check: the bytes must decode back to the same emoji.
    if payload.decode("utf-8") != text:
        raise ValueError("encoded payload does not round-trip to the emoji")
    return payload


def write_entry(path: str) -> None:
    """Write the validated single emoji to ``path`` (bytes only).

    The payload is validated and encoded *before* the file is opened,
    so a rejected emoji never creates or truncates the output file.
    """
    payload = encode_entry(EMOJI)
    with open(path, "wb") as f:
        f.write(payload)


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    write_entry(path)


if __name__ == "__main__":
    main()
