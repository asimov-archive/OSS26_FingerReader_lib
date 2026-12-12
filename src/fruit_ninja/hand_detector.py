"""Hand landmark detection with the MediaPipe Tasks Hand Landmarker."""

import numbers
import os
import time
from pathlib import Path

import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

DEFAULT_MODEL_PATH = Path(__file__).parent / "models" / "hand_landmarker.task"

_RUNNING_MODES = {
    "video": vision.RunningMode.VIDEO,
    "image": vision.RunningMode.IMAGE,
}


class HandDetector:
    """Detect the landmarks of one hand in an RGB frame.

    Args:
        mode (str): ``"video"`` for consecutive webcam frames (uses
            timestamps and tracks the hand between frames) or ``"image"``
            for independent photos.
        model_path (str | os.PathLike | None): Path to a
            ``hand_landmarker.task`` file. ``None`` uses the model bundled
            with this package.
        min_hand_detection_confidence (float): Minimum score (0 to 1) for
            the palm detector to report a hand.
        min_hand_presence_confidence (float): Minimum score (0 to 1) for the
            landmark model to keep a detected hand.
        min_tracking_confidence (float): Minimum score (0 to 1) to keep
            tracking the hand in ``"video"`` mode instead of detecting again.

    Attributes:
        mode (str): The running mode given to the constructor, ``"video"``
            or ``"image"``.

    Raises:
        ValueError: If ``mode`` is not ``"video"`` or ``"image"``, or a
            confidence value is outside 0 to 1.
        TypeError: If a confidence value is not a number.
        FileNotFoundError: If the model file does not exist. The message
            contains the path that was tried.
        RuntimeError: If MediaPipe cannot open the model file, for example
            because it is corrupted.

    Examples:
        >>> with HandDetector(mode="image") as det:  # doctest: +SKIP
        ...     landmarks = det.detect(rgb_frame)
    """

    def __init__(
        self,
        mode: str = "video",
        *,
        model_path: "str | os.PathLike | None" = None,
        min_hand_detection_confidence: float = 0.5,
        min_hand_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        """Check the settings, load the model and create the landmarker.

        The arguments and errors are described in the class docstring.
        """
        if mode not in _RUNNING_MODES:
            raise ValueError(f'mode must be "video" or "image", got {mode!r}')
        confidences = {
            "min_hand_detection_confidence": min_hand_detection_confidence,
            "min_hand_presence_confidence": min_hand_presence_confidence,
            "min_tracking_confidence": min_tracking_confidence,
        }
        for name, value in confidences.items():
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1, got {value!r}")

        path = Path(model_path) if model_path is not None else DEFAULT_MODEL_PATH
        try:
            # 경로 대신 바이트로 넘긴다: MediaPipe는 Windows의 한글 경로를 못 연다.
            model_bytes = path.read_bytes()
        except FileNotFoundError:
            raise FileNotFoundError(f"hand landmarker model not found: {path}") from None

        options = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=model_bytes),
            running_mode=_RUNNING_MODES[mode],
            num_hands=1,
            **confidences,
        )
        self.mode = mode
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._last_timestamp_ms = None

    def detect(
        self, frame: np.ndarray, timestamp_ms: "int | None" = None
    ) -> "list[tuple[float, float]] | None":
        """Find the landmarks of one hand in a frame.

        Args:
            frame (np.ndarray): RGB image with shape ``(H, W, 3)`` and dtype
                ``uint8``. The frame is not flipped.
            timestamp_ms (int | None): Frame time in milliseconds, used only
                in ``"video"`` mode. ``None`` makes one from
                ``time.monotonic()`` that is always larger than the last one.
                Ignored in ``"image"`` mode.

        Returns:
            list[tuple[float, float]] | None: 21 normalized ``(x, y)``
            points in MediaPipe order (0 is the wrist, 8 is the index
            fingertip), or ``None`` if no hand is found. Values can be
            outside 0 to 1 when the hand crosses the frame edge; they are
            not clipped.

        Raises:
            TypeError: If ``frame`` is not a numpy array, or ``timestamp_ms``
                is not an integer in ``"video"`` mode.
            ValueError: If ``frame`` has the wrong shape or dtype, has zero
                height or width, or an explicit ``timestamp_ms`` is not
                larger than the last one in ``"video"`` mode.
            RuntimeError: If the detector has been closed.

        Examples:
            >>> landmarks = det.detect(rgb_frame)  # doctest: +SKIP
            >>> if landmarks is not None:  # doctest: +SKIP
            ...     x, y = landmarks[8]  # index fingertip, normalized
        """
        if self._landmarker is None:
            raise RuntimeError("HandDetector is closed")
        if not isinstance(frame, np.ndarray):
            raise TypeError(f"frame must be a numpy array, got {type(frame).__name__}")
        if frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError(f"frame must have shape (H, W, 3), got {frame.shape}")
        if frame.shape[0] == 0 or frame.shape[1] == 0:
            # MediaPipe에 넘기면 그래프가 오류 상태가 되어 close()까지 실패한다.
            raise ValueError(f"frame must not be empty, got {frame.shape}")
        if frame.dtype != np.uint8:
            raise ValueError(f"frame dtype must be uint8, got {frame.dtype}")

        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame))
        if self.mode == "image":
            result = self._landmarker.detect(image)
        else:
            result = self._landmarker.detect_for_video(image, self._next_timestamp(timestamp_ms))

        if not result.hand_landmarks:
            return None
        return [(float(p.x), float(p.y)) for p in result.hand_landmarks[0]]

    def _next_timestamp(self, timestamp_ms: "int | None") -> int:
        """Return the timestamp to pass to MediaPipe in ``"video"`` mode.

        Args:
            timestamp_ms (int | None): Frame time given by the caller, or
                ``None`` to make one from ``time.monotonic()``.

        Returns:
            int: A timestamp in milliseconds that is larger than the last
            one. It is saved as the new last timestamp.

        Raises:
            TypeError: If ``timestamp_ms`` is not ``None`` or an integer.
            ValueError: If an explicit ``timestamp_ms`` is not larger than
                the last one.
        """
        if timestamp_ms is not None:
            # float를 저장하면 이후 자동 값까지 float가 되어 MediaPipe 호출이 계속 실패한다.
            if isinstance(timestamp_ms, bool) or not isinstance(timestamp_ms, numbers.Integral):
                raise TypeError(
                    f"timestamp_ms must be an int, got {type(timestamp_ms).__name__}"
                )
            timestamp_ms = int(timestamp_ms)
        last = self._last_timestamp_ms
        if timestamp_ms is None:
            timestamp_ms = int(time.monotonic() * 1000)
            # 같은 밀리초에 두 번 불리면 직전 값 + 1로 밀어 항상 증가시킨다.
            if last is not None and timestamp_ms <= last:
                timestamp_ms = last + 1
        elif last is not None and timestamp_ms <= last:
            raise ValueError(
                f"timestamp_ms must increase: got {timestamp_ms}, last was {last}"
            )
        self._last_timestamp_ms = timestamp_ms
        return timestamp_ms

    def close(self) -> None:
        """Release the detector. Calling it again does nothing."""
        landmarker, self._landmarker = self._landmarker, None
        if landmarker is not None:
            landmarker.close()

    def __enter__(self) -> "HandDetector":
        """Return this detector for use in a ``with`` block."""
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        """Close the detector when the ``with`` block ends.

        Exceptions raised inside the block are not suppressed.
        """
        self.close()
