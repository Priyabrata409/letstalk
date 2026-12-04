import threading

import AVFoundation

_MEDIA_TYPE_AUDIO = "soun"  # AVMediaTypeAudio


def ensure_microphone_access():
    """Blocks until the user grants/denies mic access, triggering the
    real macOS permission prompt (so the process shows up under
    System Settings > Privacy & Security > Microphone).

    Returns True if authorized, False otherwise.
    """
    status = AVFoundation.AVCaptureDevice.authorizationStatusForMediaType_(
        _MEDIA_TYPE_AUDIO
    )
    if status == 3:  # AVAuthorizationStatusAuthorized
        return True
    if status in (1, 2):  # restricted or denied
        return False

    # status == 0: not determined yet -> trigger the system prompt.
    done = threading.Event()
    result = {"granted": False}

    def handler(granted):
        result["granted"] = bool(granted)
        done.set()

    AVFoundation.AVCaptureDevice.requestAccessForMediaType_completionHandler_(
        _MEDIA_TYPE_AUDIO, handler
    )

    from Foundation import NSRunLoop, NSDate

    while not done.is_set():
        NSRunLoop.currentRunLoop().runUntilDate_(
            NSDate.dateWithTimeIntervalSinceNow_(0.1)
        )

    return result["granted"]
