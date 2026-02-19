import os

def rename_images(directory):
    # 디렉터리 내의 모든 파일 목록을 가져옵니다.
    files = os.listdir(directory)
    image_count = 1

    for file in files:
        # 파일 확장자를 체크하여 이미지 파일인지 확인합니다.
        if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            # 새 파일명을 생성합니다.
            new_name = f"image_{image_count}.jpg"
            old_path = os.path.join(directory, file)
            new_path = os.path.join(directory, new_name)

            # 파일 이름을 변경합니다.
            os.rename(old_path, new_path)
            print(f"Renamed {file} to {new_name}")

            image_count += 1

# 디렉터리 경로를 설정합니다. 여기서 'your_directory_path'를 원하는 경로로 바꿔주세요.
directory_path = f'D:/new_img'
rename_images(directory_path)