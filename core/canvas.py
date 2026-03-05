# ============================================================
#  core/canvas.py
#  Responsabilidad: gestionar el lienzo de dibujo en memoria.
#  No sabe nada del juego ni de MediaPipe.
# ============================================================

import cv2
import numpy as np
from config import WINDOW_W, WINDOW_H


class Canvas:
    def __init__(self, w: int = WINDOW_W, h: int = WINDOW_H):
        self.w = w
        self.h = h
        self._prev_x: int | None = None
        self._prev_y: int | None = None
        self.surface = self._blank()

    # ----------------------------------------------------------
    def draw(self, x: int, y: int, thickness: int = 20):
        """Dibuja un trazo continuo hasta (x, y)."""
        if self._prev_x is not None:
            dist = np.hypot(x - self._prev_x, y - self._prev_y)
            if dist < 100:                      # evita saltos bruscos
                cv2.line(self.surface,
                         (self._prev_x, self._prev_y), (x, y),
                         (255, 255, 255), thickness)
        self._prev_x, self._prev_y = x, y

    def lift_pen(self):
        """Levanta el 'lápiz' para el próximo trazo."""
        self._prev_x = self._prev_y = None

    def clear(self):
        """Borra todo el canvas."""
        self.surface = self._blank()
        self.lift_pen()

    def is_empty(self) -> bool:
        return not np.any(self.surface)

    # ----------------------------------------------------------
    def _blank(self) -> np.ndarray:
        return np.zeros((self.h, self.w, 3), dtype=np.uint8)
