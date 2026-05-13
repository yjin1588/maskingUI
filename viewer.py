import cv2
import os
import numpy as np
import json

# ================= CONFIGURATION =================
DATA_ROOT = "data" 
WINNING_DIR = os.path.join(DATA_ROOT, "winning")
LOSING_DIR = os.path.join(DATA_ROOT, "losing")
MASK_SAVE_DIR = "output_masks"
# ================================================

class MaskViewer:
    def __init__(self, winning_dir, losing_dir, mask_dir):
        self.winning_dir = winning_dir
        self.losing_dir = losing_dir
        self.mask_dir = mask_dir
        
        self.video_list = sorted([f for f in os.listdir(winning_dir) if f.endswith(('.mp4', '.avi', '.mov'))])
        self.current_idx = 0
        self.paused = False

    def apply_mask_overlay(self, frame, mask_frame, color=(0, 255, 0)):
        """비디오 프레임 위에 마스크를 반투명하게 씌움"""
        overlay = frame.copy()
        # 마스크가 있는 부분에 색상 적용
        overlay[mask_frame > 0] = color
        # 원본과 오버레이를 7:3 비율로 합성
        return cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)

    def run(self):
        cv2.namedWindow("Mask Quality Check")
        print("Commands: [Space] Pause/Play | [d] Next Video | [a] Prev Video | [q] Quit")

        while 0 <= self.current_idx < len(self.video_list):
            video_name = self.video_list[self.current_idx]
            
            cap_win = cv2.VideoCapture(os.path.join(self.winning_dir, video_name))
            cap_los = cv2.VideoCapture(os.path.join(self.losing_dir, video_name))
            
            # 마스크 로드
            win_mask_path = os.path.join(self.mask_dir, f"win_{video_name}_mask.npy")
            los_mask_path = os.path.join(self.mask_dir, f"los_{video_name}_mask.npy")
            
            win_mask = np.load(win_mask_path) if os.path.exists(win_mask_path) else None
            los_mask = np.load(los_mask_path) if os.path.exists(los_mask_path) else None

            frame_idx = 0
            while True:
                if not self.paused:
                    ret_w, frame_w = cap_win.read()
                    ret_l, frame_l = cap_los.read()
                    
                    if not ret_w or not ret_l:
                        # 무한 반복 재생
                        cap_win.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        cap_los.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        frame_idx = 0
                        continue
                    
                    # 마스크 오버레이 적용
                    if win_mask is not None and frame_idx < len(win_mask):
                        frame_w = self.apply_mask_overlay(frame_w, win_mask[frame_idx], color=(0, 255, 0)) # Green
                    if los_mask is not None and frame_idx < len(los_mask):
                        frame_l = self.apply_mask_overlay(frame_l, los_mask[frame_idx], color=(0, 0, 255)) # Red
                    
                    frame_idx += 1
                
                # 화면 병합 표시
                combined = cv2.hconcat([frame_w, frame_l])
                info_text = f"[{self.current_idx+1}/{len(self.video_list)}] {video_name} | Mask: {'OK' if win_mask is not None else 'MISSING'}"
                cv2.putText(combined, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                cv2.imshow("Mask Quality Check", combined)
                
                key = cv2.waitKey(33) & 0xFF
                if key == ord(' '):
                    self.paused = not self.paused
                elif key == ord('d'): # Next
                    self.current_idx += 1
                    break
                elif key == ord('a'): # Prev
                    self.current_idx = max(0, self.current_idx - 1)
                    break
                elif key == ord('q'):
                    return

            cap_win.release()
            cap_los.release()

        cv2.destroyAllWindows()

if __name__ == "__main__":
    viewer = MaskViewer(WINNING_DIR, LOSING_DIR, MASK_SAVE_DIR)
    viewer.run()
