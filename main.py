"""
========================================================
 Gesture-Controlled Puzzle Game
 Author  : Sagnik Sannigrahi
 GitHub  : https://github.com/sagniksannigrahi
 Website : https://thesagnik.in/
 License : Attribution Required
========================================================
"""



import cv2
import mediapipe as mp
import random
import math
from gesture import GestureDetector
from puzzle import create_puzzle, draw_puzzle, snap_to_grid


def draw_text(frame, text):
    cv2.rectangle(frame, (10, 10), (620, 60), (0, 0, 0), -1)
    cv2.putText(
        frame, text, (20, 45),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8,
        (0, 255, 0), 2
    )
def draw_watermark(frame):
    h, w, _ = frame.shape
    cv2.putText(
        frame,
        "© Sagnik Sannigrahi | thesagnik.in",
        (10, h - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        1,
        cv2.LINE_AA
    )
    
    


class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.life = 15

def draw_particles(frame, particles):
    for p in particles[:]:
        p.x += p.vx
        p.y += p.vy
        p.life -= 1
        cv2.circle(frame, (int(p.x), int(p.y)), 3, (0, 255, 0), -1)
        if p.life <= 0:
            particles.remove(p)


cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2)
mp_draw = mp.solutions.drawing_utils

gesture = GestureDetector()

photo_taken = False
puzzle_started = False
captured_image = None
pieces = []
ph = pw = 0
selected_piece = None
particles = []


zoom_factor = 1.0
prev_hand_distance = None


WINDOW_NAME = "Gesture Camera"
cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
cv2.setWindowProperty(
    WINDOW_NAME,
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

screen_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
screen_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    finger_x = finger_y = None
    pinch = False

    # -----------------------------
    # Hand detection
    # -----------------------------
    if result.multi_hand_landmarks:
        # Draw all hands
        for hand_lm in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)

        # Use first hand for interaction
        hand = result.multi_hand_landmarks[0]

        # 🖕 MIDDLE FINGER → HARD EXIT (LIKE CTRL + C)
        if gesture.is_middle_finger(hand):
            print("🖕 Middle Finger Detected — Exiting Program")
            cap.release()
            cv2.destroyAllWindows()
            raise KeyboardInterrupt

        index_tip = hand.landmark[8]
        finger_x = int(index_tip.x * w)
        finger_y = int(index_tip.y * h)
        pinch = gesture.is_pinch(hand)


        if len(result.multi_hand_landmarks) == 2:
            h1 = result.multi_hand_landmarks[0].landmark[0]
            h2 = result.multi_hand_landmarks[1].landmark[0]

            x1, y1 = int(h1.x * w), int(h1.y * h)
            x2, y2 = int(h2.x * w), int(h2.y * h)

            dist = math.hypot(x1 - x2, y1 - y2)

            if prev_hand_distance is not None:
                diff = dist - prev_hand_distance
                if abs(diff) > 5:
                    zoom_factor += diff * 0.001
                    zoom_factor = max(0.6, min(2.0, zoom_factor))

            prev_hand_distance = dist
        else:
            prev_hand_distance = None


    if not photo_taken and pinch:
        captured_image = frame.copy()
        photo_taken = True
        print("📸 Photo Captured")

    # -----------------------------
    # Create puzzle
    # -----------------------------
    elif photo_taken and not puzzle_started and pinch:
        pieces, ph, pw = create_puzzle(captured_image)
        puzzle_started = True
        print("🧩 Puzzle Started")


    if puzzle_started and finger_x is not None:
        if pinch and selected_piece is None:
            for piece in reversed(pieces):
                if piece.x < finger_x < piece.x + pw and piece.y < finger_y < piece.y + ph:
                    selected_piece = piece
                    piece.selected = True
                    break

        if selected_piece and pinch:
            selected_piece.x = finger_x - pw // 2
            selected_piece.y = finger_y - ph // 2

        if selected_piece and not pinch:
            snap_to_grid(selected_piece)
            cx = selected_piece.x + pw // 2
            cy = selected_piece.y + ph // 2
            for _ in range(12):
                particles.append(Particle(cx, cy))
            selected_piece.selected = False
            selected_piece = None


    display = frame.copy()

    if puzzle_started:
        draw_puzzle(display, pieces, ph, pw)
        draw_particles(display, particles)
        draw_text(display, "2 Hands: Zoom | Pinch: Pick & Drop | 🖕 Exit")
    elif photo_taken:
        draw_text(display, "Pinch Again to Start Puzzle")
    else:
        draw_text(display, "Pinch to Capture Photo")


    zh, zw = int(h * zoom_factor), int(w * zoom_factor)
    zoomed = cv2.resize(display, (zw, zh))

    cx = zw // 2
    cy = zh // 2
    x1 = max(0, cx - screen_w // 2)
    y1 = max(0, cy - screen_h // 2)

    display = zoomed[y1:y1 + screen_h, x1:x1 + screen_w]

    cv2.imshow(WINDOW_NAME, display)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
