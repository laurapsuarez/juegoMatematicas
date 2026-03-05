# ============================================================
#  core/digit_recognizer.py
#  Responsabilidad: cargar el modelo MNIST y predecir dígitos
#  a partir de un canvas numpy.
#  No sabe nada del juego ni de la UI.
# ============================================================

import os
import cv2
import keras
import numpy as np


class DigitRecognizer:
    def __init__(self, model_path: str):
        """
        model_path: ruta absoluta al archivo .h5
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Modelo no encontrado en: {model_path}\n"
                "Ejecuta mnist_model.py primero para entrenarlo."
            )
        print(f"Cargando modelo desde: {model_path}")
        self.model = keras.models.load_model(model_path)
        print("Modelo cargado exitosamente!")

    # ----------------------------------------------------------
    def predict(self, canvas_bgr: np.ndarray) -> tuple[str, float]:
        """
        Recibe el canvas BGR completo y retorna:
            (prediction_str, confidence_pct)
        prediction_str es "" si no se detectó nada.
        Soporta 1 o 2 dígitos.
        """
        gray = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2GRAY)
        boxes = self._find_digit_boxes(gray)

        if not boxes:
            return "", 0.0

        predictions, confidences = [], []
        for (x, y, w, h) in boxes:
            tensor = self._preprocess(gray[y:y+h, x:x+w])
            if tensor is not None:
                probs  = self.model.predict(tensor, verbose=0)[0]
                digit  = int(np.argmax(probs))
                conf   = float(probs[digit]) * 100
                predictions.append(str(digit))
                confidences.append(conf)

        if predictions:
            return "".join(predictions), float(np.mean(confidences))
        return "", 0.0

    # ----------------------------------------------------------
    def _find_digit_boxes(self, gray: np.ndarray) -> list[tuple]:
        """Detecta y retorna bounding boxes ordenados de izquierda a derecha."""
        _, binary   = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
        contours    = [c for c in contours if cv2.contourArea(c) > 100]

        if not contours:
            return []

        boxes = [(x, y, w, h)
                 for c in contours
                 for (x, y, w, h) in [cv2.boundingRect(c)]
                 if w >= 20 and h >= 20]

        if not boxes:
            return []

        boxes.sort(key=lambda b: b[0])

        # Agrupar fragmentos cercanos (trazos separados del mismo dígito)
        if len(boxes) > 2:
            boxes = self._merge_nearby_boxes(boxes)

        return boxes[:2]   # máximo 2 dígitos

    def _merge_nearby_boxes(self, boxes: list) -> list:
        avg_w  = float(np.mean([b[2] for b in boxes]))
        groups = [[boxes[0]]]

        for i in range(1, len(boxes)):
            gap = boxes[i][0] - (boxes[i-1][0] + boxes[i-1][2])
            if gap < avg_w * 0.3:
                groups[-1].append(boxes[i])
            else:
                groups.append([boxes[i]])

        merged = []
        for g in groups:
            xs = [b[0] for b in g]
            ys = [b[1] for b in g]
            x2 = [b[0]+b[2] for b in g]
            y2 = [b[1]+b[3] for b in g]
            merged.append((min(xs), min(ys),
                           max(x2)-min(xs), max(y2)-min(ys)))

        return sorted(merged, key=lambda b: b[0])

    def _preprocess(self, region: np.ndarray):
        """Convierte una región gris en tensor (1,28,28,1) para el modelo."""
        if region is None or region.size == 0:
            return None

        _, binary   = cv2.threshold(region, 50, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
        contours = [c for c in contours if cv2.contourArea(c) > 50]

        if not contours:
            return None

        x, y, w, h = cv2.boundingRect(np.vstack(contours))
        if w < 15 or h < 15:
            return None

        pad = int(max(w, h) * 0.2)
        x  = max(0, x - pad)
        y  = max(0, y - pad)
        w  = min(binary.shape[1] - x, w + 2 * pad)
        h  = min(binary.shape[0] - y, h + 2 * pad)

        digit  = binary[y:y+h, x:x+w]
        side   = int(max(w, h) * 1.2)
        square = np.zeros((side, side), dtype=np.uint8)
        square[(side-h)//2:(side-h)//2+h,
               (side-w)//2:(side-w)//2+w] = digit

        resized    = cv2.resize(square, (28, 28), interpolation=cv2.INTER_AREA)
        resized    = cv2.GaussianBlur(resized, (3, 3), 0)
        normalized = resized.astype("float32") / 255.0
        return normalized.reshape(1, 28, 28, 1)
