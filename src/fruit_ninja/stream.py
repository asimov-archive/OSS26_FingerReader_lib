"""Read webcam frames on a background thread and keep only the latest one."""

import sys
import threading
from collections.abc import Callable

import cv2
import numpy as np


def _backend(platform: str | None = None) -> int:
    """Return the OpenCV capture backend: DirectShow on Windows, otherwise auto."""
    platform = platform or sys.platform
    return cv2.CAP_DSHOW if platform == "win32" else cv2.CAP_ANY


class WebcamStream:
    """Webcam reader that keeps the most recent frame from a daemon thread.

    The game loop calls ``read()`` without waiting for the camera.
    The constructor does not open the camera. ``start()`` or entering a ``with``
    block opens it, and raises ``RuntimeError`` there if it cannot be opened.
    A stream that has been stopped cannot be started again; create a new one.

    Frames are RGB and mirrored by default, so detected coordinates are mirrored
    too. If the camera stops sending frames, ``frame_id`` stops growing; use a time limit.

    Args:
        src: Camera index passed to ``cv2.VideoCapture``.
        width: Requested frame width; the camera may deliver another size.
        height: Requested frame height; the camera may deliver another size.
        mirror: Flip frames left-right like a mirror.
        capture_factory: Callable returning a capture with ``isOpened``,
            ``set``, ``read`` and ``release``. Defaults to OpenCV with the
            OS backend; tests pass a fake capture here.
    """

    def __init__(self, src: int = 0, *, width: int = 640, height: int = 480, mirror: bool = True,
                 capture_factory: Callable[[], object] | None = None):
        self._src = src
        self._size = (width, height)
        self._mirror = mirror
        self._capture_factory = capture_factory or (lambda: cv2.VideoCapture(src, _backend()))
        self._error = None
        self._frame = None
        self._frame_id = 0
        self._lock = threading.Lock()
        self._stopped = threading.Event()
        self._thread = None

    def start(self) -> "WebcamStream":
        """Open the capture and start the reader thread.

        Calling it again while running does nothing.

        Returns:
            This stream, so ``WebcamStream().start()`` can be chained.

        Raises:
            RuntimeError: If already stopped or the camera cannot be opened.
        """
        if self._stopped.is_set():
            raise RuntimeError("stream already stopped; create a new one")
        if self._thread is not None:
            return self
        cap = self._capture_factory()
        if not cap.isOpened():
            cap.release()
            raise RuntimeError(f"camera {self._src!r} could not be opened")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._size[0])
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._size[1])
        self._thread = threading.Thread(target=self._loop, args=(cap,), daemon=True)
        self._thread.start()
        return self

    def _loop(self, cap):
        # cap stays local to this thread, so only this thread releases it, once.
        try:
            while not self._stopped.is_set():
                ok, frame = cap.read()
                if not ok:
                    self._stopped.wait(0.01)
                    continue
                if self._mirror:
                    frame = cv2.flip(frame, 1)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                with self._lock:
                    self._frame = frame
                    self._frame_id += 1
        except Exception as e:  # surface it on read() instead of dying silently
            self._error = e
        finally:
            cap.release()

    def read(self) -> "np.ndarray | None":
        """Return a copy of the latest frame.

        Returns:
            The latest RGB frame (mirrored by default), or ``None`` before the first frame.

        Raises:
            RuntimeError: If the capture thread failed.
        """
        if self._error is not None:
            raise RuntimeError("capture thread failed") from self._error
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    @property
    def frame_id(self) -> int:
        """int: Number of new frames received so far (0 before the first frame).

        Raises:
            RuntimeError: If the capture thread failed.
        """
        if self._error is not None:
            raise RuntimeError("capture thread failed") from self._error
        with self._lock:
            return self._frame_id

    def stop(self) -> None:
        """Stop the reader thread and wait up to 1 second for it to end.

        Safe to call more than once or before ``start()`` (the stream then
        cannot be started). The capture is released by the thread itself
        when it ends; if the thread is still blocked after 1 second, the
        capture is released later.
        """
        self._stopped.set()
        if self._thread is not None:
            self._thread.join(timeout=1)

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()
