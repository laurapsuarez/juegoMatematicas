# ============================================================
#  core/hand_tracker.py
#  Responsabilidad: detectar la mano con MediaPipe y exponer
#  el punto de dibujo y el estado de pinch.
#  No sabe nada del juego ni de la UI.
# ============================================================

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from config import (
    MAX_HANDS, DETECTION_CONFIDENCE,
    TRACKING_CONFIDENCE, POINT_BUFFER_SIZE, PINCH_THRESHOLD,
)


class HandTracker:
    def __init__(self):
        self._mp_hands   = mp.solutions.hands
        self._mp_drawing = mp.solutions.drawing_utils
        self._hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=MAX_HANDS,
            min_detection_confidence=DETECTION_CONFIDENCE,
            min_tracking_confidence=TRACKING_CONFIDENCE,
        )
        self._buffer = deque(maxlen=POINT_BUFFER_SIZE)

    # ----------------------------------------------------------
    def process(self, frame):
        """
        Procesa un frame BGR y retorna un dict con:
            found       bool   — se detectó mano
            is_pinching bool   — pulgar e índice juntos
            avg_x/y     int    — punto de dibujo suavizado
            mid_x/y     int    — punto crudo entre dedos
            thumb_x/y   int    — posición del pulgar
            index_x/y   int    — posición del índice
            landmarks          — objeto landmarks de MediaPipe (para dibujar)
        """
        rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._hands.process(rgb)

        if not results.multi_hand_landmarks:
            self._buffer.clear()
            return {"found": False}

        hand  = results.multi_hand_landmarks[0]
        h, w  = frame.shape[:2]

        thumb = hand.landmark[4]
        index = hand.landmark[8]

        thumb_x, thumb_y = int(thumb.x * w), int(thumb.y * h)
        index_x, index_y = int(index.x * w), int(index.y * h)
        mid_x = (thumb_x + index_x) // 2
        mid_y = (thumb_y + index_y) // 2

        self._buffer.append((mid_x, mid_y))
        avg_x = int(np.mean([p[0] for p in self._buffer]))
        avg_y = int(np.mean([p[1] for p in self._buffer]))

        dist        = np.hypot(thumb.x - index.x, thumb.y - index.y)
        is_pinching = dist < PINCH_THRESHOLD

        return {
            "found":       True,
            "is_pinching": is_pinching,
            "avg_x":       avg_x,
            "avg_y":       avg_y,
            "mid_x":       mid_x,
            "mid_y":       mid_y,
            "thumb_x":     thumb_x,
            "thumb_y":     thumb_y,
            "index_x":     index_x,
            "index_y":     index_y,
            "landmarks":   hand,
            "is_fist":     self._is_fist_closed(hand),
        }

    # ----------------------------------------------------------
    def _is_fist_closed(self, hand):
        """Detecta si la mano está completamente cerrada (puño)."""
        # Puntas de los dedos (excepto pulgar)
        finger_tips = [8, 12, 16, 20]  # índice, medio, anular, meñique
        # Centro aproximado de la palma
        hand_center = hand.landmark[9]  # dedo medio base (palma)
        
        threshold = 0.1  # distancia normalizada para considerar "cerrado"
        
        for tip_idx in finger_tips:
            tip = hand.landmark[tip_idx]
            dist = np.hypot(tip.x - hand_center.x, tip.y - hand_center.y)
            if dist > threshold:
                return False
        
        return True

    def draw_landmarks(self, frame, landmarks):
        """Dibuja el esqueleto de la mano sobre el frame."""
        self._mp_drawing.draw_landmarks(
            frame, landmarks, self._mp_hands.HAND_CONNECTIONS
        )

    def close(self):
        self._hands.close()
