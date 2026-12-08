"""fruit_ninja.HandDetector 테스트 (tests/fixtures의 직접 촬영 사진 사용)."""

from pathlib import Path

import cv2
import numpy as np
import pytest

from fruit_ninja import HandDetector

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
# 생성자 인자와 모델 파일
# ---------------------------------------------------------------------------


def test_missing_model_file_raises_with_path(tmp_path):
    missing = tmp_path / "no_model.task"
    with pytest.raises(FileNotFoundError, match="no_model.task"):
        HandDetector(model_path=missing)
