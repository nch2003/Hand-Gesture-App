import cv2
import time
from collections import deque
import numpy as np
import pyautogui
from cvzone.HandTrackingModule import HandDetector
from math import hypot


class GestureController:
    def __init__(self):

        self.detector = HandDetector(detectionCon=0.9, maxHands=1)
        self.buffer_size = 25
        self.index_finger_positions = deque(maxlen=self.buffer_size)
        self.middle_finger_positions = deque(maxlen=self.buffer_size)

        self.volume_mode = 'index'
        self.volume_cooldown_thumb = 1.5 
        self.last_thumb_action_time = None

        self.mute_unmute_mode = 'palm'
        self.mute_gesture_start_time = None

        self.next_prev_mode = 'index_middle' 
        self.next_prev_start_time = None

        self.play_pause_mode = "palm"
        self.play_pause_start_time = None

        self.min_rotation_threshold = 15
        self.min_movement_threshold = 20
        self.min_movement = 100
        
        self.last_pause_play_time = 0
        self.play_pause_cooldown = 2
        self.hand_hold_start = None
        self.play_pause_toggle = False
        self.last_swipe_time = 0
        self.swipe_cooldown = 3
        self.two_fingers_up_toggle = False
        self.fingers_up_toggle = False
        self.mute_unmute_start = None

    def set_volume_mode(self, mode):
        if mode in ['index', 'thumb']:
            self.volume_mode = mode


    def set_selected_hand(self, hand):
        self.selected_hand = hand

    def process_frame(self, frame, selected_hand='right'):
        frame = cv2.flip(frame, 1)
        hands, frame = self.detector.findHands(frame, draw=False)
        
        action = ""
        hand_name = "None"
        self.last_action = ''
        self.last_hand = ''
        self.last_action_time = 0
        

        if hands:
            hand = hands[0]
            original_type = hand["type"]
            hand_name = "Right" if original_type == "Left" else "Left"

            cv2.putText(frame, f"Hand: {hand_name}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            hand_type = hand["type"].lower() 
            if 'type' in hand:
                detected_hand_type = hand['type']  

                if (selected_hand == 'left' and detected_hand_type != 'Right') or \
                (selected_hand == 'right' and detected_hand_type != 'Left'):
                    return frame, "Ignored", "Wrong Hand"
            fingers = self.detector.fingersUp(hand)
            lmList = hand['lmList']

            wrist_x, wrist_y = lmList[0][0], lmList[0][1]
            top_right = True

            if top_right:
                if self.volume_mode == 'index' and fingers == [0, 1, 0, 0, 0]:
                    index_tip_z = lmList[8][2]
                    index_pip_z = lmList[6][2]

                    if index_tip_z < index_pip_z - 10:
                        index_finger_x, index_finger_y = lmList[8][0], lmList[8][1]
                        self.index_finger_positions.append((index_finger_x, index_finger_y))
                        cv2.circle(frame, (index_finger_x, index_finger_y), 8, (0, 255, 0), -1)

                        if len(self.index_finger_positions) == self.buffer_size:
                            points = np.array(self.index_finger_positions)
                            centroid_x = np.mean(points[:, 0])
                            centroid_y = np.mean(points[:, 1])
                            angles = np.arctan2(points[:, 1] - centroid_y, points[:, 0] - centroid_x)
                            angle_changes = np.diff(angles)
                            angle_changes = np.mod(angle_changes + np.pi, 2 * np.pi) - np.pi
                            total_rotation = np.sum(angle_changes)
                            movement_distance = np.linalg.norm(points[-1] - points[0])
                            volume_steps = int(abs(total_rotation) * 0.35)

                            if abs(total_rotation) > self.min_rotation_threshold and movement_distance > self.min_movement_threshold:
                                for _ in range(volume_steps):
                                    pyautogui.press('volumeup' if total_rotation > 0 else 'volumedown')
                                print("Volume")
                                self.last_action = "Volume Up" if total_rotation > 0 else "Volume Down"
                                self.last_action_time = time.time()
                                self.index_finger_positions.clear()

                elif self.volume_mode == 'thumb' and fingers == [1, 0, 0, 0, 0]:
                    current_time = time.time()
                    if self.last_thumb_action_time is None:
                        self.last_thumb_action_time = current_time
                    if current_time - self.last_thumb_action_time > self.volume_cooldown_thumb:
                        thumb_tip_y = lmList[4][1]
                        thumb_base_y = lmList[2][1]

                        if thumb_tip_y < thumb_base_y - 20:
                            for _ in range(4):
                                pyautogui.press('volumeup')
                            print("Thumbs Up - Volume Up")
                            self.last_action = "Volume Up"

                        elif thumb_tip_y > thumb_base_y + 20:
                            for _ in range(4):
                                pyautogui.press('volumedown')
                            print("Thumbs Down - Volume Down")
                            self.last_action = "Volume Down"

                        self.last_thumb_action_time = None

                # Play/pause gesture
                if fingers == [1, 1, 1, 1, 1]:
                    # self.play_pause_toggle = False
                    self.fingers_up_toggle = True
                    current_time = time.time()
                    if self.hand_hold_start is None:
                        self.hand_hold_start = current_time

                    if self.play_pause_mode == "palm" and current_time - self.hand_hold_start > 1 and (current_time - self.last_pause_play_time > self.play_pause_cooldown):
                        pyautogui.press('playpause')
                        print('Play/Pause')
                        self.last_action = "Play/Pause"
                        self.last_action_time = current_time
                        self.play_pause_toggle = True
                        self.last_pause_play_time = current_time
                        self.hand_hold_start = None
                # Mute/unmute gesture
                elif self.play_pause_mode == "index_pinky" and fingers == [0, 1, 0, 0, 1]:
                    if self.play_pause_start_time is None:
                        self.play_pause_start_time = time.time()
                    if time.time() - self.play_pause_start_time > 1:
                        pyautogui.press('playpause')
                        print("Play/Pause (Index & Pinky)")
                        self.last_action = "Play/Pause"
                        self.play_pause_start_time = None

                elif self.mute_unmute_mode == 'palm' and fingers == [0, 0, 0, 0, 0] and self.fingers_up_toggle and self.play_pause_toggle == False:
                    current_time = time.time()
                    if self.mute_unmute_start is None:
                        self.mute_unmute_start = current_time
                    if current_time - self.mute_unmute_start > 1:
                        pyautogui.press('volumemute')
                        print("Mute/Unmute")
                        self.last_action = "Mute/Unmute"
                        self.last_action_time = current_time
                        self.fingers_up_toggle = False
                        self.mute_unmute_start = None
                elif self.mute_unmute_mode == 'fingers' and fingers == [0, 1, 1, 0, 0]:
                        ix_tip = lmList[8]
                        ix_pip = lmList[6]
                        mid_tip = lmList[12]
                        mid_pip = lmList[10]

                        index_forward = abs(ix_tip[1] - ix_pip[1]) < 30
                        middle_forward = abs(mid_tip[1] - mid_pip[1]) < 30
                        parallel_y = abs(ix_tip[1] - mid_tip[1]) < 30
                        spaced_apart = abs(ix_tip[0] - mid_tip[0]) > 40

                        current_time = time.time()
                        if index_forward and middle_forward and parallel_y and spaced_apart:
                            if self.mute_gesture_start_time is None or current_time - self.mute_gesture_start_time >= 1:
                                pyautogui.press('volumemute')
                                print("Mute/Unmute (Index & Middle)")
                                self.last_action = "Mute/Unmute"
                                self.mute_gesture_start_time = current_time
                        else:
                            self.mute_gesture_start_time = None
                    
                else:
                    self.hand_hold_start = None
                    self.mute_unmute_start = None
                    self.fingers_up_toggle = False
                    self.play_pause_toggle = False
                    self.mute_gesture_start_time = None
                    self.play_pause_start_time = None

                # Next/Previous Track gesture
                if self.next_prev_mode == 'index_middle' and fingers == [0, 1, 1, 0, 0]:
                    self.two_fingers_up_toggle = True
                    current_time = time.time()
                    ix, iy = lmList[8][0], lmList[8][1]
                    mx, my = lmList[12][0], lmList[12][1]
                    self.index_finger_positions.append((ix, iy))
                    self.middle_finger_positions.append((mx, my))
                    cv2.circle(frame, (ix, iy), 8, (0, 255, 0), -1)
                    cv2.circle(frame, (mx, my), 8, (255, 0, 0), -1)

                    if len(self.index_finger_positions) == self.buffer_size and len(self.middle_finger_positions) == self.buffer_size:
                        idx_mov = self.index_finger_positions[-1][0] - self.index_finger_positions[0][0]
                        mid_mov = self.middle_finger_positions[-1][0] - self.middle_finger_positions[0][0]
                        if abs(idx_mov) > self.min_movement and abs(mid_mov) > self.min_movement and current_time - self.last_swipe_time > self.swipe_cooldown:
                            if idx_mov > 0 and mid_mov > 0:
                                pyautogui.press('nexttrack')
                                print("Next Track")
                                action = "Next Track"
                                self.last_action = "Next Track"
                            elif idx_mov < 0 and mid_mov < 0:
                                pyautogui.press('prevtrack')
                                print("Previous Track")
                                self.last_action = "Previous Track"
                                self.last_action_time = current_time
                            self.last_swipe_time = current_time
                            self.index_finger_positions.clear()
                            self.middle_finger_positions.clear()
                            self.two_fingers_up_toggle = False

                elif self.next_prev_mode == 'thumb_pinky':
                    current_time = time.time()
                    if fingers == [1, 0, 0, 0, 0]:
                        if self.next_prev_start_time is None:
                            self.next_prev_start_time = current_time
                        thumb_tip_x = lmList[4][0]
                        thumb_base_x = lmList[2][0]
                        if thumb_tip_x < thumb_base_x - 20:
                            if current_time - self.next_prev_start_time > 1:
                                pyautogui.press('prevtrack')
                                print("Previous Track (Thumb Left)")
                                self.last_action = "Previous Track"
                                self.next_prev_start_time = None

                    # Pinky pointing to the right
                    elif fingers == [0, 0, 0, 0, 1]:
                        if self.next_prev_start_time is None:
                            self.next_prev_start_time = current_time
                        pinky_tip_x = lmList[20][0]
                        pinky_base_x = lmList[18][0]
                        if pinky_tip_x > pinky_base_x + 20:
                            if current_time - self.next_prev_start_time > 1:
                                pyautogui.press('nexttrack')
                                print("Next Track (Pinky Right)")
                                self.last_action = "Next Track"
                                self.next_prev_start_time = None

                else:
                    self.next_prev_start_time = None
                              
            action = self.last_action
            original_type = hand["type"]
            hand_name = "Right" if original_type == "Left" else "Left"

        else:
            self.hand_hold_start = None
            self.mute_unmute_start = None
            self.fingers_up_toggle = False
            # self.play_pause_toggle = False
            self.two_fingers_up_toggle = False
            self.last_thumb_action_time = None
            self.play_pause_start_time

            self.mute_gesture_start_time = None
            self.next_prev_start_time = None
            
            self.index_finger_positions.clear()
            self.middle_finger_positions.clear()
            action = "None"
            hand_name = "None"



        return frame, action, hand_name