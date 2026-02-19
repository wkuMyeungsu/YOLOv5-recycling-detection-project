# YOLOv5 기반 재활용 분류 프로젝트

대학교 3학년 시절 진행한 재활용 분류 프로젝트입니다.
Arduino UNO + ESP32-CAM + Python(YOLOv5) 조합으로, 촬영된 이미지를 분류해 분리수거 동작으로 연결하는 것을 목표로 했습니다.

## 1. 프로젝트 개요

### 핵심 아이디어
- 버튼 입력(Arduino) -> 이미지 촬영(ESP32-CAM) -> 객체 탐지(YOLOv5) -> 분류 결과 반환(Arduino)
- 분류 대상: 플라스틱 / 캔 / 혼합 / 미검출

### 현재 상태(2026-02-19 기준)
- 하드웨어(Arduino, ESP32) 실물 없이 정리 중
- 코드 리팩토링보다 구조 정리와 포트폴리오 문서화를 우선 진행

## 2. 디렉터리 구조

```text
YOLOv5-recycling-detection/
  src/
    arduino_uno_control/          # Arduino 제어 코드
    esp32_client/                 # ESP32-CAM 전송 코드
    esp32_wifi_socket/            # PC 서버 + YOLO 추론 연동 코드(핵심)
    archive/                      # 과거/중복 실험본 보관 (GitHub 제외)
```

## 3. 시스템 흐름

1. Arduino 버튼 입력 감지
2. ESP32-CAM 이미지 촬영 후 소켓 전송
3. PC(`src/esp32_wifi_socket/main.py`)에서 이미지 수신
4. YOLOv5 `detect.py` 실행
5. 결과 라벨 파싱 후 Arduino로 분류값 송신

## 4. 현재 가능한 검증 범위 (하드웨어 없이)

### 가능한 검증
- YOLO 추론 단독 실행
- 이미지 입력 -> 결과 이미지/라벨 생성 확인
- 결과 라벨 파싱 로직 점검

### 불가능한 검증
- 실제 버튼/서보/LED 동작
- 실제 카메라 전송 안정성
- 하드웨어 타이밍 이슈

## 5. 빠른 시작 (소프트웨어 전용)

아래는 하드웨어 없이 YOLO 추론만 확인하는 최소 경로입니다.

### 1) 이동
```powershell
cd src/esp32_wifi_socket/yolov5
```

### 2) 의존성 설치
```powershell
pip install -r requirements.txt
```

### 3) 추론 실행 예시
```powershell
python detect.py --weights ../recycling_yolov5s_results/weights/best.pt --img 450 --conf 0.5 --source ../test_images/image_62.jpg --project ../detect_result --name demo --exist-ok --save-txt --save-conf
```

### 4) 결과 확인
- 이미지 결과: `src/esp32_wifi_socket/detect_result/demo/`
- 라벨 결과: `src/esp32_wifi_socket/detect_result/demo/labels/`

## 6. 핵심 파일

- `src/esp32_wifi_socket/main.py`: 서버/추론/시리얼 연동 핵심
- `src/arduino_uno_control/arduino_uno_control.ino`: Arduino 제어
- `src/esp32_client/esp32_client.ino`: ESP32-CAM 촬영/전송
- `src/esp32_wifi_socket/recycling_yolov5s_results/weights/best.pt`: 학습 가중치

## 7. 한계점

- 경로, IP, COM 포트 등 하드코딩 요소 존재
- 현재는 하드웨어 미보유 상태로 통합 테스트 불가
- 과거 실험 흔적이 있어 추가 정리가 필요

## 8. 다음 단계

- 수일 내 포트폴리오 공개 가능한 문서/데모 완성
- 구조 정리 유지, 코드 리팩토링은 하드웨어 검증 가능 시점에 진행
- README 기반 재현성(software-only) 우선 확보