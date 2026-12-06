"""CSV files that Excel opens without turning Arabic into noise.

Excel on Windows reads a CSV in the system code page unless the file starts with a UTF-8 byte
order mark. Without it, Arabic arrives as question marks or mojibake, and the person opening the
file concludes the data is broken. With it, everything works, and the file is still plain UTF-8
for every other program.

This module writes that file, and reads whatever you have: a BOM, plain UTF-8, or the legacy
Arabic code page cp1256 that older exports use.
"""

from __future__ import annotations

import csv
import io

#: The UTF-8 byte order mark, which is what tells Excel the file is UTF-8.
BOM = "\ufeff"

#: The legacy Windows Arabic code page, still found in exports from older systems.
LEGACY = "cp1256"


def write_csv(path, rows, headers=None, bom: bool = True, encoding: str = "utf-8", newline: str = "\r\n") -> str:
    """Write ``rows`` to ``path`` as a CSV Excel will open correctly.

    With ``bom`` (the default) the file starts with the UTF-8 byte order mark, which is the one
    thing that makes Excel read Arabic instead of the system code page. ``newline`` defaults to
    ``\\r\\n`` because that is what the spreadsheet programs expect. Returns the path.
    """
    with open(path, "w", encoding=encoding, newline="") as handle:
        if bom:
            handle.write(BOM)
        writer = csv.writer(handle, lineterminator=newline)
        if headers:
            writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
    return path


def to_csv_text(rows, headers=None, bom: bool = False, newline: str = "\r\n") -> str:
    """The same file as a string, for an HTTP response or a test."""
    buffer = io.StringIO()
    if bom:
        buffer.write(BOM)
    writer = csv.writer(buffer, lineterminator=newline)
    if headers:
        writer.writerow(headers)
    for row in rows:
        writer.writerow(row)
    return buffer.getvalue()


def detect_encoding(data: bytes) -> str:
    """Name the encoding of a CSV's bytes: ``"utf-8-sig"``, ``"utf-8"`` or ``"cp1256"``.

    A byte order mark settles it. Without one, UTF-8 is tried first, because a valid UTF-8
    sequence of Arabic bytes is not valid cp1256 and the other way round is not true often
    enough to matter.
    """
    if data.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return LEGACY
    return "utf-8"


def read_csv(path):
    """Read a CSV written by anyone: BOM, UTF-8 or cp1256. Returns a list of rows."""
    with open(path, "rb") as handle:
        raw = handle.read()
    encoding = detect_encoding(raw)
    text = raw.decode(encoding, errors="replace")
    if text.startswith(BOM):
        text = text[1:]
    return [row for row in csv.reader(io.StringIO(text, newline=""))]


def has_bom(path) -> bool:
    """True when the file starts with the UTF-8 byte order mark."""
    with open(path, "rb") as handle:
        return handle.read(3) == b"\xef\xbb\xbf"
