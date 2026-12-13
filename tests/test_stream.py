"""WebcamStream 테스트 (가짜 캡처 사용, 카메라 불필요)."""

import time

import cv2
import numpy as np
import pytest

from finger_reader_lib import WebcamStream, stream


class FakeCapture:
    def __init__(self, frames, opened=True):
        self.frames = list(frames)
        self.opened = opened
        self.release_count = 0
        self.set_calls = []

    def isOpened(self):
        return self.opened

    def set(self, prop, value):
        self.set_calls.append((prop, value))

    def read(self):
        if self.frames:
            return True, self.frames.pop(0)
        return False, None

    def release(self):
        self.release_count += 1


def gray_frames(n):
    # 좌우 대칭·세 채널 같은 값 → 반전·RGB 변환을 해도 값이 그대로
    return [np.full((4, 4, 3), i, np.uint8) for i in range(1, n + 1)]


def wait_until(cond, timeout=1):
    end = time.monotonic() + timeout
    while not cond():
        assert time.monotonic() < end, "condition not met in time"
        time.sleep(0.01)


def first_frame(frame, **kw):
    with WebcamStream(capture_factory=lambda: FakeCapture([frame]), **kw) as cam:
        wait_until(lambda: cam.frame_id == 1)
        return cam.read()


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


def test_read_returns_latest_frame_copy():
    frames = gray_frames(3)
    with WebcamStream(capture_factory=lambda: FakeCapture(frames)) as cam:
        wait_until(lambda: cam.frame_id == 3)
        got = cam.read()
        assert np.array_equal(got, frames[2])
        got[:] = 0
        assert np.array_equal(cam.read(), frames[2])


def test_mirror_flips_left_right():
    frame = np.zeros((4, 6, 3), np.uint8)
    frame[:2, :3] = 128  # 직사각형·왼쪽 위만 → 상하 반전·회전과 구분
    got = first_frame(frame)
    assert np.array_equal(got, frame[:, ::-1])
    assert np.array_equal(first_frame(frame, mirror=False), frame)


def test_bgr_to_rgb():
    got = first_frame(np.full((4, 4, 3), (255, 0, 0), np.uint8))
    assert got[0, 0].tolist() == [0, 0, 255]


@pytest.mark.parametrize("kwargs, size", [({}, (640, 480)), ({"width": 320, "height": 240}, (320, 240))])
def test_resolution_requested(kwargs, size):
    fake = FakeCapture([])
    WebcamStream(capture_factory=lambda: fake, **kwargs).start().stop()
    assert fake.set_calls == [(cv2.CAP_PROP_FRAME_WIDTH, size[0]), (cv2.CAP_PROP_FRAME_HEIGHT, size[1])]


def test_open_failure_raises_and_releases_once():
    fake = FakeCapture([], opened=False)
    cam = WebcamStream(capture_factory=lambda: fake)
    with pytest.raises(RuntimeError, match="could not be opened"):
        cam.start()
    cam.stop()
    assert fake.release_count == 1


def test_backend_and_default_factory(monkeypatch):
    assert stream._backend("win32") == cv2.CAP_DSHOW
    assert stream._backend("linux") == cv2.CAP_ANY
    monkeypatch.setattr(stream.cv2, "VideoCapture", lambda *a: a)  # 카메라를 열지 않고 인자만 기록
    monkeypatch.setattr(stream, "_backend", lambda: "B")  # OS 와 무관하게 확인
    assert WebcamStream(src=2)._capture_factory() == (2, "B")


def test_thread_error_surfaces_on_read():
    fake = FakeCapture([])
    fake.read = lambda: 1 / 0
    cam = WebcamStream(capture_factory=lambda: fake).start()
    wait_until(lambda: not cam._thread.is_alive())
    for get in (cam.read, lambda: cam.frame_id):
        with pytest.raises(RuntimeError):
            get()
    assert fake.release_count == 1


def test_start_twice_creates_one_capture_and_restart_after_stop_raises():
    WebcamStream().stop()  # start() 전 stop() 은 오류 없음 (카메라를 열지 않음)
    made = []
    cam = WebcamStream(capture_factory=lambda: made.append(1) or FakeCapture([]))
    cam.start().start().stop()
    assert len(made) == 1
    with pytest.raises(RuntimeError):
        cam.start()
