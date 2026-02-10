"""
========================================================
 Gesture-Controlled Puzzle Game
 Author  : Sagnik Sannigrahi
 GitHub  : https://github.com/sagniksannigrahi
 Website : https://thesagnik.in/
 License : Attribution Required
========================================================
"""


import sys
import time

AUTHOR = "Sagnik Sannigrahi"
WEBSITE = "https://thesagnik.in/"

def show_identity():
    print("=" * 50)
    print(f" Project Created By: {AUTHOR}")
    print(f" Official Website : {WEBSITE}")
    print(" Unauthorized copying is prohibited")
    print("=" * 50)
    time.sleep(1)

show_identity()



import math
import time

PINCH_THRESHOLD = 0.30   # tighter = more accurate
STABLE_FRAMES = 12      # more stability
COOLDOWN_TIME = 0.8     # no double triggers


class GestureDetector:
    def __init__(self):
        self.pinch_frames = 0
        self.last_action_time = 0

    def cooldown_active(self):
        return time.time() - self.last_action_time < COOLDOWN_TIME

    def update_action_time(self):
        self.last_action_time = time.time()

    def is_pinch(self, hand_landmarks):
        thumb = hand_landmarks.landmark[4]
        index = hand_landmarks.landmark[8]

        wrist = hand_landmarks.landmark[0]
        middle_base = hand_landmarks.landmark[9]

        hand_size = math.hypot(
            wrist.x - middle_base.x,
            wrist.y - middle_base.y
        )

        pinch_dist = math.hypot(
            thumb.x - index.x,
            thumb.y - index.y
        )

        normalized = pinch_dist / hand_size
        return normalized < PINCH_THRESHOLD

    def detect_pinch_action(self, hand_landmarks):
        if self.is_pinch(hand_landmarks):
            self.pinch_frames += 1
        else:
            self.pinch_frames = 0

        if self.pinch_frames >= STABLE_FRAMES and not self.cooldown_active():
            self.pinch_frames = 0
            self.update_action_time()
            return True

        return False

    # 🖕 MIDDLE FINGER DETECTION (NEW)
    def is_middle_finger(self, hand_landmarks):
        lm = hand_landmarks.landmark

        index_up  = lm[8].y < lm[6].y
        middle_up = lm[12].y < lm[10].y
        ring_up   = lm[16].y < lm[14].y
        pinky_up  = lm[20].y < lm[18].y

        return middle_up and not index_up and not ring_up and not pinky_up
