# Finger Reader

Finger Reader is a Python library for developers working with webcam-based hand tracking and fingertip coordinates.

## 1. What it does

Finger Reader는 웹캠 영상이나 사진에서 손을 찾아 손 랜드마크 좌표를 돌려주는 Python 라이브러리입니다.
손가락으로 과일을 자르는 게임([OSS26-FruitNinja_app](https://github.com/asimov-archive/OSS26-FruitNinja_app))이 이 라이브러리를 가져다 쓰지만, 게임과 상관없이 다른 프로젝트에서도 쓸 수 있습니다.

주요 기능은 다음과 같습니다.

- `HandDetector`: MediaPipe Hand Landmarker로 RGB 이미지에서 손 1개의 랜드마크 21개를 검출
  - 결과는 프레임 폭·높이로 나눈 정규화 `(x, y)` 좌표이고, 손이 없으면 `None`
  - 웹캠처럼 이어지는 프레임(`"video"`)과 사진 한 장(`"image"`) 모드를 지원
- `WebcamStream`: 별도 스레드로 웹캠 프레임을 계속 읽고 가장 최근 프레임만 보관
  - 프레임은 RGB이고 기본으로 좌우 반전(거울 모드)되며, `mirror=False`로 끌 수 있음
  - `read()`는 최근 프레임의 복사본(첫 프레임 전에는 `None`), `frame_id`는 지금까지 받은 프레임 수
- 손 랜드마크 모델 파일을 패키지에 포함하므로 따로 내려받을 필요가 없음

웹캠 영상은 실시간 처리에만 쓰고 녹화·저장하지 않습니다.

게임 함수는 게임 레포로 옮겼습니다([#38](https://github.com/asimov-archive/OSS26_FingerReader_lib/issues/38)).
입력·출력 형식은 [검출 API 계약](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/docs/detection-contract.md)에 정리되어 있습니다.

## 2. Installation

Python 3.10 이상을 사용하는 환경을 대상으로 합니다.

PyPI에서 설치합니다.

```bash
pip install finger-reader-lib
```

손 랜드마크 모델 파일도 함께 설치됩니다.

## 3. Quick start

Finger Reader의 핵심 함수는 Python 코드에서 불러와 사용할 수 있습니다.

다음은 사진 한 장에서 손 랜드마크를 찾는 예제입니다. `hand.jpg`를 손이 찍힌 사진 경로로 바꿔서 실행합니다.

```python
import cv2

from finger_reader_lib import HandDetector

img = cv2.imread("hand.jpg")  # OpenCV는 BGR 순서로 읽는다
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

with HandDetector(mode="image") as det:
    landmarks = det.detect(rgb)

if landmarks is None:
    print("손이 없음")
else:
    print(len(landmarks), landmarks[8])  # 21 (검지 끝 x, y)
```

`landmarks`는 점 21개의 정규화 `(x, y)` 좌표입니다. 0번은 손목, 8번은 검지 끝입니다.
픽셀 좌표가 필요하면 `x`에 이미지 폭, `y`에 이미지 높이를 곱합니다.
실행하면 MediaPipe가 `INFO`, `WARNING` 로그를 출력하는데, 오류가 아닙니다.

### 웹캠에서 찾기

다음은 10초 동안 웹캠 프레임에서 검지 끝 좌표를 출력하는 예제입니다.

```python
import time

from finger_reader_lib import HandDetector, WebcamStream

with WebcamStream() as stream, HandDetector(mode="video") as det:
    last_id = 0
    end = time.monotonic() + 10
    while time.monotonic() < end:
        frame_id = stream.frame_id  # read()보다 먼저 읽는다
        if frame_id == last_id:  # 새 프레임이 없으면 잠깐 쉰다
            time.sleep(0.005)
            continue
        last_id = frame_id

        landmarks = det.detect(stream.read())
        if landmarks is not None:
            print(landmarks[8])  # 검지 끝 (x, y)
```

`WebcamStream`의 프레임은 이미 RGB라서 `cv2.cvtColor` 없이 그대로 넣습니다.
카메라를 열 수 없으면 `RuntimeError`가 납니다.
화면에 점 21개를 그리는 전체 데모는 [examples/webcam_landmarks.py](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/examples/webcam_landmarks.py)를 참고하세요.

### 손이 잡히지 않을 때

- `None`이 나오면: 손목부터 손가락 끝까지 손 전체가 화면 안에 있는지, 조명이 충분한지 확인합니다.
  그래도 안 되면 기준값을 낮춰 봅니다: `HandDetector(mode="image", min_hand_detection_confidence=0.3)`
- 색 순서: `detect`는 RGB 이미지를 받습니다. BGR을 그대로 넣어도 오류가 나지 않으니 `cv2.cvtColor`로 바꿨는지 확인합니다.
- `TypeError: frame must be a numpy array, got NoneType`: `cv2.imread`가 파일을 못 읽었습니다. 사진 경로를 확인합니다.
- `ValueError: frame must have shape (H, W, 3)`: 흑백(`(H, W)`)이나 RGBA(`(H, W, 4)`) 이미지입니다. 3채널 RGB로 바꿉니다.
- `ValueError: frame dtype must be uint8`: `0~1`로 나눈 `float` 이미지입니다. `uint8`(0~255)로 넣습니다.
- 사진 여러 장을 각각 검사할 때는 `mode="image"`를, 웹캠처럼 이어지는 프레임에는 `mode="video"`를 씁니다.

## 4. Dependencies

이 패키지가 의존성으로 선언한 주요 라이브러리와 패키지에 포함된 모델 파일은 다음과 같습니다.

| Library | Purpose | License |
|---|---|---|
| NumPy | 프레임 배열과 좌표 계산 | BSD-3-Clause |
| MediaPipe | 손 랜드마크 검출 | Apache-2.0 |
| OpenCV (`opencv-contrib-python`) | 웹캠 프레임 입력 | Apache-2.0 |
| Hand Landmarker 모델 (`models/hand_landmarker.task`) | 손 랜드마크 검출 모델 (패키지에 포함) | Apache-2.0 |

OpenCV는 MediaPipe도 쓰는 `opencv-contrib-python`으로 의존성에 선언되어 있습니다.
`opencv-python`을 따로 설치하면 같은 `cv2` 모듈이 겹쳐 충돌할 수 있으니 설치하지 않습니다.
OpenCV 휠에는 LGPL-2.1인 FFmpeg가 함께 들어 있습니다.

## 5. Tests

테스트 실행에 필요한 패키지를 설치합니다.

```bash
pip install -e . pytest
```

테스트를 실행합니다.

```bash
pytest
```

## 6. Documentation

프로젝트에 대한 자세한 내용은 다음 문서에서 확인할 수 있습니다.

- [Documentation](https://asimov-archive.github.io/OSS26_FingerReader_lib/)
- [API Documentation](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/docs/api.md)
- [Detection Contract](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/docs/detection-contract.md)
- [Project Proposal](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/docs/proposal.md)
- [Team Rules](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/docs/team-rules.md)

프로젝트 문서는 개발 과정에 따라 계속 업데이트할 예정입니다.

## 7. Release

현재 버전은 0.2.0입니다(`pyproject.toml`, 태그 `v0.2.0`). 바뀐 내용은 [CHANGELOG.md](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/CHANGELOG.md)에 있습니다.

- PyPI: https://pypi.org/project/finger-reader-lib/
- TestPyPI: https://test.pypi.org/project/finger-reader-lib/

## 8. Team

### Team Members

| Name | GitHub ID |
|---|---|
| 양희 | Cat0412 |
| 김민찬 | QuivyGM |
| 하나근 | nageun-ha |
| 유재준 | yj2trigger |
| 이지민 | leejimin1016 |

### Team Rules

팀의 협업 규칙은 [team-rules.md](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/docs/team-rules.md)를 참고하세요.

## 9. License

코드는 MIT License, 포함된 손 랜드마크 모델(`src/finger_reader_lib/models/hand_landmarker.task`)은 Apache-2.0입니다.

자세한 내용은 [LICENSE](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/LICENSE)(MIT)와 [models/LICENSE](https://github.com/asimov-archive/OSS26_FingerReader_lib/blob/main/src/finger_reader_lib/models/LICENSE)(Apache-2.0)를 참고하세요.