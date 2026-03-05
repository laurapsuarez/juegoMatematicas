# ============================================================
#  game/rapid_sum_logic.py
#  Responsabilidad: lógica del modo "Sumas Rápidas"
#  - Límite de 60 segundos
#  - Contador de sumas correctas
#  - Si se equivoca una vez, fin del juego
#  - La dificultad aumenta según el progreso
# ============================================================

import random
import time


class RapidSumLogic:
    def __init__(self, time_limit: float = 60.0):
        # tiempo total permitido para el juego (segundos)
        self.time_limit = time_limit
        self.reset()

    # ----------------------------------------------------------
    def reset(self, time_limit: float = None):
        """Inicia un nuevo juego de sumas rápidas.
        Si se pasa time_limit actualiza el tiempo disponible."""
        if time_limit is not None:
            self.time_limit = time_limit
        self.start_time = time.time()
        self.correct_count = 0
        self.current_sum = ""
        self.correct_answer = 0
        self.op_start_time = 0.0
        self.feedback_message = ""
        self.feedback_time = 0.0
        self.game_over_message = ""
        self.difficulty = 1  # Aumenta con cada suma correcta
        self.new_operation()

    # ----------------------------------------------------------
    def difficulty_level(self) -> int:
        """Retorna el nivel de dificultad basado en respuestas correctas."""
        return 1 + (self.correct_count // 3)  # Sube cada 3 respuestas correctas

    def new_operation(self):
        """Genera una nueva suma según el nivel de dificultad."""
        self.difficulty = self.difficulty_level()
        self.current_sum, self.correct_answer = self._generate_sum()
        self.op_start_time = time.time()
        print(f"\n{'='*50}")
        print(f"SUMA: {self.current_sum} = ?  "
              f"| Correctas: {self.correct_count} | ⏱ {self.time_left():.1f}s")
        print(f"{'='*50}")

    def time_left(self) -> float:
        """Retorna el tiempo restante en segundos."""
        return max(0.0, self.time_limit - (time.time() - self.start_time))

    def is_time_up(self) -> bool:
        """Verifica si se acabó el tiempo."""
        return self.time_left() <= 0.0

    # ----------------------------------------------------------
    def check_answer(self, raw: str) -> dict:
        """
        Evalúa la respuesta del usuario.
        En sumas rápidas, una respuesta incorrecta = fin del juego.
        Retorna un dict con:
            'result': 'correct' | 'game_over' | 'time_up'
            'user_answer': respuesta que ingresó
            'correct_answer': respuesta correcta
            'correct_count': cantidad de sumas resueltas correctamente
            'message': mensaje de feedback
        """
        # Verificar si se acabó el tiempo
        if self.is_time_up():
            self.game_over_message = f"¡TIEMPO AGOTADO! Completaste {self.correct_count} sumas correctas."
            self.feedback_time = time.time()
            print(f"⏱ Tiempo agotado. Total de sumas correctas: {self.correct_count}")
            return {
                'result': 'time_up',
                'user_answer': raw,
                'correct_answer': str(self.correct_answer),
                'correct_count': self.correct_count,
                'message': self.game_over_message
            }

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
        self.correct_count += 1
        self.feedback_time = time.time()
        self.feedback_message = "¡CORRECTO!"
        
        print(f"✓ CORRECTO! Total: {self.correct_count}")
        return {
            'result': 'correct',
            'user_answer': raw,
            'correct_answer': str(self.correct_answer),
            'correct_count': self.correct_count,
            'message': self.feedback_message
        }

    def _on_wrong(self, raw: str) -> dict:
        """En sumas rápidas, un error = fin del juego."""
        self.feedback_time = time.time()
        self.game_over_message = f"¡ERROR! Completaste {self.correct_count} sumas correctas. La respuesta era: {self.correct_answer}"
        
        print(f"✗ INCORRECTO. Fin del juego. Total: {self.correct_count}")
        return {
            'result': 'game_over',
            'user_answer': raw,
            'correct_answer': str(self.correct_answer),
            'correct_count': self.correct_count,
            'message': self.game_over_message
        }

    # ----------------------------------------------------------
    def _generate_sum(self) -> tuple[str, int]:
        """Genera una suma según el nivel de dificultad."""
        diff = self.difficulty

        if diff == 1:
            # Nivel fácil: 0-15 + 0-15 (resultado <100 de todas formas)
            a = random.randint(0, 15)
            b = random.randint(0, 15)
            # máximo 30, suficiente para dos dígitos
            while a + b > 99:  # extra seguro aunque no debería ocurrir
                b = random.randint(0, 15)
            return f"{a} + {b}", a + b

        elif diff == 2:
            # Nivel medio: 5-30 + 5-30 (resultado <100 garantizado)
            a = random.randint(5, 30)
            b = random.randint(5, 30)
            while a + b > 99:
                b = random.randint(5, 30)
            return f"{a} + {b}", a + b

        elif diff == 3:
            # Nivel difícil: 10-50 + 10-40 (resultados limitados a dos dígitos)
            a = random.randint(10, 50)
            b = random.randint(10, 40)
            while a + b > 99:
                b = random.randint(10, 40)
            return f"{a} + {b}", a + b

        else:
            # Nivel muy difícil: 20-99 + 10-60, pero siempre <100
            a = random.randint(20, 99)
            b = random.randint(10, 60)
            while a + b > 99:
                b = random.randint(10, 60)
            return f"{a} + {b}", a + b
