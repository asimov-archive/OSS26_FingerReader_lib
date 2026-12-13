# 레포 분리와 검출 API 계약

이 문서는 레포 분리 결정(#32)과, 이 레포가 메인 레포에 내보내는 손 검출 결과의 형식을 정리한다.

## 1. 레포 분리 결정

2026-11-30 팀 논의(카카오톡)에서 레포를 2개로 나누기로 했다.

| 레포 | 역할 |
|---|---|
| 이 레포 (OSS26_FingerReader_lib) | 웹캠 영상의 실시간 이미지 처리. 오픈소스 패키지로 배포 |
| 메인 레포 ([asimov-archive/OSS26-FruitNinja_app](https://github.com/asimov-archive/OSS26-FruitNinja_app)) | `main.py`, 게임 기능, 트래킹. 이 레포를 `pip install`로 가져다 씀 |

이유: 손 검출은 게임과 상관없이 다른 프로젝트에서도 쓸 수 있으므로, 게임 규칙과 분리해 독립된 패키지로 배포한다.

## 2. 데이터 흐름

```
[이 레포]
WebcamStream.read()  ─▶  HandDetector.detect()  ─▶  랜드마크 21개 (정규화 좌표) 또는 None
─────────────────────────────── 레포 경계 ───────────────────────────────
[메인 레포]
검지 끝(8번) 선택 ─▶ 픽셀 변환(화면 안으로 제한) ─▶ 스무딩·궤적 ─▶ 자르기 판정·게임
```

트래킹(검지 끝 선택, 픽셀 변환, 스무딩, 속도 계산)은 메인 레포 담당이다(#32, #36).
이 레포의 기존 게임 함수(`track_fingertip`, `detect_slice`, `save_high_score`)는 #38에서 메인 레포로 옮겼다.

## 3. HandDetector API

```python
with HandDetector(mode="video") as det:
    landmarks = det.detect(frame, timestamp_ms=None)
```

### 생성자 `HandDetector(mode="video")`

| 인자 | 값 | 설명 |
|---|---|---|
| `mode` | `"video"` (기본값) | 웹캠처럼 이어지는 프레임. 프레임마다 timestamp를 쓴다 |
| | `"image"` | 사진 한 장. timestamp가 필요 없다 |

키워드 인자 `model_path`(기본값 `None`: 패키지에 포함된 모델)와 신뢰도 기준값 3개(`min_hand_detection_confidence`, `min_hand_presence_confidence`, `min_tracking_confidence`, 기본값 0.5, 범위 0~1)도 받는다.

- 예외
    - `ValueError`: `mode`가 `"video"`·`"image"`가 아님, 신뢰도 기준값이 0~1을 벗어남
    - `TypeError`: 신뢰도 기준값이 숫자가 아님
    - `FileNotFoundError`: 모델 파일이 없음
    - `RuntimeError`: MediaPipe가 모델 파일을 열지 못함 (파일이 깨진 경우 등)

### `detect(frame, timestamp_ms=None)`

| 인자 | 설명 |
|---|---|
| `frame` | RGB numpy 배열 (4절) |
| `timestamp_ms` | `int`, 밀리초. `"video"` 모드에서 생략하면 검출기가 만든다 (6절) |

- 반환: 손이 있으면 21개 `(x, y)` 리스트, 없으면 `None` (5절)
- 예외
    - `TypeError`: `frame`이 numpy 배열이 아님, `"video"` 모드에서 `timestamp_ms`가 정수가 아님
    - `ValueError`: `frame`의 모양·dtype이 다르거나 높이·폭이 0, `"video"` 모드에서 직접 넣은 `timestamp_ms`가 직전 값보다 크지 않음
    - `RuntimeError`: `close()` 후 호출

### 자원 정리

`with` 블록을 나오면 `close()`가 호출되어 검출기 자원을 정리한다.
`with`를 쓰지 않으면 사용이 끝난 뒤 `close()`를 직접 호출한다.

## 4. 입력 형식

| 항목 | 값 |
|---|---|
| 타입 | `numpy.ndarray` |
| 모양 | `(H, W, 3)` |
| dtype | `uint8` |
| 색 순서 | **RGB** |

- `WebcamStream.read()`는 `uint8` `(H, W, 3)` RGB 프레임을 준다(#35). 그대로 넣으면 된다.
    - 기본으로 좌우 반전(거울 모드)되어 있다. `WebcamStream(mirror=False)`로 끌 수 있다.
    - 첫 프레임이 들어오기 전에는 `None`을 준다.
- `cv2.imread`로 읽은 사진은 BGR이므로 바꿔서 넣는다: `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`
- 검출기는 좌우 반전을 하지 않는다. 결과 좌표는 넣은 프레임 기준이다.

## 5. 출력 형식

| 경우 | 반환값 |
|---|---|
| 손이 검출됨 | `list[tuple[float, float]]`, 길이 21 |
| 손이 검출되지 않음 | `None` |

- 손은 1개만 검출한다(#36).
- 각 점은 `(x, y)` 정규화 좌표다. `x`는 프레임 폭, `y`는 프레임 높이로 나눈 값이고, 원점은 왼쪽 위다.
- 좌표는 보통 0~1이지만, **손이 화면 가장자리에 걸리면 0~1을 벗어날 수 있다. 이 레포는 값을 잘라 내지 않는다.**
  화면 안으로 제한하는 것은 메인 레포의 픽셀 변환이 맡는다.
- 점 번호는 MediaPipe Hand Landmarker의 순서를 따른다. 0번은 손목, **8번은 검지 끝**이다.

## 6. timestamp 규칙

`"video"` 모드에서는 timestamp가 호출할 때마다 커져야 한다.

- `timestamp_ms`를 생략하면 검출기가 `int(time.monotonic() * 1000)`으로 만든다.
- 만든 값이 직전 값보다 크지 않으면 직전 값 + 1을 쓴다. 따라서 항상 증가한다.
- `"image"` 모드에서는 timestamp를 쓰지 않는다.
- 직접 넣은 `timestamp_ms`가 직전 값보다 크지 않으면 `ValueError`를 낸다.

## 7. 사용 예제

import 경로는 #39(레포·패키지 이름 변경) 이후 바뀔 수 있다.

### 웹캠 루프

`WebcamStream`은 두 가지를 따로 준다(#35).

- `read()`: 최신 프레임의 복사본. 첫 프레임 전에는 `None`
- `frame_id` 속성: 지금까지 받은 새 프레임 수. 첫 프레임 전에는 0

같은 프레임을 두 번 검출하지 않도록 `frame_id`가 바뀐 새 프레임에만 `detect`를 호출한다.
`frame_id`를 `read()`보다 **먼저** 읽어야 그 사이에 들어온 프레임을 건너뛰지 않는다.
새 프레임이 없을 때는 잠깐 쉬어 CPU를 계속 쓰지 않게 한다.

```python
import time

from finger_reader_lib import HandDetector, WebcamStream

with WebcamStream() as stream, HandDetector(mode="video") as det:
    last_id = 0
    while True:
        frame_id = stream.frame_id  # read()보다 먼저 읽는다
        if frame_id == last_id:
            time.sleep(0.005)
            continue
        last_id = frame_id

        landmarks = det.detect(stream.read())
        if landmarks is None:
            continue
        x, y = landmarks[8]  # 검지 끝 (정규화 좌표)
        print(frame_id, x, y)
```

카메라가 도중에 끊기면 오류가 나지 않고 `frame_id`가 더 이상 늘지 않는다.
`frame_id`가 일정 시간 동안 늘지 않으면 카메라가 멈춘 것으로 본다.

### 사진 한 장

```python
import cv2

from finger_reader_lib import HandDetector

img = cv2.imread("hand.jpg")
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

with HandDetector(mode="image") as det:
    landmarks = det.detect(rgb)

if landmarks is None:
    print("손이 없음")
else:
    print(len(landmarks), landmarks[8])
```

## 8. 미결정 사항

현재 없음. 모델은 패키지에 포함하고, 신뢰도 기준값 3개는 모두 생성자 인자로 받는다 (#36).

## 9. 제외한 기능

이 레포에 넣지 않기로 한 기능이다.

- 트래킹: 검지 끝 선택, 픽셀 변환, 스무딩, 속도 계산 (메인 레포)
- 게임 기능: 자르기 판정, 최고 점수 저장 (메인 레포, #38)
- 손바닥 펴짐 판정: 쓸 곳이 없음, 일시정지가 필요해지면 메인 레포 (#41)

## 10. 참고 레포와 라이선스

- 구조 참고: [devnickverma/Fruite_Ninja_Using_OpenCV](https://github.com/devnickverma/Fruite_Ninja_Using_OpenCV)
- 이 레포에는 라이선스가 없다(#32 작성 시점 기준). 라이선스가 없으면 코드를 복사·수정할 권리가 없으므로,
  파일을 나누는 방식만 참고하고 코드는 직접 작성한다.
