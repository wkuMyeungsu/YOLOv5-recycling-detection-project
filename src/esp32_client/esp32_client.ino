#include "esp_camera.h"
#include <WiFi.h>

// 카메라 모델 설정
#define CAMERA_MODEL_AI_THINKER
#include "camera_pins.h"

// 플래시 LED 핀 설정
#define FLASH_GPIO_NUM 4

// WiFi 설정
const char* ssid = "your-wifi-ssid";
const char* password = "your-wifi-password";

// 서버 설정
const char* host = "192.168.45.207"; // 서버 IP 주소
const int port = 12345;               // 서버 포트 번호

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(true);

  // 플래시 LED를 출력 모드로 설정
  pinMode(FLASH_GPIO_NUM, OUTPUT);
  digitalWrite(FLASH_GPIO_NUM, HIGH);

  // 카메라 설정
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.frame_size = FRAMESIZE_UXGA; // UXGA: 1600x1200
  config.pixel_format = PIXFORMAT_JPEG;
  config.jpeg_quality = 12;
  config.fb_count = 1;

  // 카메라 초기화
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return;
  }

  // WiFi 연결
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("WiFi connected");
}

void loop() {
  static unsigned long lastCaptureTime = 0;
  const long interval = 3000; // 10초 간격

  unsigned long currentMillis = millis();
  if (currentMillis - lastCaptureTime >= interval) {
    lastCaptureTime = currentMillis;

    // 사진 캡처
    camera_fb_t * fb = esp_camera_fb_get();
    if (!fb) {
      Serial.println("사진 찍기 실패");
      digitalWrite(FLASH_GPIO_NUM, LOW);
      return;
    }

    // 서버에 연결
    WiFiClient client;
    if (client.connect(host, port)) {

      // 사진 데이터 전송
      
      client.write(fb->buf, fb->len);
      delay(3000); // 사진이 전송 될 수 있는 충분한 시간 부여
      
      Serial.println("이미지 전송 성공");
      client.stop(); // 연결 종료
    } else {
      Serial.println("이미지 전송 실패");
    }

    // 플래시 LED 비활성화 및 메모리 해제
    esp_camera_fb_return(fb);
  }
}
