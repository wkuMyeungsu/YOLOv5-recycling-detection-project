import serial

arduino_serial = serial.Serial(
    # Window
    port='COM7',
    # 보드 레이트 (통신 속도)
    baudrate=9600,
)

def send_data_to_arduino(command):
    arduino_serial.write(command.encode())
    
def receive_data_from_arduino():
    if arduino_serial.in_waiting > 0:
        data_received = arduino_serial.read(arduino_serial.in_waiting).decode('utf-8').strip()
        return data_received
    else:
        return None
    

    

