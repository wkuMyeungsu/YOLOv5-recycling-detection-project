import pandas as pd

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


print(f"pla_num : {num_plastic}")
print(f"can_num : {num_can}")