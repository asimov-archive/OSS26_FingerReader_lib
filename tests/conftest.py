import cv2
import pytest


@pytest.fixture(autouse=True)
def _block_real_camera(monkeypatch):
    """테스트 중 실제 카메라를 열지 못하게 cv2.VideoCapture 호출을 막는다."""

    def fail(*args, **kwargs):
        pytest.fail(
            "테스트에서 cv2.VideoCapture가 호출됨(실제 카메라 접근). "
            "필요하면 monkeypatch.setattr(cv2, 'VideoCapture', ...)로 덮어쓰세요."
        )

    monkeypatch.setattr(cv2, "VideoCapture", fail)
