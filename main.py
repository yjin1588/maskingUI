import cv2
import os
import numpy as np
import json

# ================= CONFIGURATION =================
DATA_ROOT = "data" 
WINNING_DIR = os.path.join(DATA_ROOT, "winning")
LOSING_DIR = os.path.join(DATA_ROOT, "losing")
MASK_SAVE_DIR = "output_masks"
PROGRESS_FILE = "progress.json"
# =================================================

class MaskingApp:
    def __init__(self, winning_dir, losing_dir, save_dir):
        self.winning_dir = winning_dir
        self.losing_dir = losing_dir
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)
        
        self.video_list = sorted([f for f in os.listdir(winning_dir) if f.lower().endswith(('.mp4', '.avi', '.mov'))])
        self.current_idx = self.load_progress()
        
        self.win_boxes = [] 
        self.los_boxes = [] 
        
        self.drawing = False
        self.ix, self.iy = -1, -1
        self.temp_roi = None
        self.mode = "START"

    def load_progress(self):
        if os.path.exists(PROGRESS_FILE):
            with open(PROGRESS_FILE, 'r') as f:
                try: return json.load(f).get('current_idx', 0)
                except: return 0
        return 0

    def save_progress(self):
        with open(PROGRESS_FILE, 'w') as f:
            json.dump({'current_idx': self.current_idx}, f)

    def mouse_callback(self, event, x, y, flags, param):
        width = param['width']
        if event == cv2.EVENT_LBUTTONDOWN:
            self.drawing = True
            self.ix, self.iy = x, y
        elif event == cv2.EVENT_MOUSEMOVE:
            if self.drawing:
                self.temp_roi = (self.ix, self.iy, x, y)
        elif event == cv2.EVENT_LBUTTONUP:
            self.drawing = False
            roi = (min(self.ix, x), min(self.iy, y), abs(self.ix - x), abs(self.iy - y))
            if x < width:
                target_list = self.win_boxes
            else:
                roi = (roi[0] - width, roi[1], roi[2], roi[3])
                target_list = self.los_boxes
            
            limit = 1 if self.mode == "START" else 2
            if len(target_list) < limit:
                target_list.append(roi)
            self.temp_roi = None

    def save_3d_mask(self, video_name, boxes, num_frames, height, width):
        if len(boxes) != 2: return
        start_box, end_box = boxes[0], boxes[1]
        mask_3d = np.zeros((num_frames, height, width), dtype=np.uint8)
        
        for t in range(num_frames):
            alpha = t / (num_frames - 1)
            curr_x = int((1 - alpha) * start_box[0] + alpha * end_box[0])
            curr_y = int((1 - alpha) * start_box[1] + alpha * end_box[1])
            curr_w = int((1 - alpha) * start_box[2] + alpha * end_box[2])
            curr_h = int((1 - alpha) * start_box[3] + alpha * end_box[3])
            
            y1, y2 = max(0, curr_y), min(height, curr_y + curr_h)
            x1, x2 = max(0, curr_x), min(width, curr_x + curr_w)
            mask_3d[t, y1:y2, x1:x2] = 255
            
        np.save(os.path.join(self.save_dir, f"{video_name}_mask.npy"), mask_3d)

    def run(self):
        # cv2.namedWindow를 제거하고 imshow에서 사용할 이름만 정의합니다.
        win_name = "UI"
      
        while self.current_idx < len(self.video_list):
            video_name = self.video_list[self.current_idx]
            cap_w = cv2.VideoCapture(os.path.join(self.winning_dir, video_name))
            cap_l = cv2.VideoCapture(os.path.join(self.losing_dir, video_name))
            num_f = int(cap_w.get(cv2.CAP_PROP_FRAME_COUNT))
            w = int(cap_w.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap_w.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            while True:
                target_frame = 0 if self.mode == "START" else num_f - 1
                cap_w.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
                cap_l.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
                
                _, frame_w = cap_w.read()
                _, frame_l = cap_l.read()
                combined = cv2.hconcat([frame_w, frame_l])
                
                # 가이드 텍스트 (폰트 디렉토리 경고가 떠도 텍스트는 출력됨)
                cv2.putText(combined, f"[{self.current_idx+1}] {self.mode}", (10, 30), 1, 1.5, (255, 255, 255), 2)

                if self.temp_roi:
                    cv2.rectangle(combined, (self.temp_roi[0], self.temp_roi[1]), (self.temp_roi[2], self.temp_roi[3]), (255, 255, 0), 2)
                
                curr_win = self.win_boxes if self.mode == "START" else self.win_boxes[-1:]
                curr_los = self.los_boxes if self.mode == "START" else self.los_boxes[-1:]
                for b in curr_win: cv2.rectangle(combined, (b[0], b[1]), (b[0]+b[2], b[1]+b[3]), (0, 255, 0), 2)
                for b in curr_los: cv2.rectangle(combined, (w+b[0], b[1]), (w+b[0]+b[2], b[1]+b[3]), (0, 0, 255), 2)

                cv2.imshow(win_name, combined)
                # imshow 이후에 setMouseCallback을 호출하여 창에 연결합니다.
                cv2.setMouseCallback(win_name, self.mouse_callback, {'width': w})
                
                key = cv2.waitKey(33) & 0xFF
                if key == 13: # Enter
                    if self.mode == "START":
                        if len(self.win_boxes) == 1 and len(self.los_boxes) == 1: self.mode = "END"
                    else:
                        if len(self.win_boxes) == 2 and len(self.los_boxes) == 2:
                            self.save_3d_mask(f"win_{video_name}", self.win_boxes, num_f, h, w)
                            self.save_3d_mask(f"los_{video_name}", self.los_boxes, num_f, h, w)
                            self.current_idx += 1
                            self.save_progress()
                            self.win_boxes, self.los_boxes, self.mode = [], [], "START"
                            break
                elif key == ord('r'): self.win_boxes, self.los_boxes, self.mode = [], [], "START"
                elif key == ord('q'): return

            cap_w.release(); cap_l.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    app = MaskingApp(WINNING_DIR, LOSING_DIR, MASK_SAVE_DIR)
    app.run()
