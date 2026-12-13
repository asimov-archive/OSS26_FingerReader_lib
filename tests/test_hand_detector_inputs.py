"""HandDetector 입력 검사 테스트 (사진 없이 검은 프레임만 사용)."""

import numpy as np
import pytest

from finger_reader_lib import HandDetector

BLANK = np.zeros((48, 64, 3), dtype=np.uint8)


@pytest.fixture
def video_detector():
    with HandDetector(mode="video") as det:
        yield det


# ---------------------------------------------------------------------------
# 크기가 0인 프레임
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("mode", ["video", "image"])
@pytest.mark.parametrize("shape", [(0, 0, 3), (0, 64, 3), (48, 0, 3)])
def test_empty_frame_raises_value_error(mode, shape):
    with HandDetector(mode=mode) as det:
        with pytest.raises(ValueError, match="empty"):
            det.detect(np.zeros(shape, dtype=np.uint8))
        # MediaPipe까지 가지 않았으므로 detector는 계속 쓸 수 있다.
        assert det.detect(BLANK) is None
    # with 블록이 끝날 때 close()도 예외 없이 끝나야 한다.


# ---------------------------------------------------------------------------
# timestamp_ms 타입
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad", [1.5, 100.0, "100", True])
def test_non_int_timestamp_raises_type_error(video_detector, bad):
    with pytest.raises(TypeError):
        video_detector.detect(BLANK, timestamp_ms=bad)


def test_rejected_timestamp_does_not_change_state(video_detector):
    video_detector.detect(BLANK, timestamp_ms=100)
    with pytest.raises(TypeError):
        video_detector.detect(BLANK, timestamp_ms=10**15 + 0.5)
    assert video_detector._last_timestamp_ms == 100
    # 자동 timestamp도 정상적으로 이어진다.
    assert video_detector.detect(BLANK) is None
    assert type(video_detector._last_timestamp_ms) is int


def test_numpy_integer_timestamp_is_accepted(video_detector):
    assert video_detector.detect(BLANK, timestamp_ms=np.int64(7)) is None
    assert video_detector._last_timestamp_ms == 7
    assert type(video_detector._last_timestamp_ms) is int


def test_image_mode_ignores_timestamp_type():
    with HandDetector(mode="image") as det:
        assert det.detect(BLANK, timestamp_ms=1.5) is None


# ---------------------------------------------------------------------------
# close
# ---------------------------------------------------------------------------


class _FailingLandmarker:
    def __init__(self):
        self.calls = 0

    def close(self):
        self.calls += 1
        raise RuntimeError("close failed")


def test_close_marks_closed_even_if_mediapipe_close_fails():
    det = HandDetector(mode="image")
    det._landmarker.close()
    failing = _FailingLandmarker()
    det._landmarker = failing

    with pytest.raises(RuntimeError, match="close failed"):
        det.close()
    det.close()  # 두 번째 호출은 아무것도 하지 않는다.
    assert failing.calls == 1
    with pytest.raises(RuntimeError, match="closed"):
        det.detect(BLANK)
