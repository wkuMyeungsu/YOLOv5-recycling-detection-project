import os
import socket
import threading
import time
import sys

def count_images_in_folder(folder_path):
    """ 주어진 폴더에 있는 이미지 파일의 개수를 반환하는 함수 """
    return len([name for name in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, name)) and name.endswith('.jpg')])

def receive_image(client_socket, file_name):
    with open(file_name, 'wb') as image_file:
        while True:
            data = client_socket.recv(1024)
            if not data:
                break
            image_file.write(data)

def handle_client_connection(client_socket):
    signal = client_socket.recv(4)
    if signal and int.from_bytes(signal, 'little') == 1:
        image_count = 0
        file_name = f"received_image_{image_count}.jpg"
        while os.path.exists(file_name):
            image_count += 1
            file_name = f"received_image_{image_count}.jpg"
        receive_image(client_socket, file_name)
        print(f"{file_name} 저장 완료")
        # 현재 이미지 갯수 출력
        print(f"현재 이미지 갯수: {count_images_in_folder('.')}개")
    else:
        print("올바른 신호를 받지 못함")
    client_socket.close()

def accept_connections():
    while True:
        client_socket, addr = server_socket.accept()
        print(f"{addr}에서 연결되었습니다.")
        client_thread = threading.Thread(target=handle_client_connection, args=(client_socket,))
        client_thread.start()

def waiting_message():
    while True:
        time.sleep(5)
        print("서버가 클라이언트의 연결을 기다리고 있습니다.")

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('192.168.131.207', 8080))
server_socket.listen()

accept_thread = threading.Thread(target=accept_connections)
accept_thread.start()

message_thread = threading.Thread(target=waiting_message, daemon=True)
message_thread.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("서버 종료")
    server_socket.close()
    sys.exit(0)