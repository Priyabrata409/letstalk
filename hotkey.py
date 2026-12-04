import Quartz
from Quartz import (
    CGEventTapCreate,
    CGEventMaskBit,
    CGEventTapEnable,
    CGEventGetFlags,
    kCGHIDEventTap,
    kCGHeadInsertEventTap,
    kCGEventTapOptionListenOnly,
    kCGEventFlagsChanged,
)
from CoreFoundation import (
    CFMachPortCreateRunLoopSource,
    CFRunLoopGetCurrent,
    CFRunLoopAddSource,
    kCFRunLoopCommonModes,
)

# NX_SECONDARYFN flag bit used by macOS for the fn key.
FN_MASK = 0x800000


class FnKeyListener:
    """Watches the global fn key and fires on_press/on_release callbacks.

    Requires Accessibility + Input Monitoring permission for the process
    running this code (grant it in System Settings > Privacy & Security).
    """

    def __init__(self, on_press, on_release):
        self.on_press = on_press
        self.on_release = on_release
        self._fn_down = False
        self._tap = None
        self._run_loop_source = None

    def _callback(self, proxy, event_type, event, refcon):
        if event_type == kCGEventFlagsChanged:
            flags = CGEventGetFlags(event)
            is_down = bool(flags & FN_MASK)
            if is_down and not self._fn_down:
                self._fn_down = True
                self.on_press()
            elif not is_down and self._fn_down:
                self._fn_down = False
                self.on_release()
        return event

    def start(self):
        mask = CGEventMaskBit(kCGEventFlagsChanged)
        self._tap = CGEventTapCreate(
            kCGHIDEventTap,
            kCGHeadInsertEventTap,
            kCGEventTapOptionListenOnly,
            mask,
            self._callback,
            None,
        )
        if self._tap is None:
            raise RuntimeError(
                "Failed to create event tap. Grant Accessibility and "
                "Input Monitoring permission to this process in "
                "System Settings > Privacy & Security, then restart."
            )
        self._run_loop_source = CFMachPortCreateRunLoopSource(None, self._tap, 0)
        CFRunLoopAddSource(
            CFRunLoopGetCurrent(), self._run_loop_source, kCFRunLoopCommonModes
        )
        CGEventTapEnable(self._tap, True)
