//#include<Adafruit_NeoPixel.h>
//#include<avr/power.h>
#include <Servo.h>   //Servo.h 라이브러리 포함


//서보모터 선언(Door1=1차, Door2=2차)
Servo Door1_Right;
Servo Door1_Left;
Servo Door2_Right;
Servo Door2_Left;

// 핀 넘버 정의
const int LED_G=11;
const int LED_R=13;
const int LED_Y=12;
const int D1_Right=8;
const int D1_Left=9;
const int D2_Right=6;
const int D2_Left=7;
const int Active=2;

//각 모터별 기본값
const int D1R_Value=80;
const int D1L_Value=95;
const int D2R_Value=90;
const int D2L_Value=100;

int Active_Value=0; //버튼 상태값 변수
char Object_Value = '2'; // 받을 결과값          (플라스틱=1, 캔=2)
char Result;             // 판단 결과값 저장 변수  (플라스틱=1, 캔=2, 아무것도없음/섞여있음=0)

void setup() {
  Serial.begin(9600);
  pinMode(Active,INPUT);
  pinMode(LED_G,OUTPUT);
  pinMode(LED_R,OUTPUT);
  pinMode(LED_Y,OUTPUT);
  
  Door1_Right.attach(D1_Right);
  Door1_Left.attach(D1_Left);
  Door2_Right.attach(D2_Right);
  Door2_Left.attach(D2_Left);

  Door1_Right.write(D1R_Value);
  Door1_Left.write(D1L_Value);
  Door2_Right.write(D2R_Value);
  Door2_Left.write(D2L_Value);
}

void loop() {
  Serial.read();  //시리얼 입력값 초기화

  // 버튼 상태 확인
  Active_Value=digitalRead(Active); 

  // 버튼이 눌렸을 때 작동
  if (Active_Value == HIGH) {
    Serial.println("ON");
    Process();
  }
}

void Process(){

  for(int Angle=0;Angle<=55;Angle++){ //1차 문 닫기
    Door1_Right.write(D1R_Value+Angle);  //목표값 10 기본값-100
    Door1_Left.write(D1L_Value-Angle); //목표값170 기본값+100
    delay(20);
  }
  
  Result=0; //처리결과 저장 변수
  Yellow_Light(); //대기 상태 표시

  while(Serial.available()==0){}  //시리얼 입력 대기
  Result = Serial.read();  //시리얼 입력 받기

  if(Result==Object_Value){ //처리결과랑 목표값이랑 비교
    Green_Light();  //정상처리 표시
    servo();  //2차 문 제어
    Serial.println("OK");
    delay(1000);
    Reset();
    
  }else{
    Red_Light();  //오류발생 표시
    Serial.println("Fail");
    delay(1000);
    Reset();
  }
}

void servo(){
  Door2_Right.write(D2R_Value+80);
  Door2_Left.write(D2L_Value-80);
  delay(1500);
  Door2_Right.write(D2R_Value);
  Door2_Left.write(D2L_Value);
  delay(1500);
  
}  //서보모터 컨트롤

void Reset(){ // 모든 장치 리셋
   // colorWipe(LED_Ring.Color(0,0,0));

  digitalWrite(LED_R,LOW);
  digitalWrite(LED_Y,LOW);
  digitalWrite(LED_G,LOW);

   for(int Angle=55;Angle>=0;Angle--){
     Door1_Right.write(D1R_Value+Angle); 
     Door1_Left.write(D1L_Value-Angle); 
     delay(20);
  }
}

void Yellow_Light(){  // 신호등 노랑색
  digitalWrite(LED_R,LOW);
  digitalWrite(LED_Y,HIGH);
  digitalWrite(LED_G,LOW);
}
void Red_Light(){ // 신호등 빨강색
  digitalWrite(LED_R,HIGH);
  digitalWrite(LED_Y,LOW);
  digitalWrite(LED_G,LOW);
}
void Green_Light(){ // 신호등 초록색
  digitalWrite(LED_R,LOW);
  digitalWrite(LED_Y,LOW);
  digitalWrite(LED_G,HIGH);
}
