# ============================================================
#  game/game_logic.py
#  Responsabilidad: reglas del juego, puntuación, vidas,
#  niveles y generación de operaciones matemáticas.
#  No importa cv2, mediapipe ni keras.
# ============================================================

import random
import time
from config import (
    TIME_LIMIT, INITIAL_LIVES,
    POINTS_PER_LEVEL, SCORE_PER_LEVEL,
)


class GameLogic:
    def __init__(self):
        self.reset()

    # ----------------------------------------------------------
    def reset(self):
        self.score            = 0
        self.lives            = INITIAL_LIVES
        self.level            = 1
        self.current_op       = ""
        self.correct_answer   = 0
        self.op_start_time    = 0.0
        self.feedback_message = ""
        self.feedback_time    = 0.0

    def new_operation(self):
        self.current_op, self.correct_answer = self._generate_operation()
        self.op_start_time = time.time()
        print(f"\n{'='*50}")
        print(f"OPERACIÓN: {self.current_op} = ?  "
              f"| Nivel {self.level} | Pts {self.score} | ♥ {self.lives}")
        print(f"{'='*50}")

    def time_left(self) -> float:
        return max(0.0, TIME_LIMIT - (time.time() - self.op_start_time))

    # ----------------------------------------------------------
    def check_answer(self, raw: str) -> dict:
        """
        Evalúa la respuesta del usuario.
        Retorna un dict con:
            'result': 'correct' | 'wrong' | 'game_over'
            'user_answer': respuesta que ingresó el usuario
            'correct_answer': respuesta correcta
            'points': puntos ganados (si es correcto)
            'level_up': True si subió de nivel
        """
        try:
            user_int = int(raw)
        except (ValueError, TypeError):
            user_int = -9999

        if user_int == self.correct_answer:
            return self._on_correct(raw)
        else:
            return self._on_wrong(raw)

    # ----------------------------------------------------------
    def _on_correct(self, raw: str) -> dict:
        pts         = POINTS_PER_LEVEL * self.level
        self.score += pts
        self.feedback_time = time.time()
        level_up = False

        if self.score > 0 and self.score % SCORE_PER_LEVEL == 0:
            self.level += 1
            self.feedback_message = f"¡CORRECTO!"
            level_up = True
            print(f"🎉 NIVEL {self.level}!")
        else:
            self.feedback_message = f"¡CORRECTO!"

        print(f"✓ CORRECTO!")
        return {
            'result': 'correct',
            'user_answer': raw,
            'correct_answer': str(self.correct_answer),
            'points': pts,
            'level_up': level_up,
            'message': self.feedback_message
        }

    def _on_wrong(self, raw: str) -> dict:
        self.lives -= 1
        self.feedback_time = time.time()

        if not raw or raw == "??":
            self.feedback_message = f"Era {self.correct_answer}, tú escribiste: {raw}"
            print(f"⏱  Tiempo agotado. Respuesta: {self.correct_answer}")
        else:
            self.feedback_message = f"Era {self.correct_answer}, tú escribiste: {raw}"
            print(f"✗ Incorrecto. Respuesta: {self.correct_answer}")

        print(f"♥ Vidas: {self.lives}")
        
        result_type = "game_over" if self.lives <= 0 else "wrong"
        return {
            'result': result_type,
            'user_answer': raw,
            'correct_answer': str(self.correct_answer),
            'points': 0,
            'level_up': False,
            'message': self.feedback_message
        }

    # ----------------------------------------------------------
    def _generate_operation(self) -> tuple[str, int]:
        """Genera una operación adecuada al nivel actual."""
        lvl = self.level

        if lvl <= 3:
            a, b = random.randint(0, 15), random.randint(0, 15)
            while a + b > 20:
                b = random.randint(0, 15)
            return f"{a} + {b}", a + b

        elif lvl <= 6:
            a, b = random.randint(5, 30), random.randint(5, 30)
            while a + b > 50:
                b = random.randint(5, 30)
            return f"{a} + {b}", a + b

        elif lvl <= 9:
            if random.random() > 0.5:
                a, b = random.randint(10, 40), random.randint(5, 30)
                while a + b > 50:
                    b = random.randint(5, 30)
                return f"{a} + {b}", a + b
            else:
                a = random.randint(20, 50)
                b = random.randint(5, a)
                return f"{a} - {b}", a - b

        elif lvl <= 15:
            if random.random() > 0.4:
                a, b = random.randint(15, 50), random.randint(10, 40)
                while a + b > 75:
                    b = random.randint(10, 40)
                return f"{a} + {b}", a + b
            else:
                a = random.randint(30, 75)
                b = random.randint(10, a)
                return f"{a} - {b}", a - b

        else:
            if random.random() > 0.3:
                a, b = random.randint(20, 70), random.randint(15, 60)
                while a + b > 99:
                    b = random.randint(15, 60)
                return f"{a} + {b}", a + b
            else:
                a = random.randint(40, 99)
                b = random.randint(15, a)
                return f"{a} - {b}", a - b
