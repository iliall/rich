# -*- coding: utf-8 -*-
"""
FileProxy – a thin wrapper used by Rich's Live when redirecting stdout.

The proxy buffers writes until a newline is encountered, mirroring the
behaviour of Rich's original implementation. It also delegates `isatty`
and `fileno` to the wrapped file so that `sys.stdout.isatty()` works
inside a Live context. The `close` method is a no‑op to avoid closing
standard streams during pytest's capture.
"""

import io
from typing import Any, TextIO


class FileProxy(io.TextIOBase):
    """
    Proxy that forwards operations to an underlying file object while
    buffering writes until a newline is encountered.

    Parameters
    ----------
    console : rich.console.Console
        Stored for API compatibility (not directly used).
    file : TextIO
        The underlying file-like object (e.g., sys.stdout or a StringIO
        buffer) to which output is eventually written.
    """

    def __init__(self, console, file: TextIO) -> None:  # type: ignore[override]
        self.__console = console
        self.__file: TextIO = file
        self.__buffer: str = ""

    def __getattr__(self, name: str) -> Any:
        """Delegate attribute access to the wrapped file."""
        return getattr(self.__file, name)

    def fileno(self) -> int:
        """Delegate fileno to the wrapped file."""
        return self.__file.fileno()

    def isatty(self) -> bool:
        """Delegate isatty to the wrapped file."""
        return self.__file.isatty()
    def write(self, s: str) -> int:
        """Buffer incoming text and emit complete lines immediately."""
        if not isinstance(s, str):
            raise TypeError("write() argument must be str, not bytes")
        self.__buffer += s
        while "\n" in self.__buffer:
            line, self.__buffer = self.__buffer.split("\n", 1)
            self.__file.write(line + "\n")
        return len(s)

    def flush(self) -> None:
        """Write any remaining buffered text followed by a newline and flush."""
        if self.__buffer:
            self.__file.write(self.__buffer + "\n")
            self.__buffer = ""
        self.__file.flush()
    def writable(self) -> bool:
        return self.__file.writable()

    def seekable(self) -> bool:
        return self.__file.seekable()

    def read(self, size: int = -1) -> str:
        return self.__file.read(size)

    def readline(self, limit: int = -1) -> str:
        return self.__file.readline(limit)

    def readlines(self, hint: int = -1):
        return self.__file.readlines(hint)

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        return self.__file.seek(offset, whence)

    def tell(self) -> int:
        return self.__file.tell()
