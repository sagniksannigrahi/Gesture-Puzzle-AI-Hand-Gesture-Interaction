"""
========================================================
 Gesture-Controlled Puzzle Game
 Author  : Sagnik Sannigrahi
 GitHub  : https://github.com/sagniksannigrahi
 Website : https://thesagnik.in/
 License : Attribution Required
========================================================
"""


import numpy as np
import random

class PuzzlePiece:
    def __init__(self, img, x, y, correct_x, correct_y):
        self.img = img
        self.x = x
        self.y = y
        self.correct_x = correct_x
        self.correct_y = correct_y
        self.selected = False

def create_puzzle(image, rows=3, cols=3):
    h, w, _ = image.shape
    ph, pw = h // rows, w // cols

    pieces = []

    for i in range(rows):
        for j in range(cols):
            piece_img = image[i*ph:(i+1)*ph, j*pw:(j+1)*pw]
            piece = PuzzlePiece(
                piece_img,
                random.randint(0, w - pw),
                random.randint(0, h - ph),
                j * pw,
                i * ph
            )
            pieces.append(piece)

    return pieces, ph, pw

def draw_puzzle(canvas, pieces, ph, pw):
    h, w, _ = canvas.shape

    for piece in pieces:
        x = int(piece.x)
        y = int(piece.y)

        # 🔒 CLAMP positions to stay inside frame
        x = max(0, min(x, w - pw))
        y = max(0, min(y, h - ph))

        piece.x = x
        piece.y = y

        canvas[y:y+ph, x:x+pw] = piece.img


def snap_to_grid(piece, threshold=40):
    dx = abs(piece.x - piece.correct_x)
    dy = abs(piece.y - piece.correct_y)

    if dx < threshold and dy < threshold:
        piece.x = piece.correct_x
        piece.y = piece.correct_y
        return True

    return False
