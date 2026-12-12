"""웹캠 화면에 손 랜드마크 21개를 점으로 그려 보여 주는 데모.

실행: python examples/webcam_landmarks.py
종료: 영상 창에서 q 또는 ESC (창 닫기 버튼도 가능)
      Caps Lock이나 한글 입력 상태에서는 q가 먹지 않으니 ESC를 누른다.

영상은 화면에만 보여 주고 파일로 저장하지 않는다.
"""

import time

import cv2

from finger_reader_lib import HandDetector, WebcamStream

WINDOW = "webcam landmarks (q / ESC: quit)"
INDEX_TIP = 8  # 검지 끝
# Q는 넣지 않는다: Linux에서 ← 키(0xFF51)의 하위 8비트가 ord("Q")와 같다.
QUIT_KEYS = {ord("q"), 27}  # 27은 ESC


def draw_landmarks(bgr, landmarks):
    """정규화 좌표 21개를 픽셀 좌표로 바꿔 BGR 프레임 위에 점을 그린다."""
    h, w = bgr.shape[:2]
    for i, (x, y) in enumerate(landmarks):
        # 손이 화면 가장자리에 걸리면 0~1을 벗어나므로 화면 안으로 제한한다.
        px = min(max(int(x * w), 0), w - 1)
        py = min(max(int(y * h), 0), h - 1)
        if i == INDEX_TIP:
            cv2.circle(bgr, (px, py), 8, (0, 0, 255), -1)  # 빨간 큰 점
        else:
            cv2.circle(bgr, (px, py), 4, (0, 255, 0), -1)  # 초록 작은 점


def main():
    with WebcamStream() as stream, HandDetector(mode="video") as det:
        last_id = 0
        try:
            while True:
                frame_id = stream.frame_id  # read()보다 먼저 읽는다
                if frame_id == last_id:
                    time.sleep(0.005)
                else:
                    last_id = frame_id
                    rgb = stream.read()
                    landmarks = det.detect(rgb)
                    # cv2.imshow는 BGR을 기대하므로 화면에 보여 줄 때만 바꾼다.
                    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                    if landmarks is not None:
                        draw_landmarks(bgr, landmarks)
                    cv2.imshow(WINDOW, bgr)

                if (cv2.waitKey(1) & 0xFF) in QUIT_KEYS:
                    break
                # 창 닫기 버튼으로 닫은 경우. 첫 프레임 전에는 창이 없으므로 건너뛴다.
                if last_id and cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                    break
        finally:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
