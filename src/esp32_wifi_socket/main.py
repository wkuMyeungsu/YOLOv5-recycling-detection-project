import socket
import threading
import sys
import time
import serial
import subprocess
import pandas as pd
import os

BUTTON_CLICK = 'ON'

THIS_IS_NONE = '0'
THIS_IS_MIXED = '0'
THIS_IS_PLASTIC = '1'
THIS_IS_CAN = '2'

# 최대 쓰레드 수
MAX_THREADS = 5
current_threads = 0

# 이미지를 받아야 하는지 여부를 나타내는 플래그
should_receive_image = False

# 아두이노로 데이터를 전송하는 함수
def send_data_to_arduino(command, arduino_serial):
    arduino_serial.write(command.encode())

# 아두이노로 부터 데이터를 받는 함수    
def receive_data_from_arduino(arduino_serial):
    try:
        if arduino_serial.in_waiting > 0:
            data_received = arduino_serial.read(arduino_serial.in_waiting).decode('utf-8').strip()
            return data_received
    except Exception as e:
        print(f"아두이노 데이터 수신 중 오류: {e}")
        return None    

# ESP-32로 부터 이미지 데이터를 받는 함수
def receive_image_from_esp32(client_socket, file_name):
    try:
        with open(file_name, 'wb') as image_file:
            while True:
                data = client_socket.recv(1024) # 최대 1024 바이트씩 데이터 수신
                if not data: # 더이상 넘어오는 데이터가 없을 경우
                    break
                image_file.write(data) # 이미지 생성
    except Exception as e:
        print(f"이미지 수신 중 오류: {e}")


def handle_esp32_connection(client_socket):
    global should_receive_image, current_threads
    try:
        if should_receive_image:
            file_name = f"received_last_image.jpg"
            receive_image_from_esp32(client_socket, file_name)
            print(f"분리수거 사진 캡쳐 : {file_name}")
            should_receive_image = False
        client_socket.close()
    finally:
        current_threads -= 1

def accept_esp32_connections(server_socket):
    global first_connect
    global current_threads
    while True:
        if current_threads < MAX_THREADS:
            client_socket, addr = server_socket.accept()
            # print(f"{addr}에서 연결되었습니다.")
            client_thread = threading.Thread(target=handle_esp32_connection, args=(client_socket,))
            client_thread.start()
            current_threads += 1

def get_detect_result():
    print("*** 분리수거 검토 시작 ***")
    try:
        # 이미지 파일 경로 수정
        image_file_path = "received_last_image.jpg"

        subprocess.run([
            "python", "D:/esp32_wifi_socket/yolov5/detect.py",
            "--weights", "D:/esp32_wifi_socket/recycling_yolov5s_results/weights/best.pt",
            "--img", "450",
            "--conf", "0.5",
            "--source", image_file_path,  # 수정된 이미지 파일 경로 사용
            "--project", "D:/esp32_wifi_socket",
            "--save-txt",
            "--save-conf",
            "--name", "detect_result",
            "--exist-ok"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("*** 분리수거 검토 결과 ***")
        class_count_result_path = r'D:/esp32_wifi_socket/detect_result/labels/received_last_image.txt'
        df = pd.read_csv(class_count_result_path, sep=' ', header=None, names=['class', 'x_center', 'y_center', 'width', 'height', 'confidence'])

        num_plastic = 0
        num_can = 0

        confidence_list = df['confidence']
        list_index = 0
        for confidence in confidence_list:
            if float(confidence) > 0.45:
                if df['class'][list_index] == 0:
                    num_plastic = num_plastic + 1
                else:
                    num_can = num_can + 1
            list_index = list_index + 1

        print(f"플라스틱 재활용품: {num_plastic} (개)")
        print(f"캔 재활용품: {num_can} (개)")
        
        if num_plastic > 0 and num_can == 0:
            print("분리수거 상태: <플라스틱>")
            return THIS_IS_PLASTIC
        elif num_plastic == 0 and num_can > 0:
            print("분리수거 상태: <캔>")
            return THIS_IS_CAN
        elif num_plastic == 0 and num_can == 0:
            print("아무것도 올려져 있지 않은 상태입니다.")
            return THIS_IS_NONE
        elif num_plastic > 0 and num_can > 0:
            print("분리수거 되지 않은 상태입니다.")
            return THIS_IS_MIXED
    except Exception as e:
        print(f"객체 감지 중 오류 발생: {e}")
        return THIS_IS_NONE
    
def delete_file_dummy(file_path):
    if os.path.exists(file_path):
        os.remove(file_path)
    else:
        print(f"파일 '{file_path}'를 찾을 수 없습니다.")
    
def main():
    arduino_serial = serial.Serial(
        port='COM7',
        baudrate=9600,
    )
    
    WiFi_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    WiFi_server_socket.bind(('192.168.131.207', 12345))
    WiFi_server_socket.listen()
    
    esp32_accept_thread = threading.Thread(target=accept_esp32_connections, args=(WiFi_server_socket,))
    esp32_accept_thread.start()

    global should_receive_image
    button_clicked = False


    result_text_value_dummy = r'detect_result/labels/received_last_image.txt'

    try:
        while True:
            try:
                data = receive_data_from_arduino(arduino_serial)
                if data == BUTTON_CLICK and not button_clicked:
                    button_clicked = True
                    should_receive_image = True
                    time.sleep(8)
                    should_receive_image = False
                    time.sleep(2) # 추가 데이터가 넘어 올 경우, 데이터가 깨지는 것을 방지
                    button_clicked = False
                    detect_result = get_detect_result()
                    print(f"아두이노 전송 데이터 : {detect_result}\n\n")
                    # 아두이노로 결과 값 전송
                    send_data_to_arduino(detect_result, arduino_serial)
                    # 결과 텍스트 파일 정리
                    delete_file_dummy(result_text_value_dummy)

            except Exception as e:
                print(f"서버 구동 중 오류: {e}")
    except KeyboardInterrupt:
        print("프로그램 종료")
    finally:
        WiFi_server_socket.close()
        sys.exit(0)

if __name__ == "__main__":
    main()

