# Changelog

## 0.2.0 - 2026-12-13

게임 함수 모음이던 패키지를 웹캠 손 검출 라이브러리로 바꾼 첫 배포입니다.

### Added
- `HandDetector`: MediaPipe Hand Landmarker로 손 랜드마크 21개를 정규화 좌표로 검출 (#47, #51)
- `WebcamStream`: 별도 스레드로 웹캠을 읽고 최신 프레임만 보관, 거울 반전·RGB 변환 (#46, #61)
- 손 랜드마크 모델 파일을 패키지에 포함 (#45)
- 웹캠 랜드마크 데모 예제 (#62)

### Changed
- 배포 이름을 `finger-slash-oss26`에서 `finger-reader-lib`로, 모듈 이름을 `fruit_ninja`에서 `finger_reader_lib`로 변경 (#69)

### Removed
- 게임 함수(`detect_slice`, `track_fingertip`, `save_high_score`)와 그 테스트를 게임 레포로 이전 (#63)
