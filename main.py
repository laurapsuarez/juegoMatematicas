# ============================================================
#  main.py  —  Punto de entrada
# ============================================================

import os
import cv2
import time
import numpy as np
import ctypes
import pygame

import config
from config import FEEDBACK_DURATION, MODEL_PATH
WINDOW_W = config.WINDOW_W
WINDOW_H = config.WINDOW_H

from core.hand_tracker     import HandTracker
from core.digit_recognizer import DigitRecognizer
from core.canvas           import Canvas
from game.game_logic       import GameLogic
from game.rapid_sum_logic  import RapidSumLogic
from game.states           import State
from ui.hud                import HUD
from online_trainer        import add_sample


class App:
    def __init__(self):
        user32 = ctypes.windll.user32
        self.screen_width  = user32.GetSystemMetrics(0)
        self.screen_height = user32.GetSystemMetrics(1)

        taskbar_h = 48

        pygame.init()
        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height - taskbar_h),
            pygame.RESIZABLE
        )
        pygame.display.set_caption("Juego Matematico Rapido")

        base_dir   = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(base_dir, MODEL_PATH)

        self.tracker    = HandTracker()
        self.recognizer = DigitRecognizer(model_path)
        self.canvas     = Canvas(WINDOW_W, WINDOW_H)
        self.game       = GameLogic()
        self.rapid_sum  = RapidSumLogic()
        self.hud        = HUD()
        self.state      = State.MENU

        self.rapid_time_limit      = 60
        self.practice_prediction   = ""
        self.practice_confidence   = 0.0
        self.sumas_prediction      = ""
        self.sumas_confidence      = 0.0
        self.last_fist_submit_time = 0.0
        self.fist_submit_cooldown  = 0.9
        self.menu_buttons          = {}
        self.game_menu_buttons     = {}
        self.game_over_buttons     = {}
        self.instructions_buttons  = {} 
        self.next_state_after_instructions = None
        self.camera_w              = 640
        self.camera_h              = 480

        self.cap = cv2.VideoCapture(0)

        tutorial_path = os.path.join(base_dir, "assets", "tutorial")
        HUD.load_tutorial(tutorial_path)

    # ----------------------------------------------------------
    def run(self):
        
        global WINDOW_W, WINDOW_H

        ret, test_frame = self.cap.read()
        if not ret or test_frame is None or test_frame.shape[0] < 10 \
                or test_frame.shape[1] < 10 or test_frame.shape[2] != 3:
            print("Error: No se puede acceder a la cámara o frame inválido")
            self._cleanup()
            return

        actual_h, actual_w = test_frame.shape[:2]
        print(f"Resolucion real de la camara: {actual_w}x{actual_h}")

        self.camera_w = actual_w
        self.camera_h = actual_h

        WINDOW_W = self.screen.get_width()
        WINDOW_H = self.screen.get_height()
        print(f"Resolucion de ventana: {WINDOW_W}x{WINDOW_H}")

        self.canvas = Canvas(WINDOW_W, WINDOW_H)

        self._print_controls()
        clock   = pygame.time.Clock()
        running = True

        while running and self.cap.isOpened():

            # ── Eventos Pygame ─────────────────────────────────
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

               
                elif event.type == pygame.VIDEORESIZE:
                    WINDOW_W = event.w
                    WINDOW_H = event.h
                    self.canvas = Canvas(WINDOW_W, WINDOW_H)

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    x, y = event.pos
                    if self.state == State.MENU:
                        action = HUD.check_button_click(self.menu_buttons, x, y)
                        if action == "start_game":       self.state = State.MENU_GAME
                        elif action == "start_practice": self._start_practice()
                        elif action == "quit":           running = False

                    elif self.state == State.MENU_GAME:
                        action = HUD.check_button_click(self.game_menu_buttons, x, y)
                        if action == "start_reto":           self._start_game()
                        elif action == "start_sumas":        self._start_sumas_rapidas()
                        elif action == "back_menu":          self.state = State.MENU
                        elif action.startswith("set_time_"):
                            self.rapid_time_limit = int(action.split("_")[2])

                    elif self.state == State.GAME_OVER:
                        action = HUD.check_button_click(self.game_over_buttons, x, y)
                        if action == "retry":
                            if hasattr(self, '_last_game_mode') and self._last_game_mode == "sumas":
                                self._start_sumas_rapidas()
                            else:
                                self._start_game()
                        elif action == "back_menu":          
                            self.state = State.MENU

                    elif self.state == State.INSTRUCTIONS:  # ← nuevo bloque
                        action = HUD.check_button_click(self.instructions_buttons, x, y)
                        if action == "continue":
                            self.state = self.next_state_after_instructions

                elif event.type == pygame.KEYDOWN:
                    self._handle_key(event.key)

            # ── Leer frame de cámara ───────────────────────────
            ret, frame = self.cap.read()
            if not ret or frame is None or frame.shape[0] < 10 \
                    or frame.shape[1] < 10 or frame.shape[2] != 3:
                continue

            frame = cv2.flip(frame, 1)

            # ── PASO 1: procesar mano ──────────────────────────
            hand = self.tracker.process(frame)

            # ── PASO 2: dibujar landmarks en frame OpenCV ──────
            if hand["found"]:
                self.tracker.draw_landmarks(frame, hand["landmarks"])

            # ── PASO 3: convertir frame a Pygame ───────────────
            try:
                frame_rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_swapped = np.ascontiguousarray(np.swapaxes(frame_rgb, 0, 1))
                frame_surface = pygame.surfarray.make_surface(frame_swapped)
                frame_surface = pygame.transform.scale(frame_surface, (WINDOW_W, WINDOW_H))
                self.screen.blit(frame_surface, (0, 0))
            except Exception as e:
                print(f"Error creating surface: {e}, frame shape: {frame.shape}")
                self.screen.fill((40, 40, 40))
                continue

            # ── PASO 4: dibujar UI según estado ───────────────
            if   self.state == State.MENU:
                self._handle_menu()
            elif self.state == State.MENU_GAME:
                self._handle_menu_game()
            elif self.state == State.INSTRUCTIONS:      # ← nuevo
                self._handle_instructions()
            elif self.state == State.PRACTICE:
                self._handle_practice(frame, hand)
            elif self.state == State.PLAYING:
                self._handle_playing(frame, hand)
            elif self.state == State.SUMAS_RAPIDAS:
                self._handle_sumas_rapidas(frame, hand)
            elif self.state == State.WAITING:
                self._handle_waiting(frame)
            elif self.state == State.GAME_OVER:
                self._handle_game_over(frame)

            pygame.display.flip()
            clock.tick(30)

        self._cleanup()

    # ── Helpers de coordenadas ─────────────────────────────────

    def _scale_coords(self, x, y):
        scaled_x = int(x * WINDOW_W / self.camera_w)
        scaled_y = int(y * WINDOW_H / self.camera_h)
        return scaled_x, scaled_y

    # ── Manejador de teclado ───────────────────────────────────

    def _handle_key(self, key):
        if self.state == State.MENU:
            if key == pygame.K_SPACE:        self.state = State.MENU_GAME
            elif key == pygame.K_p:          self._start_practice()
            elif key == pygame.K_q:          self._cleanup()

        elif self.state == State.MENU_GAME:
            if key == pygame.K_1:            self._start_game()
            elif key == pygame.K_2:          self._start_sumas_rapidas()
            elif key in (pygame.K_ESCAPE, pygame.K_m): self.state = State.MENU
            elif key == pygame.K_q:          self._cleanup()

        elif self.state == State.PLAYING:
            if key == pygame.K_q:            self._cleanup()
            elif key == pygame.K_c:          self.canvas.clear()
            elif key == pygame.K_r:
                pred, conf = self.recognizer.predict(self.canvas.surface)
                if pred:
                    print(f"[Reto] Detectado: {pred} (confianza: {conf:.1f}%)")
                    print(f"[Reto] Respuesta correcta: {self.game.correct_answer}")
                    result_dict = self.game.check_answer(pred)
                    self.canvas.clear()
                    self.state = State.GAME_OVER if result_dict["result"] == "game_over" \
                                 else State.WAITING

        elif self.state == State.PRACTICE:
            if key == pygame.K_q:            self._cleanup()
            elif key == pygame.K_c:
                self.canvas.clear()
                self.practice_prediction = ""
                self.practice_confidence = 0.0
            elif key == pygame.K_r:
                pred, conf = self.recognizer.predict(self.canvas.surface)
                self.practice_prediction = pred if pred else "??"
                self.practice_confidence = conf
                print(f"[Práctica] '{self.practice_prediction}' confianza: {conf:.1f}%")
            elif key in (pygame.K_ESCAPE, pygame.K_m):
                self.state = State.MENU
                self.canvas.clear()
            elif pygame.K_0 <= key <= pygame.K_9:
                digit_label = key - pygame.K_0
                if not self.canvas.is_empty():
                    add_sample(self.canvas.surface, digit_label)
                    self.canvas.clear()
                    self.practice_prediction = ""
                    self.practice_confidence = 0.0
                else:
                    print("[Entrenamiento] ⚠ Canvas vacío.")

        elif self.state == State.SUMAS_RAPIDAS:
            if key == pygame.K_q:            self._cleanup()
            elif key == pygame.K_c:
                self.canvas.clear()
                self.sumas_prediction = ""
                self.sumas_confidence = 0.0
            elif key == pygame.K_r:
                pred, conf = self.recognizer.predict(self.canvas.surface)
                self.sumas_prediction = pred if pred else "??"
                self.sumas_confidence = conf
                if pred:
                    result_dict = self.rapid_sum.check_answer(pred)
                    self.canvas.clear()
                    self.sumas_prediction = ""
                    self.sumas_confidence = 0.0
                    if result_dict["result"] in ("game_over", "time_up"):
                        self.state = State.GAME_OVER
                    else:
                        self.rapid_sum.new_operation()
            elif pygame.K_0 <= key <= pygame.K_9:
                digit = key - pygame.K_0
                result_dict = self.rapid_sum.check_answer(str(digit))
                self.canvas.clear()
                self.sumas_prediction = ""
                self.sumas_confidence = 0.0
                if result_dict["result"] in ("game_over", "time_up"):
                    self.state = State.GAME_OVER
                else:
                    self.rapid_sum.new_operation()
            elif key in (pygame.K_ESCAPE, pygame.K_m):
                self.state = State.MENU
                self.canvas.clear()
                self.sumas_prediction = ""
                self.sumas_confidence = 0.0

        elif self.state == State.GAME_OVER:
            if key == pygame.K_SPACE:
                if hasattr(self, '_last_game_mode') and self._last_game_mode == "sumas":
                    self._start_sumas_rapidas()
                else:
                    self._start_game()
            elif key in (pygame.K_ESCAPE, pygame.K_m):
                self.state = State.MENU
                self.canvas.clear()
            elif key == pygame.K_q:
                self._cleanup()

        elif self.state == State.INSTRUCTIONS:
            if key == pygame.K_SPACE:
                self.state = self.next_state_after_instructions

    # ── Handlers de estado ─────────────────────────────────────

    def _handle_menu(self):
        self.menu_buttons = HUD.draw_menu(self.screen)

    def _handle_menu_game(self):
        self.game_menu_buttons = HUD.draw_menu_game(self.screen, self.rapid_time_limit)
        
    def _handle_instructions(self):
        self.instructions_buttons = HUD.draw_instructions(self.screen)

    def _handle_practice(self, frame, hand):
        h, w = frame.shape[:2]
        clear_zone_x1 = w - int(w * 0.15)
        clear_zone_y1 = h - int(h * 0.15)

        if hand["found"]:
            if hand["is_pinching"]:
                mid_x, mid_y = hand["mid_x"], hand["mid_y"]
                if clear_zone_x1 <= mid_x < w and clear_zone_y1 <= mid_y < h:
                    self.canvas.clear()
                    self.practice_prediction = ""
                    self.practice_confidence = 0.0
                else:
                    sx, sy = self._scale_coords(hand["avg_x"], hand["avg_y"])
                    self.canvas.draw(sx, sy)
            else:
                self.canvas.lift_pen()
        else:
            self.canvas.lift_pen()

        HUD.draw_practice(self.screen, self.canvas.surface,
                          self.practice_prediction, self.practice_confidence,
                          clear_zone=(clear_zone_x1, clear_zone_y1, w, h))

    def _handle_playing(self, frame, hand):
        h, w = frame.shape[:2]
        clear_zone_x1 = w - int(w * 0.15)
        clear_zone_y1 = h - int(h * 0.15)

        if self.game.time_left() <= 0:
            pred, _     = self.recognizer.predict(self.canvas.surface)
            result_dict = self.game.check_answer(pred)
            self.canvas.clear()
            self.state  = State.GAME_OVER if result_dict["result"] == "game_over" \
                          else State.WAITING
            return

        if hand["found"]:
            if hand["is_fist"]:
                self.canvas.lift_pen()

            if hand["is_fist"] and time.time() - self.last_fist_submit_time >= self.fist_submit_cooldown:
                pred, conf = self.recognizer.predict(self.canvas.surface)
                if pred:
                    print(f"[Reto] Detectado: {pred} (confianza: {conf:.1f}%)")
                    result_dict = self.game.check_answer(pred)
                    self.canvas.clear()
                    self.last_fist_submit_time = time.time()
                    self.state = State.GAME_OVER if result_dict["result"] == "game_over" \
                                 else State.WAITING
                    return

            if hand["is_pinching"]:
                mid_x, mid_y = hand["mid_x"], hand["mid_y"]
                if clear_zone_x1 <= mid_x < w and clear_zone_y1 <= mid_y < h:
                    self.canvas.clear()
                else:
                    sx, sy = self._scale_coords(hand["avg_x"], hand["avg_y"])
                    self.canvas.draw(sx, sy)
            else:
                self.canvas.lift_pen()
        else:
            self.canvas.lift_pen()

        HUD.draw_game(self.screen, self.canvas.surface, self.game,
                      clear_zone=(clear_zone_x1, clear_zone_y1, w, h))

    def _handle_sumas_rapidas(self, frame, hand):
        h, w = frame.shape[:2]

        if self.rapid_sum.is_time_up():
            self.rapid_sum.check_answer("")
            self.canvas.clear()
            self.state = State.GAME_OVER
            return

        if hand["found"]:
            if hand["is_fist"]:
                self.canvas.lift_pen()
            elif hand["is_pinching"]:
                sx, sy = self._scale_coords(hand["avg_x"], hand["avg_y"])
                self.canvas.draw(sx, sy)
            else:
                self.canvas.lift_pen()

            if hand["is_fist"] and time.time() - self.last_fist_submit_time >= self.fist_submit_cooldown:
                pred, conf = self.recognizer.predict(self.canvas.surface)
                if pred:
                    print(f"[Sumas] Detectado: {pred} (confianza: {conf:.1f}%)")
                    result_dict = self.rapid_sum.check_answer(pred)
                    self.canvas.clear()
                    self.last_fist_submit_time = time.time()
                    if result_dict["result"] in ("game_over", "time_up"):
                        self.state = State.GAME_OVER
                    else:
                        self.rapid_sum.new_operation()
                    return
        else:
            self.canvas.lift_pen()

        HUD.draw_rapid_sum(self.screen, self.rapid_sum.current_sum,
                           self.rapid_sum.correct_count,
                           self.rapid_sum.time_left(),
                           self.rapid_sum.difficulty_level(),
                           self.rapid_sum.time_limit,
                           self.canvas.surface,
                           self.sumas_prediction,
                           self.sumas_confidence)

    def _handle_waiting(self, frame):
        if time.time() - self.game.feedback_time >= FEEDBACK_DURATION:
            self.game.new_operation()
            self.canvas.clear()
            self.state = State.PLAYING
            return
        HUD.draw_feedback(self.screen, self.game.feedback_message)

    def _handle_game_over(self, frame):
        if hasattr(self, '_last_game_mode') and self._last_game_mode == "sumas":
            self.game_over_buttons = HUD.draw_rapid_sum_game_over(self.screen, self.rapid_sum.correct_count,
                                         self.rapid_sum.game_over_message)
        else:
            self.game_over_buttons = HUD.draw_game_over(self.screen, self.game.score, self.game.level)

    # ── Helpers ────────────────────────────────────────────────

    def _start_game(self):
        self.game.reset()
        self.canvas.clear()
        self.game.new_operation()
        self.next_state_after_instructions = State.PLAYING
        self.state = State.INSTRUCTIONS
        self._last_game_mode = "reto"

    def _start_sumas_rapidas(self):
        try:
            self.rapid_sum.reset(self.rapid_time_limit)
        except TypeError:
            self.rapid_sum = RapidSumLogic(self.rapid_time_limit)
        self.canvas.clear()
        self.sumas_prediction = ""
        self.sumas_confidence = 0.0
        self.next_state_after_instructions = State.SUMAS_RAPIDAS
        self.state = State.INSTRUCTIONS
        self._last_game_mode = "sumas"

    def _start_practice(self):
        self.canvas.clear()
        self.practice_prediction = ""
        self.practice_confidence = 0.0
        self.next_state_after_instructions = State.PRACTICE
        self.state = State.INSTRUCTIONS
        print("\n[Práctica] Dibuja un número y pulsa R. ESC/M = menú.\n")

    def _cleanup(self):
        self.cap.release()
        cv2.destroyAllWindows()
        pygame.quit()
        self.tracker.close()

    def _print_controls(self):
        print("\n" + "="*55)
        print("  JUEGO MATEMÁTICO RÁPIDO")
        print("="*55)
        print("  ESPACIO  —  Elegir modo de juego")
        print("  P        —  Modo práctica")
        print("  Q        —  Salir")
        print("="*55)
        print(f"  1. Reto Matemático  |  2. Sumas Rápidas ({self.rapid_time_limit}s)")
        print("="*55 + "\n")


# ============================================================
if __name__ == "__main__":
    App().run()