"""HandDetector.detect의 프레임당 평균 처리 시간을 잰다.

사용법:
    python scripts/benchmark_detector.py [--image 경로] [--frames 100]

사진 한 장을 640x480으로 바꿔 video 모드로 여러 번 검출한다.
처음 5장은 준비 시간을 빼기 위해 재지 않는다.
"""

import argparse
import time
from pathlib import Path

import cv2
import numpy as np

from finger_reader_lib import HandDetector

DEFAULT_IMAGE = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "hand.jpg"
WARMUP = 5


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", type=Path, default=DEFAULT_IMAGE)
    parser.add_argument("--frames", type=int, default=100)
    args = parser.parse_args()

    # cv2.imread는 Windows 한글 경로를 못 읽으므로 바이트로 읽는다.
    bgr = cv2.imdecode(np.fromfile(args.image, dtype=np.uint8), cv2.IMREAD_COLOR)
    frame = cv2.cvtColor(cv2.resize(bgr, (640, 480)), cv2.COLOR_BGR2RGB)

    with HandDetector(mode="video") as det:
        for _ in range(WARMUP):
            det.detect(frame)
        found = 0
        start = time.perf_counter()
        for _ in range(args.frames):
            found += det.detect(frame) is not None
        elapsed = time.perf_counter() - start

    print(f"frames: {args.frames}, hand found: {found}")
    print(f"average: {elapsed / args.frames * 1000:.2f} ms/frame")


if __name__ == "__main__":
    main()
