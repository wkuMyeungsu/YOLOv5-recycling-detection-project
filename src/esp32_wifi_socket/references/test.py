import socket
import threading
import sys
import time
import serial
import subprocess
import os
import pandas as pd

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
        print(f"{file_name} 저장 완료")
    except Exception as e:
        print(f"이미지 수신 중 오류: {e}")


def handle_esp32_connection(client_socket):
    global should_receive_image, current_threads
    try:
        if should_receive_image:
            file_name = f"received_last_image.jpg"
            if not os.path.exists(file_name):  # Check if file already exists
                receive_image_from_esp32(client_socket, file_name)
                print(f"{file_name} 저장 완료")
            else:
                print(f"{file_name} already exists, not overwriting.")
            should_receive_image = False
        client_socket.close()
    finally:
        current_threads -= 1

def accept_esp32_connections(server_socket):
    global current_threads
    while True:
        if current_threads < MAX_THREADS:
            client_socket, addr = server_socket.accept()
            print(f"{addr}에서 연결되었습니다.")
            client_thread = threading.Thread(target=handle_esp32_connection, args=(client_socket,))
            client_thread.start()
            current_threads += 1

def get_detect_result():
    print("** 이미지 판독 시작! **")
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
        
        print("** 이미지 판독 결과 출력 **")
        class_count_result_path = r'D:/esp32_wifi_socket/detect_result/labels/received_last_image.txt'
        df = pd.read_csv(class_count_result_path, sep=' ', header=None)
        class_count = df[0].value_counts()

        num_plastic = int(class_count.loc[0])
        num_can = int(class_count.loc[1])

        print(f"pla_num : {num_plastic}")
        print(f"can_num : {num_can}")
        
        if num_plastic > 0 and num_can == 0:
            print("pla")
            return THIS_IS_PLASTIC
        elif num_plastic == 0 and num_can > 0:
            print("can")
            return THIS_IS_CAN
        elif num_plastic == 0 and num_can == 0:
            print("none")
            return THIS_IS_NONE
        elif num_plastic > 0 and num_can > 0:
            print("mix")
            return THIS_IS_MIXED
    except Exception as e:
        print(f"객체 감지 중 오류 발생: {e}")
        return THIS_IS_NONE
    
def main():
    # arduino_serial = serial.Serial(
    #     port='COM7',
    #     baudrate=9600,
    # )
    
    WiFi_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    WiFi_server_socket.bind(('192.168.131.207', 12345))
    WiFi_server_socket.listen()
    
    esp32_accept_thread = threading.Thread(target=accept_esp32_connections, args=(WiFi_server_socket,))
    esp32_accept_thread.start()

    global should_receive_image
    button_clicked = False

    try:
        # Removed the while loop so this block will execute only once
        data = BUTTON_CLICK
        if data == BUTTON_CLICK and not button_clicked:
            button_clicked = True
            should_receive_image = True
            time.sleep(3)
            should_receive_image = False
            time.sleep(1)
            button_clicked = False
            detect_result = get_detect_result()
            print(f"객체탐지 결과 : {detect_result}")

    except Exception as e:
        print(f"메인 루프 중 오류: {e}")
    finally:
        WiFi_server_socket.close()
        sys.exit(0)

if __name__ == "__main__":
    main()

