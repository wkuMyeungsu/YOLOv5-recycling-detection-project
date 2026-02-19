from IPython.display import Image
import os
import subprocess

# 현재 스크립트 파일의 디렉토리 경로를 얻습니다.
script_directory = os.path.dirname(os.path.abspath(__file__))

# 입력 이미지 파일 이름
input_test = "received_image_54.jpg"

# 입력 이미지 파일의 상대 경로
input_test_path = os.path.join(script_directory, 'input_test_here', input_test)
print(input_test_path)

# 명령어 문자열
command = f'python detect.py --weights /yolov5/runs/train/recycling_yolov5s_results3/weights/best.pt --img 450 --conf 0.1 --source "D:\pycharm_project\Corporate_connection_yolov5\src\input_test_here\received_image_54.jpg" --project /test_result/ --name test_result --exist-ok'

# 명령어 실행
result = subprocess.run(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

# 명령어 실행 결과 확인
if result.returncode == 0:
    print("명령어 실행 성공!")
    # 객체 감지 후의 이미지 표시
    output_image_path = os.path.join('/test_result/', input_test)
    if os.path.exists(output_image_path):
        Image(output_image_path)
    else:
        print("객체 감지 결과 이미지를 찾을 수 없습니다.")
else:
    print("명령어 실행 중 오류 발생:")
    print(result.stderr)
# %cd /content/yolov5/
# python train.py --img 450 --batch 30 --epochs 50 --data D:\pycharm_project\Corporate_connection_yolov5\src\dataset\data.yaml --cfg .\models\yolov5s.yaml --weights yolov5s.pt --name recycling_yolov5s_results
# python train.py --img 450 --batch 30 --epochs 50 --data D:\pycharm_project\Corporate_connection_yolov5\src\dataset\data.yaml --cfg .\models\yolov5s.yaml --weights .\runs\train\recycling_yolov5s_results3\weights\best.pt --name recycling_yolov5s_results_version2
# python train.py --img 450 --batch 30 --epochs 50 --data D:\pycharm_project\Corporate_connection_yolov5\src\dataset\data.yaml --cfg .\models\yolov5s.yaml --weights .\runs\train\recycling_yolov5s_results_version2\weights\best.pt --name recycling_yolov5s_results_version33