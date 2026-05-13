import cv2
import numpy as np
import os

def create_dummy_video(path, move_type="linear"):
    # 설정: 512x320 해상도, 30프레임, 2초 분량
    width, height = 512, 320
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(path, fourcc, 30.0, (width, height))

    for i in range(60):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # 시간에 따라 움직이는 원 그리기
        if move_type == "linear":
            center_x = int(50 + i * 6)
            center_y = int(50 + i * 4)
            color = (0, 255, 0) # 초록색
        else:
            center_x = int(50 + i * 6 + np.sin(i/2) * 20)
            center_y = int(50 + i * 4 + np.cos(i/2) * 10)
            color = (0, 0, 255) # 빨간색
            
        cv2.circle(frame, (center_x, center_y), 30, color, -1)
        cv2.putText(frame, f"Frame: {i}", (10, height-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        out.write(frame)
        
    out.release()

# 데이터 경로 설정 (maskingUI 폴더 기준)
DATA_DIR = "data"
WINNING_DIR = os.path.join(DATA_DIR, "winning")
LOSING_DIR = os.path.join(DATA_DIR, "losing")

# 폴더 생성
os.makedirs(WINNING_DIR, exist_ok=True)
os.makedirs(LOSING_DIR, exist_ok=True)

# 비디오 생성
print("Generating test videos in maskingUI/data/...")
create_dummy_video(os.path.join(WINNING_DIR, "test_video_1.mp4"), "linear")
create_dummy_video(os.path.join(LOSING_DIR, "test_video_1.mp4"), "noisy")
create_dummy_video(os.path.join(WINNING_DIR, "test_video_2.mp4"), "linear")
create_dummy_video(os.path.join(LOSING_DIR, "test_video_2.mp4"), "noisy")
print("Done! Videos are ready for testing.")
