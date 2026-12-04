"""WebcamStream 테스트 (가짜 캡처 사용, 카메라 불필요)."""

import time

import numpy as np

from fruit_ninja import WebcamStream


class FakeCapture:
    def __init__(self, frames):
        self.frames = list(frames)
        self.release_count = 0

    def read(self):
        if self.frames:
            return True, self.frames.pop(0)
        return False, None

    def release(self):
        self.release_count += 1


def gray_frames(n):
    # 좌우 대칭·세 채널 같은 값 → 반전·RGB 변환을 해도 값이 그대로
    return [np.full((4, 4, 3), i, np.uint8) for i in range(1, n + 1)]


def test_thread_is_daemon():
    with WebcamStream(capture_factory=lambda: FakeCapture([])) as cam:
        assert cam._thread.daemon is True


def test_with_block_stops_within_1s_and_releases_once():
    fake = FakeCapture(gray_frames(3))
    with WebcamStream(capture_factory=lambda: fake) as cam:
        start = time.monotonic()
    assert time.monotonic() - start < 1
    assert cam._thread.is_alive() is False
    assert fake.release_count == 1
    cam.stop()
    assert fake.release_count == 1


def test_read_before_first_frame_returns_none():
    with WebcamStream(capture_factory=lambda: FakeCapture([])) as cam:
        assert cam.read() is None
        assert cam.frame_id == 0
