"""Windows clipboard support for formatted HTML with a plain-text fallback."""

import ctypes
import os
from ctypes import wintypes

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002


def html_clipboard_bytes(fragment):
    """Return a CF_HTML payload with byte offsets for the HTML fragment."""
    prefix = "<html><body><!--StartFragment-->"
    suffix = "<!--EndFragment--></body></html>"
    document = (prefix + fragment + suffix).encode("utf-8")
    header_template = (
        "Version:0.9\r\n"
        "StartHTML:{start_html:010d}\r\n"
        "EndHTML:{end_html:010d}\r\n"
        "StartFragment:{start_fragment:010d}\r\n"
        "EndFragment:{end_fragment:010d}\r\n"
    )
    header_size = len(header_template.format(
        start_html=0, end_html=0, start_fragment=0, end_fragment=0
    ).encode("ascii"))
    start_html = header_size
    start_fragment = start_html + len(prefix.encode("utf-8"))
    end_fragment = start_fragment + len(fragment.encode("utf-8"))
    end_html = start_html + len(document)
    header = header_template.format(
        start_html=start_html,
        end_html=end_html,
        start_fragment=start_fragment,
        end_fragment=end_fragment,
    ).encode("ascii")
    return header + document


def copy_html(html, plain_text):
    """Put HTML and Unicode plain text on the Windows clipboard."""
    if os.name != "nt":
        raise OSError("Formatted clipboard copying is available on Windows only.")

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.RegisterClipboardFormatW.argtypes = [wintypes.LPCWSTR]
    user32.RegisterClipboardFormatW.restype = wintypes.UINT
    user32.SetClipboardData.argtypes = [wintypes.UINT, ctypes.c_void_p]
    user32.SetClipboardData.restype = ctypes.c_void_p
    user32.CloseClipboard.restype = wintypes.BOOL
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
    kernel32.GlobalFree.restype = ctypes.c_void_p

    html_format = user32.RegisterClipboardFormatW("HTML Format")
    if not html_format:
        raise ctypes.WinError(ctypes.get_last_error())
    if not user32.OpenClipboard(None):
        raise ctypes.WinError(ctypes.get_last_error())

    try:
        if not user32.EmptyClipboard():
            raise ctypes.WinError(ctypes.get_last_error())
        for clipboard_format, payload in (
            (html_format, html_clipboard_bytes(html)),
            (CF_UNICODETEXT, plain_text.encode("utf-16-le") + b"\0\0"),
        ):
            memory = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(payload))
            if not memory:
                raise ctypes.WinError(ctypes.get_last_error())
            address = kernel32.GlobalLock(memory)
            if not address:
                kernel32.GlobalFree(memory)
                raise ctypes.WinError(ctypes.get_last_error())
            ctypes.memmove(address, payload, len(payload))
            kernel32.GlobalUnlock(memory)
            if not user32.SetClipboardData(clipboard_format, memory):
                kernel32.GlobalFree(memory)
                raise ctypes.WinError(ctypes.get_last_error())
    finally:
        user32.CloseClipboard()
