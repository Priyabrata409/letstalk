import time

import Quartz
from AppKit import NSPasteboard, NSPasteboardItem

_PB = NSPasteboard.generalPasteboard()
_V_KEYCODE = 9
_CMD_FLAG = Quartz.kCGEventFlagMaskCommand


def _save_pasteboard():
    saved = []
    for item in _PB.pasteboardItems() or []:
        data = {}
        for t in item.types():
            d = item.dataForType_(t)
            if d is not None:
                data[t] = d
        saved.append(data)
    return saved


def _restore_pasteboard(saved):
    _PB.clearContents()
    items = []
    for data in saved:
        item = NSPasteboardItem.alloc().init()
        for t, d in data.items():
            item.setData_forType_(d, t)
        items.append(item)
    if items:
        _PB.writeObjects_(items)


def _key_event(keycode, down):
    src = Quartz.CGEventSourceCreate(Quartz.kCGEventSourceStateHIDSystemState)
    event = Quartz.CGEventCreateKeyboardEvent(src, keycode, down)
    Quartz.CGEventSetFlags(event, _CMD_FLAG)
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)


def _paste():
    _key_event(_V_KEYCODE, True)
    _key_event(_V_KEYCODE, False)


def insert_text(text):
    """Insert text at the current cursor position via clipboard + Cmd+V.

    Preserves whatever was on the clipboard before, restoring it shortly
    after the paste so this doesn't clobber the user's clipboard.
    """
    if not text:
        return

    saved = _save_pasteboard()

    _PB.clearContents()
    _PB.setString_forType_(text, "public.utf8-plain-text")

    # Give the OS a brief moment to register the new clipboard contents
    # before the paste keystroke is sent.
    time.sleep(0.05)
    _paste()

    # Wait for the target app to read the clipboard before restoring it.
    time.sleep(0.3)
    _restore_pasteboard(saved)
