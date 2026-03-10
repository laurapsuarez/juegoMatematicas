# ============================================================
#  ui/hud.py
#  Responsabilidad: dibujar todos los overlays y textos
#  sobre la pantalla de Pygame.
#  Posiciones RELATIVAS — funciona en cualquier resolución.
# ============================================================

import pygame
import cv2
import numpy as np
from config import TIME_LIMIT


class HUD:
    # Fuentes (se inicializan la primera vez que se usan)
    FONT        = None
    FONT_LARGE  = None
    FONT_SMALL  = None
    FONT_TITLE  = None

    # Paleta de colores
    WHITE   = (255, 255, 255)
    BLACK   = (0,   0,   0)
    GREEN   = (0,   220, 100)
    RED     = (220, 50,  50)
    CYAN    = (0,   200, 255)
    YELLOW  = (255, 220, 0)
    GRAY    = (160, 160, 160)
    DARK    = (20,  20,  30)
    ORANGE  = (255, 140, 0)
    BLUE    = (50,  100, 255)
    PURPLE  = (150, 80,  255)

    # ----------------------------------------------------------
    @classmethod
    def init_font(cls):
        """Inicializa fuentes escaladas al tamaño de la ventana actual."""
        screen = pygame.display.get_surface()
        w = screen.get_width() if screen else 640

        # Escala base: ~24px en 640px → proporcional en pantalla completa
        base = max(16, int(w * 0.022))

        cls.FONT_SMALL  = pygame.font.SysFont("Consolas", int(base * 0.75))
        cls.FONT        = pygame.font.SysFont("Consolas", base)
        cls.FONT_LARGE  = pygame.font.SysFont("Consolas", int(base * 1.8))
        cls.FONT_TITLE  = pygame.font.SysFont("Consolas", int(base * 2.5))

    # ----------------------------------------------------------
    @classmethod
    def _blit_centered(cls, screen, text_surface, cx, cy):
        """Dibuja un texto centrado en (cx, cy)."""
        rect = text_surface.get_rect(center=(cx, cy))
        screen.blit(text_surface, rect)

    # ----------------------------------------------------------
    @classmethod
    def overlay_rect(cls, screen, x1, y1, x2, y2,
                     color=(0, 0, 0), alpha=0.75):
        """Rectángulo semitransparente."""
        w = max(1, x2 - x1)
        h = max(1, y2 - y1)
        surf = pygame.Surface((w, h))
        surf.set_alpha(int(alpha * 255))
        surf.fill(color)
        screen.blit(surf, (x1, y1))

    # ----------------------------------------------------------
    @classmethod
    def _blit_canvas(cls, screen, canvas_surface):
        """Convierte el canvas OpenCV y lo superpone con BLEND_ADD."""
        if canvas_surface is None:
            return
        try:
            w, h = screen.get_size()
            canvas_rgb     = cv2.cvtColor(canvas_surface.copy(), cv2.COLOR_BGR2RGB)
            canvas_swapped = np.ascontiguousarray(np.swapaxes(canvas_rgb, 0, 1))
            canvas_pygame  = pygame.surfarray.make_surface(canvas_swapped)
            canvas_resized = pygame.transform.scale(canvas_pygame, (w, h))
            screen.blit(canvas_resized, (0, 0), special_flags=pygame.BLEND_ADD)
        except Exception as e:
            print(f"[HUD] Error canvas: {e}")

    # ----------------------------------------------------------
    @classmethod
    def _draw_button(cls, screen, btn, hover=False):
        """Dibuja un botón con fondo, borde y texto centrado."""
        x1, y1 = btn["x1"], btn["y1"]
        x2, y2 = btn["x2"], btn["y2"]
        bw = x2 - x1
        bh = y2 - y1

        bg_color    = (0, 60, 90)   if not hover else (0, 90, 130)
        border_color= cls.CYAN      if not hover else cls.WHITE
        text_color  = cls.CYAN      if not hover else cls.WHITE
        thickness   = btn.get("thickness", 2)

        cls.overlay_rect(screen, x1, y1, x2, y2, color=bg_color, alpha=0.85)
        pygame.draw.rect(screen, border_color, (x1, y1, bw, bh), thickness)

        label = btn.get("label", "")
        text  = cls.FONT.render(label, True, text_color)
        cls._blit_centered(screen, text, x1 + bw // 2, y1 + bh // 2)

    # ----------------------------------------------------------
    @classmethod
    def draw_menu(cls, screen):
        """Menú principal. Retorna dict de botones."""
        cls.init_font()
        w, h = screen.get_size()

        # Panel central
        px1, py1 = int(w * 0.10), int(h * 0.10)
        px2, py2 = int(w * 0.90), int(h * 0.92)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK, alpha=0.82)
        pygame.draw.rect(screen, cls.CYAN, (px1, py1, px2-px1, py2-py1), 2)

        # Título
        title = cls.FONT_TITLE.render("JUEGO MATEMATICO", True, cls.CYAN)
        cls._blit_centered(screen, title, w // 2, int(h * 0.20))
        sub = cls.FONT_LARGE.render("RAPIDO", True, cls.YELLOW)
        cls._blit_centered(screen, sub, w // 2, int(h * 0.30))

        # Línea decorativa
        pygame.draw.line(screen, cls.CYAN,
                         (int(w*0.20), int(h*0.36)),
                         (int(w*0.80), int(h*0.36)), 1)

        # Botones
        bx1, bx2 = int(w * 0.25), int(w * 0.75)
        buttons = {
            "play": {
                "label": "JUGAR",
                "x1": bx1, "y1": int(h*0.40),
                "x2": bx2, "y2": int(h*0.51),
                "action": "start_game"
            },
            "practice": {
                "label": "MODO PRACTICA",
                "x1": bx1, "y1": int(h*0.54),
                "x2": bx2, "y2": int(h*0.65),
                "action": "start_practice"
            },
            "quit": {
                "label": "SALIR",
                "x1": bx1, "y1": int(h*0.68),
                "x2": bx2, "y2": int(h*0.79),
                "action": "quit"
            }
        }

        for key, btn in buttons.items():
            cls._draw_button(screen, btn)

        # Instrucciones
        instrucciones = [
            "Pellizca pulgar + indice para dibujar en el aire",
            "Cierra el puno para enviar tu respuesta",
            "Esquina inferior derecha = borrar canvas",
        ]
        for i, txt in enumerate(instrucciones):
            t = cls.FONT_SMALL.render(txt, True, cls.GRAY)
            cls._blit_centered(screen, t, w // 2, int(h * 0.84) + i * int(h * 0.04))

        return buttons

    # ----------------------------------------------------------
    @classmethod
    def draw_menu_game(cls, screen, rapid_time: int = 60):
        """Menú de selección de modo. Retorna dict de botones."""
        cls.init_font()
        w, h = screen.get_size()

        px1, py1 = int(w * 0.10), int(h * 0.10)
        px2, py2 = int(w * 0.90), int(h * 0.92)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK, alpha=0.82)
        pygame.draw.rect(screen, cls.CYAN, (px1, py1, px2-px1, py2-py1), 2)

        title = cls.FONT_LARGE.render("ELIGE MODO DE JUEGO", True, cls.CYAN)
        cls._blit_centered(screen, title, w // 2, int(h * 0.20))

        pygame.draw.line(screen, cls.CYAN,
                         (int(w*0.20), int(h*0.27)),
                         (int(w*0.80), int(h*0.27)), 1)

        bx1, bx2 = int(w * 0.20), int(w * 0.80)
        buttons = {
            "reto": {
                "label": "RETO MATEMATICO  —  5 vidas, suma y resta",
                "x1": bx1, "y1": int(h*0.31),
                "x2": bx2, "y2": int(h*0.42),
                "action": "start_reto"
            },
            "sumas": {
                "label": f"SUMAS RAPIDAS  —  {rapid_time}s, solo sumas",
                "x1": bx1, "y1": int(h*0.45),
                "x2": bx2, "y2": int(h*0.56),
                "action": "start_sumas"
            },
            "menu": {
                "label": "VOLVER AL MENU",
                "x1": bx1, "y1": int(h*0.75),
                "x2": bx2, "y2": int(h*0.86),
                "action": "back_menu"
            }
        }

        # Botones de duración
        times  = [(60, "1 min"), (180, "3 min"), (300, "5 min")]
        n      = len(times)
        btn_w  = int((bx2 - bx1 - int(w*0.04) * (n-1)) / n)
        tx     = bx1
        ty1    = int(h * 0.59)
        ty2    = int(h * 0.68)

        dur_label = cls.FONT_SMALL.render("Duracion de sumas rapidas:", True, cls.GRAY)
        cls._blit_centered(screen, dur_label, w // 2, int(h * 0.575))

        for sec, label in times:
            selected = (sec == rapid_time)
            buttons[f"time_{sec}"] = {
                "label": label,
                "x1": tx, "y1": ty1,
                "x2": tx + btn_w, "y2": ty2,
                "action": f"set_time_{sec}",
                "thickness": 3 if selected else 2
            }
            color  = cls.GREEN  if selected else cls.CYAN
            tcolor = cls.WHITE  if selected else cls.CYAN
            bg     = (0, 70, 30) if selected else (0, 40, 60)
            cls.overlay_rect(screen, tx, ty1, tx+btn_w, ty2, color=bg, alpha=0.85)
            pygame.draw.rect(screen, color, (tx, ty1, btn_w, ty2-ty1), 3 if selected else 2)
            t = cls.FONT_SMALL.render(label, True, tcolor)
            cls._blit_centered(screen, t, tx + btn_w // 2, (ty1+ty2) // 2)
            tx += btn_w + int(w * 0.04)

        for key, btn in buttons.items():
            if not key.startswith("time_"):
                cls._draw_button(screen, btn)

        return buttons

    # ----------------------------------------------------------
    @classmethod
    def draw_practice(cls, screen, canvas_surface,
                      prediction: str, confidence: float, clear_zone=None):
        """Modo práctica."""
        cls.init_font()
        w, h = screen.get_size()

        cls._blit_canvas(screen, canvas_surface)

        # Zona de borrado
        if clear_zone:
            x1, y1, x2, y2 = clear_zone
            cls.overlay_rect(screen, x1, y1, x2, y2, color=(80, 0, 0), alpha=0.45)
            pygame.draw.rect(screen, cls.RED, (x1, y1, x2-x1, y2-y1), 2)
            t = cls.FONT_SMALL.render("BORRAR", True, cls.RED)
            cls._blit_centered(screen, t, (x1+x2)//2, (y1+y2)//2)

        # Barra superior
        cls.overlay_rect(screen, 0, 0, w, int(h * 0.12), color=cls.DARK, alpha=0.88)
        pygame.draw.line(screen, cls.CYAN, (0, int(h*0.12)), (w, int(h*0.12)), 1)
        t = cls.FONT_LARGE.render("MODO PRACTICA", True, cls.CYAN)
        screen.blit(t, (int(w*0.03), int(h*0.04)))
        t = cls.FONT_SMALL.render("ESC = menu", True, cls.GRAY)
        screen.blit(t, (w - int(w*0.18), int(h*0.06)))

        # Barra inferior
        cls.overlay_rect(screen, 0, int(h*0.88), w, h, color=cls.DARK, alpha=0.88)
        pygame.draw.line(screen, cls.CYAN, (0, int(h*0.88)), (w, int(h*0.88)), 1)

        if prediction:
            conf_color = cls.GREEN if confidence > 70 else cls.ORANGE
            t = cls.FONT_LARGE.render(f"Leyo: {prediction}", True, conf_color)
            screen.blit(t, (int(w*0.03), int(h*0.90)))
            t = cls.FONT.render(f"Confianza: {confidence:.0f}%", True, conf_color)
            screen.blit(t, (int(w*0.03), int(h*0.95)))
        else:
            t = cls.FONT.render("Pellizca para dibujar  •  R = reconocer", True, cls.GRAY)
            screen.blit(t, (int(w*0.03), int(h*0.92)))

        t = cls.FONT_SMALL.render("R: reconocer  |  C: limpiar  |  0-9: guardar muestra  |  Q: salir", True, cls.GRAY)
        screen.blit(t, (w - int(w*0.55), int(h*0.96)))

    # ----------------------------------------------------------
    @classmethod
    def draw_game(cls, screen, canvas_surface, game, clear_zone=None):
        """HUD del reto matemático."""
        cls.init_font()
        w, h = screen.get_size()

        cls._blit_canvas(screen, canvas_surface)

        # Zona de borrado
        if clear_zone:
            x1, y1, x2, y2 = clear_zone
            cls.overlay_rect(screen, x1, y1, x2, y2, color=(80, 0, 0), alpha=0.45)
            pygame.draw.rect(screen, cls.RED, (x1, y1, x2-x1, y2-y1), 2)
            t = cls.FONT_SMALL.render("BORRAR", True, cls.RED)
            cls._blit_centered(screen, t, (x1+x2)//2, (y1+y2)//2)

        # ── Barra superior ──────────────────────────────────
        bar_h = int(h * 0.13)
        cls.overlay_rect(screen, 0, 0, w, bar_h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.CYAN, (0, bar_h), (w, bar_h), 1)

        # Operación
        t = cls.FONT_LARGE.render(game.current_op + " = ?", True, cls.WHITE)
        screen.blit(t, (int(w*0.03), int(h*0.04)))

        # Tiempo
        time_val = game.time_left()
        t_color  = cls.GREEN if time_val > 7 else cls.ORANGE if time_val > 3 else cls.RED
        t = cls.FONT_LARGE.render(f"{int(time_val)}s", True, t_color)
        screen.blit(t, (w - int(w*0.12), int(h*0.04)))

        # Barra de progreso del tiempo
        bar_x  = int(w * 0.55)
        bar_y  = int(h * 0.06)
        bar_tw = int(w * 0.30)
        bar_th = int(h * 0.025)
        fill_w = int((time_val / TIME_LIMIT) * bar_tw)
        pygame.draw.rect(screen, (50, 50, 60), (bar_x, bar_y, bar_tw, bar_th))
        pygame.draw.rect(screen, t_color,      (bar_x, bar_y, fill_w, bar_th))
        pygame.draw.rect(screen, cls.GRAY,     (bar_x, bar_y, bar_tw, bar_th), 1)

        # ── Barra inferior ──────────────────────────────────
        bot_y = int(h * 0.87)
        cls.overlay_rect(screen, 0, bot_y, w, h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.CYAN, (0, bot_y), (w, bot_y), 1)

        # Nivel y puntos
        t = cls.FONT.render(f"Nivel: {game.level}", True, cls.CYAN)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.02)))
        t = cls.FONT.render(f"Pts: {game.score}", True, cls.GREEN)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.07)))

        # Vidas (círculos)
        heart_cx = int(w * 0.25)
        heart_cy = bot_y + int(h * 0.065)
        heart_r  = int(h * 0.025)
        heart_gap= int(h * 0.06)
        for i in range(5):
            color = cls.RED if i < game.lives else (60, 60, 60)
            pygame.draw.circle(screen, color, (heart_cx + i * heart_gap, heart_cy), heart_r)
            pygame.draw.circle(screen, cls.GRAY, (heart_cx + i * heart_gap, heart_cy), heart_r, 1)

        # Controles
        t = cls.FONT_SMALL.render("R: responder  |  C: limpiar  |  Puno: enviar  |  Q: salir", True, cls.GRAY)
        screen.blit(t, (w - int(w*0.52), bot_y + int(h*0.07)))

    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum(cls, screen, current_sum: str, correct_count: int,
                       time_left: float, difficulty: int, time_limit: float = 60.0,
                       canvas_surface=None, prediction: str = "", confidence: float = 0.0):
        """HUD del modo sumas rápidas."""
        cls.init_font()
        w, h = screen.get_size()

        cls._blit_canvas(screen, canvas_surface)

        # ── Barra superior ──────────────────────────────────
        bar_h = int(h * 0.20)
        cls.overlay_rect(screen, 0, 0, w, bar_h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.CYAN, (0, bar_h), (w, bar_h), 1)

        # Operación en columnas
        if "+" in current_sum:
            parts = current_sum.split("+")
            op1, op2 = parts[0].strip(), parts[1].strip()
        else:
            op1, op2 = current_sum, ""

        col_x = int(w * 0.18)
        t = cls.FONT_LARGE.render(op1, True, cls.WHITE)
        screen.blit(t, (col_x, int(h*0.02)))
        if op2:
            t = cls.FONT_LARGE.render(f"+ {op2}", True, cls.WHITE)
            screen.blit(t, (col_x, int(h*0.08)))
            pygame.draw.line(screen, cls.WHITE,
                             (col_x - 5, int(h*0.145)),
                             (col_x + int(w*0.12), int(h*0.145)), 2)
        else:
            t = cls.FONT_LARGE.render(current_sum + " = ?", True, cls.WHITE)
            screen.blit(t, (int(w*0.03), int(h*0.06)))

        # Tiempo restante
        t_color = cls.GREEN if time_left > time_limit * 0.5 else cls.ORANGE if time_left > time_limit * 0.2 else cls.RED
        t = cls.FONT_LARGE.render(f"{int(time_left)}s", True, t_color)
        screen.blit(t, (w - int(w*0.12), int(h*0.04)))

        # Barra de progreso tiempo
        bar_x  = int(w * 0.50)
        bar_y  = int(h * 0.07)
        bar_tw = int(w * 0.35)
        bar_th = int(h * 0.025)
        fill_w = int((time_left / time_limit) * bar_tw) if time_limit > 0 else 0
        pygame.draw.rect(screen, (50, 50, 60), (bar_x, bar_y, bar_tw, bar_th))
        pygame.draw.rect(screen, t_color,      (bar_x, bar_y, fill_w, bar_th))
        pygame.draw.rect(screen, cls.GRAY,     (bar_x, bar_y, bar_tw, bar_th), 1)

        # ── Barra inferior ──────────────────────────────────
        bot_y = int(h * 0.87)
        cls.overlay_rect(screen, 0, bot_y, w, h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.CYAN, (0, bot_y), (w, bot_y), 1)

        t = cls.FONT.render(f"Correctas: {correct_count}", True, cls.GREEN)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.02)))
        t = cls.FONT.render(f"Nivel: {difficulty}", True, cls.CYAN)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.07)))

        if prediction:
            conf_color = cls.GREEN if confidence > 70 else cls.ORANGE
            t = cls.FONT.render(f"Leyo: {prediction}  ({confidence:.0f}%)", True, conf_color)
            screen.blit(t, (int(w*0.35), bot_y + int(h*0.04)))

        t = cls.FONT_SMALL.render("R: reconocer  |  C: limpiar  |  0-9: escribir  |  ESC: salir", True, cls.GRAY)
        screen.blit(t, (w - int(w*0.52), bot_y + int(h*0.07)))

    # ----------------------------------------------------------
    @classmethod
    def draw_feedback(cls, screen, message: str):
        """Pantalla de feedback tras responder."""
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen,
                         int(w*0.10), int(h*0.35),
                         int(w*0.90), int(h*0.65),
                         color=cls.DARK, alpha=0.92)
        pygame.draw.rect(screen, cls.CYAN,
                         (int(w*0.10), int(h*0.35),
                          int(w*0.80), int(h*0.30)), 2)

        color = cls.GREEN if "CORRECTO" in message else cls.RED

        if len(message) > 40:
            parts = message.split(", ", 1)
            t = cls.FONT_LARGE.render(parts[0], True, color)
            cls._blit_centered(screen, t, w//2, int(h*0.46))
            if len(parts) > 1:
                t = cls.FONT.render(parts[1], True, color)
                cls._blit_centered(screen, t, w//2, int(h*0.57))
        else:
            t = cls.FONT_LARGE.render(message, True, color)
            cls._blit_centered(screen, t, w//2, int(h*0.50))

    # ----------------------------------------------------------
    @classmethod
    def draw_game_over(cls, screen, score: int, level: int):
        """Pantalla de Game Over del reto matemático."""
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen,
                         int(w*0.15), int(h*0.20),
                         int(w*0.85), int(h*0.82),
                         color=(10, 0, 20), alpha=0.92)
        pygame.draw.rect(screen, cls.RED,
                         (int(w*0.15), int(h*0.20),
                          int(w*0.70), int(h*0.62)), 2)

        t = cls.FONT_TITLE.render("GAME OVER", True, cls.RED)
        cls._blit_centered(screen, t, w//2, int(h*0.33))

        pygame.draw.line(screen, cls.RED,
                         (int(w*0.25), int(h*0.42)),
                         (int(w*0.75), int(h*0.42)), 1)

        t = cls.FONT_LARGE.render(f"Puntuacion: {score}", True, cls.WHITE)
        cls._blit_centered(screen, t, w//2, int(h*0.50))
        t = cls.FONT_LARGE.render(f"Nivel alcanzado: {level}", True, cls.WHITE)
        cls._blit_centered(screen, t, w//2, int(h*0.59))

        t = cls.FONT.render("ESPACIO = reintentar  |  Q = salir", True, cls.GREEN)
        cls._blit_centered(screen, t, w//2, int(h*0.72))

    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum_game_over(cls, screen, correct_count: int, message: str):
        """Pantalla de fin de juego para sumas rápidas."""
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen,
                         int(w*0.15), int(h*0.20),
                         int(w*0.85), int(h*0.82),
                         color=(10, 0, 20), alpha=0.92)

        color = cls.GREEN if correct_count > 10 else cls.ORANGE if correct_count > 5 else cls.RED
        pygame.draw.rect(screen, color,
                         (int(w*0.15), int(h*0.20),
                          int(w*0.70), int(h*0.62)), 2)

        t = cls.FONT_TITLE.render("FIN DEL JUEGO", True, color)
        cls._blit_centered(screen, t, w//2, int(h*0.33))

        pygame.draw.line(screen, color,
                         (int(w*0.25), int(h*0.42)),
                         (int(w*0.75), int(h*0.42)), 1)

        t = cls.FONT_LARGE.render(f"Sumas correctas: {correct_count}", True, cls.WHITE)
        cls._blit_centered(screen, t, w//2, int(h*0.52))

        if message:
            t = cls.FONT.render(message, True, cls.GRAY)
            cls._blit_centered(screen, t, w//2, int(h*0.62))

        t = cls.FONT.render("ESPACIO = reintentar  |  Q = salir", True, cls.GREEN)
        cls._blit_centered(screen, t, w//2, int(h*0.72))

    # ----------------------------------------------------------
    @classmethod
    def check_button_click(cls, buttons: dict, x: int, y: int) -> str:
        """Verifica clic en botones. Retorna action o ''."""
        for key, btn in buttons.items():
            if btn["x1"] <= x <= btn["x2"] and btn["y1"] <= y <= btn["y2"]:
                return btn["action"]
        return ""

    # ----------------------------------------------------------
    @classmethod
    def draw_hand_cursor(cls, frame, hand_data: dict):
        """Dibuja el cursor de la mano sobre el frame OpenCV."""
        if not hand_data.get("found"):
            return

        is_pinching  = hand_data["is_pinching"]
        line_color   = (0, 220, 100) if is_pinching else (220, 50, 50)
        cursor_color = (0, 220, 100) if is_pinching else (220, 50, 50)

        cv2.line(frame,
                 (hand_data["thumb_x"], hand_data["thumb_y"]),
                 (hand_data["index_x"], hand_data["index_y"]),
                 line_color, 2)
        cv2.circle(frame, (hand_data["thumb_x"], hand_data["thumb_y"]), 8, (255, 80, 0), -1)
        cv2.circle(frame, (hand_data["index_x"], hand_data["index_y"]), 8, (0, 200, 255), -1)
        cv2.circle(frame, (hand_data["mid_x"],   hand_data["mid_y"]),
                   20, cursor_color, -1 if is_pinching else 2)