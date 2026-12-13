"""finger_reader_lib.HandDetector 테스트 (tests/fixtures의 직접 촬영 사진 사용)."""

from pathlib import Path

import cv2
import numpy as np
import pytest

from finger_reader_lib import HandDetector

FIXTURES = Path(__file__).parent / "fixtures"


def load_rgb(name):
    # cv2.imread는 Windows에서 한글 경로를 못 읽으므로 바이트로 읽어 디코딩한다.
    data = np.fromfile(FIXTURES / name, dtype=np.uint8)
    bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def is_out_of_range(point):
    x, y = point
    return not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0)


@pytest.fixture(scope="module")
def image_detector():
    with HandDetector(mode="image") as det:
        yield det


# ---------------------------------------------------------------------------
# 완료 조건: 사진별 반환값
# ---------------------------------------------------------------------------


def test_hand_photo_returns_21_points(image_detector):
    landmarks = image_detector.detect(load_rgb("hand.jpg"))
    assert landmarks is not None
    assert len(landmarks) == 21


def test_no_hand_photo_returns_none(image_detector):
    assert image_detector.detect(load_rgb("no_hand.jpg")) is None


def test_edge_photo_keeps_out_of_range_values(image_detector):
    landmarks = image_detector.detect(load_rgb("hand_edge.jpg"))
    assert landmarks is not None
    assert len(landmarks) == 21
    # 잘라 냈다면 모든 점이 0~1 안에 들어온다.
    assert any(is_out_of_range(p) for p in landmarks)


def test_return_type_matches_contract(image_detector):
    landmarks = image_detector.detect(load_rgb("hand.jpg"))
    assert type(landmarks) is list
    for point in landmarks:
        assert type(point) is tuple
        assert len(point) == 2
        assert all(type(v) is float for v in point)


# ---------------------------------------------------------------------------
# video 모드와 timestamp
# ---------------------------------------------------------------------------


def test_video_mode_with_generated_timestamps():
    frame = load_rgb("hand.jpg")
    with HandDetector(mode="video") as det:
        for _ in range(3):
            assert len(det.detect(frame)) == 21


def test_video_mode_generated_timestamp_increases_when_clock_stalls(monkeypatch):
    # 시계가 멈춰도 직전 값 + 1을 써서 MediaPipe 오류가 나지 않아야 한다.
    monkeypatch.setattr("finger_reader_lib.hand_detector.time.monotonic", lambda: 5.0)
    frame = load_rgb("no_hand.jpg")
    with HandDetector(mode="video") as det:
        assert det.detect(frame) is None
        assert det.detect(frame) is None


def test_video_mode_explicit_timestamps():
    frame = load_rgb("hand.jpg")
    with HandDetector(mode="video") as det:
        assert len(det.detect(frame, timestamp_ms=100)) == 21
        assert len(det.detect(frame, timestamp_ms=133)) == 21


@pytest.mark.parametrize("second", [100, 99])
def test_video_mode_non_increasing_timestamp_raises(second):
    frame = load_rgb("no_hand.jpg")
    with HandDetector(mode="video") as det:
        det.detect(frame, timestamp_ms=100)
        with pytest.raises(ValueError):
            det.detect(frame, timestamp_ms=second)


def test_image_mode_ignores_timestamp(image_detector):
    frame = load_rgb("hand.jpg")
    assert len(image_detector.detect(frame, timestamp_ms=5)) == 21
    assert len(image_detector.detect(frame, timestamp_ms=5)) == 21


# ---------------------------------------------------------------------------
# 생성자 인자와 모델 파일
# ---------------------------------------------------------------------------


def test_missing_model_file_raises_with_path(tmp_path):
    missing = tmp_path / "no_model.task"
    with pytest.raises(FileNotFoundError, match="no_model.task"):
        HandDetector(model_path=missing)


def test_invalid_mode_raises():
    with pytest.raises(ValueError):
        HandDetector(mode="stream")


@pytest.mark.parametrize(
    "name",
    [
        "min_hand_detection_confidence",
        "min_hand_presence_confidence",
        "min_tracking_confidence",
    ],
)
@pytest.mark.parametrize("value", [-0.1, 1.1])
def test_confidence_out_of_range_raises(name, value):
    with pytest.raises(ValueError):
        HandDetector(**{name: value})


# ---------------------------------------------------------------------------
# 잘못된 입력과 close
# ---------------------------------------------------------------------------


def test_non_array_frame_raises_type_error(image_detector):
    with pytest.raises(TypeError):
        image_detector.detect([[0, 0, 0]])


@pytest.mark.parametrize(
    "frame",
    [
        np.zeros((480, 640), dtype=np.uint8),
        np.zeros((480, 640, 4), dtype=np.uint8),
        np.zeros((480, 640, 3), dtype=np.float32),
    ],
)
def test_wrong_shape_or_dtype_raises_value_error(image_detector, frame):
    with pytest.raises(ValueError):
        image_detector.detect(frame)


def test_detect_after_close_raises():
    det = HandDetector(mode="image")
    det.close()
    det.close()  # 두 번 불러도 오류가 없다.
    with pytest.raises(RuntimeError):
        det.detect(load_rgb("hand.jpg"))


def test_with_block_closes_detector():
    with HandDetector(mode="image") as det:
        pass
    with pytest.raises(RuntimeError):
        det.detect(load_rgb("hand.jpg"))
