"""Read webcam frames on a background thread and keep only the latest one."""

import threading
from collections.abc import Callable

import cv2
import numpy as np


class WebcamStream:
    """Webcam reader that keeps the most recent frame from a daemon thread.

    The game loop calls ``read()`` without waiting for the camera.
    A stream that has been stopped cannot be started again; create a new one.

    Args:
        src: Camera index passed to ``cv2.VideoCapture``.
        capture_factory: Callable returning a capture object with ``read()``
            and ``release()``. Defaults to opening ``src`` with OpenCV.
            Tests pass a fake capture here.
    """

    def __init__(self, src: int = 0, *, capture_factory: Callable[[], object] | None = None):
        self._capture_factory = capture_factory or (lambda: cv2.VideoCapture(src))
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
            RuntimeError: If the stream was already stopped.
        """
        if self._stopped.is_set():
            raise RuntimeError("stream already stopped; create a new one")
        if self._thread is not None:
            return self
        cap = self._capture_factory()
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
                with self._lock:
                    self._frame = frame
                    self._frame_id += 1
        finally:
            cap.release()

    def read(self) -> "np.ndarray | None":
        """Return a copy of the latest frame.

        Returns:
            The latest frame as a numpy array, or ``None`` before the first frame.
        """
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    @property
    def frame_id(self) -> int:
        """int: Number of new frames received so far (0 before the first frame)."""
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
