# ============================================================
#  ui/hud.py
#  Responsabilidad: dibujar todos los overlays y textos
#  sobre la pantalla de Pygame.
#  No toma decisiones de juego, solo pinta.
# ============================================================

import pygame
import cv2
import numpy as np
from config import WINDOW_W, WINDOW_H, TIME_LIMIT


class HUD:
    FONT  = None
    WHITE = (255, 255, 255)
    BLACK = (0,   0,   0)
    GREEN = (0,   255, 0)
    RED   = (255, 0,   0)
    CYAN  = (0,   255, 255)
    YELLOW= (255, 255, 0)
    GRAY  = (128, 128, 128)
    ORANGE = (255, 165, 0)
    BLUE   = (0, 0, 255)
    
    @classmethod
    def init_font(cls):
        if cls.FONT is None:
            cls.FONT = pygame.font.SysFont("Arial", 24)
    DARK_GRAY = (64, 64, 64)
    GRAY  = (150, 150, 150)
    ORANGE= (0,   165, 255)

    # ----------------------------------------------------------
    @classmethod
    def overlay_rect(cls, screen, x1, y1, x2, y2,
                     color=(0,0,0), alpha=0.75):
        """Rectángulo semitransparente sobre la pantalla."""
        width = x2 - x1
        height = y2 - y1
        overlay = pygame.Surface((width, height))
        overlay.set_alpha(int(alpha * 255))
        overlay.fill(color)
        screen.blit(overlay, (x1, y1))

    # ----------------------------------------------------------
    @classmethod
    def draw_menu(cls, screen):
        """Dibuja el menú principal con botones visuales.
        Retorna un diccionario con las coordenadas de los botones."""
        cls.init_font()
        w, h = screen.get_size()
        cls.overlay_rect(screen, 80, 75, 560, 410)

        text = cls.FONT.render("JUEGO MATEMATICO RAPIDO", True, cls.CYAN)
        screen.blit(text, (105, 130))

        # Definir botones con sus coordenadas y acciones
        buttons = {
            "play": {
                "label": "JUGAR",
                "x1": 110, "y1": 175, "x2": 530, "y2": 215,
                "action": "start_game"
            },
            "practice": {
                "label": "MODO PRACTICA",
                "x1": 110, "y1": 230, "x2": 530, "y2": 270,
                "action": "start_practice"
            },
            "quit": {
                "label": "SALIR",
                "x1": 110, "y1": 285, "x2": 530, "y2": 325,
                "action": "quit"
            }
        }

        # Dibujar los botones
        for key, btn in buttons.items():
            pygame.draw.rect(screen, cls.CYAN, (btn["x1"], btn["y1"], btn["x2"]-btn["x1"], btn["y2"]-btn["y1"]), 2)
            text = cls.FONT.render(btn["label"], True, cls.CYAN)
            screen.blit(text, (btn["x1"] + 20, btn["y1"] + 28))

        text = cls.FONT.render("Como jugar:", True, cls.GRAY)
        screen.blit(text, (105, 350))
        instrucciones = [
            ("Pellizca pulgar + indice para dibujar en el aire", 373),
            ("Escribe la respuesta antes de que se acabe el tiempo", 396),
            ("R = responder ya  |  C = limpiar  |  15 seg por op", 419),
        ]
        for texto, y in instrucciones:
            text = cls.FONT.render(texto, True, cls.GRAY)
            screen.blit(text, (105, y))
        
        return buttons

    # ----------------------------------------------------------
    @classmethod
    def draw_practice(cls, screen, canvas_surface,
                      prediction: str, confidence: float, clear_zone=None):
        """Dibuja el modo práctica en la pantalla."""
        cls.init_font()
        w, h = screen.get_size()

        # Combinar con canvas si se proporciona
        if canvas_surface is not None:
            try:
                canvas_rgb     = cv2.cvtColor(canvas_surface.copy(), cv2.COLOR_BGR2RGB)
                canvas_swapped = np.ascontiguousarray(np.swapaxes(canvas_rgb, 0, 1))  # ← esta línea
                canvas_pygame  = pygame.surfarray.make_surface(canvas_swapped)
                canvas_resized = pygame.transform.scale(canvas_pygame, (w, h))
                screen.blit(canvas_resized, (0, 0), special_flags=pygame.BLEND_ADD)
            except Exception as e:
                print(f"Error blitting canvas: {e}")

        # Dibujar zona de borrado si se proporciona
        if clear_zone:
            x1, y1, x2, y2 = clear_zone
            pygame.draw.rect(screen, cls.RED, (x1, y1, x2-x1, y2-y1), 3)
            text = cls.FONT.render("BORRAR", True, cls.RED)
            screen.blit(text, (x1 + 10, y1 + 35))

        # Barra superior
        cls.overlay_rect(screen, 0, 0, w, 68)
        text = cls.FONT.render("MODO PRACTICA", True, cls.CYAN)
        screen.blit(text, (20, 42))
        text = cls.FONT.render("ESC / M = menu", True, cls.GRAY)
        screen.blit(text, (w - 200, 42))

        # Barra inferior
        cls.overlay_rect(screen, 0, h - 72, w, h)
        if prediction:
            conf_color = cls.GREEN if confidence > 70 else cls.ORANGE
            text = cls.FONT.render(f"Leyo: {prediction}   Confianza: {confidence:.0f}%", True, conf_color)
            screen.blit(text, (20, h - 40))
        else:
            text = cls.FONT.render("Dibuja un numero (pellizca) y pulsa R para reconocer", True, cls.GRAY)
            screen.blit(text, (20, h - 40))

        text = cls.FONT.render("R: reconocer  C: limpiar  Q: salir", True, cls.GRAY)
        screen.blit(text, (20, h - 12))

    # ----------------------------------------------------------
    @classmethod
    def draw_game(cls, screen, canvas_surface, game, clear_zone=None):
        """Dibuja el HUD del juego en la pantalla."""
        cls.init_font()
        w, h = screen.get_size()

        # Combinar con canvas si se proporciona
        if canvas_surface is not None:
            try:
                canvas_rgb     = cv2.cvtColor(canvas_surface.copy(), cv2.COLOR_BGR2RGB)
                canvas_swapped = np.ascontiguousarray(np.swapaxes(canvas_rgb, 0, 1))  # ← esta línea
                canvas_pygame  = pygame.surfarray.make_surface(canvas_swapped)
                canvas_resized = pygame.transform.scale(canvas_pygame, (w, h))
                screen.blit(canvas_resized, (0, 0), special_flags=pygame.BLEND_ADD)
            except Exception as e:
                print(f"Error blitting canvas: {e}")

        # Dibujar zona de borrado si se proporciona
        if clear_zone:
            x1, y1, x2, y2 = clear_zone
            pygame.draw.rect(screen, cls.RED, (x1, y1, x2-x1, y2-y1), 3)
            text = cls.FONT.render("BORRAR", True, cls.RED)
            screen.blit(text, (x1 + 10, y1 + 35))

        # --- Barra superior: operación + tiempo ---
        cls.overlay_rect(screen, 0, 0, w, 80)
        text = cls.FONT.render(game.current_op + " = ?", True, cls.WHITE)
        screen.blit(text, (20, 52))

        t = game.time_left()
        t_color = cls.GREEN if t > 5 else cls.ORANGE if t > 3 else cls.RED
        text = cls.FONT.render(f"{int(t)}s", True, t_color)
        screen.blit(text, (w - 80, 52))

        bar_w = int((t / TIME_LIMIT) * (w - 220))
        pygame.draw.rect(screen, (50, 50, 50), (w - 210, 62, 200, 10))
        pygame.draw.rect(screen, t_color, (w - 210, 62, bar_w, 10))

        # --- Barra inferior: nivel, puntos, vidas ---
        cls.overlay_rect(screen, 0, h - 80, w, h)
        text = cls.FONT.render(f"Nivel: {game.level}", True, cls.CYAN)
        screen.blit(text, (20, h - 50))
        text = cls.FONT.render(f"Pts: {game.score}", True, cls.GREEN)
        screen.blit(text, (20, h - 20))

        for i in range(5):
            color = cls.RED if i < game.lives else cls.GRAY
            pygame.draw.circle(screen, color, (200 + i * 30, h - 35), 8)

        text = cls.FONT.render("R: resp ya  C: limpiar  Q: salir", True, cls.GRAY)
        screen.blit(text, (w - 450, h - 14))

    # ----------------------------------------------------------
    @classmethod
    def draw_feedback(cls, screen, message: str):
        cls.init_font()
        w, h = screen.get_size()
        # Caja de feedback más grande para mensajes largos
        cls.overlay_rect(screen, 50, int(h*0.35), w-50, int(h*0.65))
        color = cls.GREEN if "CORRECTO" in message else cls.RED
        
        # Si el mensaje es muy largo, dividirlo en dos líneas
        if len(message) > 40:
            parts = message.split(", ")
            text = cls.FONT.render(parts[0], True, color)
            screen.blit(text, (100, int(h*0.45)))
            if len(parts) > 1:
                text = cls.FONT.render(parts[1], True, color)
                screen.blit(text, (100, int(h*0.58)))
        else:
            text = cls.FONT.render(message, True, color)
            screen.blit(text, (100, int(h*0.52)))

    # ----------------------------------------------------------
    @classmethod
    def draw_game_over(cls, screen, score: int, level: int):
        cls.init_font()
        w, h = screen.get_size()
        cls.overlay_rect(screen, 100, 108, 540, 372,
                         color=(0, 0, 40), alpha=0.88)
        text = cls.FONT.render("GAME OVER", True, cls.RED)
        screen.blit(text, (195, 178))
        text = cls.FONT.render(f"Puntuacion: {score}", True, cls.WHITE)
        screen.blit(text, (185, 232))
        text = cls.FONT.render(f"Nivel alcanzado: {level}", True, cls.WHITE)
        screen.blit(text, (185, 278))
        text = cls.FONT.render("ESPACIO = reintentar  |  Q = salir", True, cls.GREEN)
        screen.blit(text, (128, 338))

    # ----------------------------------------------------------
    @classmethod
    def check_button_click(cls, buttons: dict, x: int, y: int) -> str:
        """Verifica si se hizo clic en algún botón.
        Retorna la acción del botón o una cadena vacía si no hay clic."""
        for key, btn in buttons.items():
            if btn["x1"] <= x <= btn["x2"] and btn["y1"] <= y <= btn["y2"]:
                return btn["action"]
        return ""

    # ----------------------------------------------------------
    @classmethod
    def draw_menu_game(cls, screen, rapid_time: int = 60):
        """Dibuja el menú para elegir entre Reto Matemático y Sumas Rápidas.
        rapid_time se utiliza para mostrar el tiempo seleccionado en el botón de sumas.
        Retorna un diccionario con las coordenadas de los botones."""
        cls.init_font()
        w, h = screen.get_size()
        cls.overlay_rect(screen, 80, 75, 560, 440)

        text = cls.FONT.render("ELIGE MODO", True, cls.CYAN)
        screen.blit(text, (180, 130))

        # Definir botones
        buttons = {
            "reto": {
                "label": "RETO MATEMATICO",
                "x1": 110, "y1": 175, "x2": 530, "y2": 215,
                "action": "start_reto"
            },
            "sumas": {
                "label": f"SUMAS RAPIDAS ({rapid_time}s)",
                "x1": 110, "y1": 230, "x2": 530, "y2": 270,
                "action": "start_sumas"
            },
            "menu": {
                "label": "VOLVER AL MENU",
                "x1": 110, "y1": 365, "x2": 530, "y2": 405,
                "action": "back_menu"
            }
        }

        # Agregar botones para seleccionar duración de sumas rápidas
        times = [(60, "1 min"), (180, "3 min"), (300, "5 min")]
        tx = 110
        ty = 275
        for sec, label in times:
            buttons[f"time_{sec}"] = {
                "label": label,
                "x1": tx, "y1": ty, "x2": tx + 120, "y2": ty + 30,
                "action": f"set_time_{sec}"
            }
            tx += 130

        # Dibujar los botones
        for key, btn in buttons.items():
            color = cls.CYAN
            thickness = 2
            txt_color = cls.CYAN
            # si es un botón de tiempo seleccionado, colorear de verde
            if key.startswith("time_"):
                sec = int(key.split("_")[1])
                if sec == rapid_time:
                    color = cls.GREEN
                    txt_color = cls.WHITE
                    thickness = 3
            pygame.draw.rect(screen, color, (btn["x1"], btn["y1"], btn["x2"]-btn["x1"], btn["y2"]-btn["y1"]), thickness)
            text = cls.FONT.render(btn["label"], True, txt_color)
            screen.blit(text, (btn["x1"] + 20, btn["y1"] + 28))

        text = cls.FONT.render("Modos:", True, cls.GRAY)
        screen.blit(text, (105, 350))
        info = [
            ("Reto: 5 vidas, sumar y restar, aumentar dificultad", 373),
            (f"Sumas: {rapid_time} segundos, solo sumas, 1 error = fin", 396),
        ]
        for texto, y in info:
            text = cls.FONT.render(texto, True, cls.GRAY)
            screen.blit(text, (105, y))
        
        return buttons

    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum(cls, screen, current_sum: str, correct_count: int, 
                       time_left: float, difficulty: int, time_limit: float = 60.0,
                       canvas_surface=None, prediction: str = "", confidence: float = 0.0):
        """Dibuja la interfaz del juego de sumas rápidas con canvas."""
        cls.init_font()
        w, h = screen.get_size()
        
        # Combinar con canvas si se proporciona
        if canvas_surface is not None:
            try:
                canvas_rgb     = cv2.cvtColor(canvas_surface.copy(), cv2.COLOR_BGR2RGB)
                canvas_swapped = np.ascontiguousarray(np.swapaxes(canvas_rgb, 0, 1))  # ← esta línea
                canvas_pygame  = pygame.surfarray.make_surface(canvas_swapped)
                canvas_resized = pygame.transform.scale(canvas_pygame, (w, h))
                screen.blit(canvas_resized, (0, 0), special_flags=pygame.BLEND_ADD)
            except Exception as e:
                print(f"Error blitting canvas: {e}")
        
        # --- Barra superior: operación (vertical) + tiempo ---
        cls.overlay_rect(screen, 0, 0, w, 120)  # un poco más de alto para mostrar varias líneas

        # intentamos formatear como suma en columnas (alinear a la derecha)
        op1, op2 = "", ""
        if "+" in current_sum:
            parts = current_sum.split("+")
            op1 = parts[0].strip()
            op2 = parts[1].strip()
        else:
            op1 = current_sum
        text1 = op1
        text2 = "+ " + op2 if op2 else ""
        x_right = 220
        y_top = 50
        # usar posiciones fijas
        text = cls.FONT.render(text1, True, cls.WHITE)
        screen.blit(text, (x_right - 100, y_top))
        if text2:
            y_second = y_top + 40
            text = cls.FONT.render(text2, True, cls.WHITE)
            screen.blit(text, (x_right - 100, y_second))
            # línea horizontal
            line_y = y_second + 20
            pygame.draw.line(screen, cls.WHITE, (x_right - 110, line_y), (x_right + 10, line_y), 2)
            # resultado
            y_result = line_y + 40
            text = cls.FONT.render("= ?", True, cls.WHITE)
            screen.blit(text, (x_right - 100, y_result))
        else:
            text = cls.FONT.render(current_sum + " = ?", True, cls.WHITE)
            screen.blit(text, (20, y_top))

        # tiempo restante en la barra superior
        t_color = cls.GREEN if time_left > 30 else cls.ORANGE if time_left > 10 else cls.RED
        text = cls.FONT.render(f"{int(time_left)}s", True, t_color)
        screen.blit(text, (w - 80, 52))

        # barra de progreso del tiempo
        bar_w = int((time_left / time_limit) * (w - 220)) if time_limit > 0 else 0
        pygame.draw.rect(screen, (50, 50, 50), (w - 210, 62, 200, 10))
        pygame.draw.rect(screen, t_color, (w - 210, 62, bar_w, 10))

        # --- Barra inferior: estadísticas ---
        cls.overlay_rect(screen, 0, h - 100, w, h)
        text = cls.FONT.render(f"Correctas: {correct_count}", True, cls.GREEN)
        screen.blit(text, (20, h - 60))
        text = cls.FONT.render(f"Nivel: {difficulty}", True, cls.CYAN)
        screen.blit(text, (20, h - 20))

        # Mostrar predicción si existe
        if prediction:
            conf_color = cls.GREEN if confidence > 70 else cls.ORANGE
            text = cls.FONT.render(f"Respuesta: {prediction}", True, conf_color)
            screen.blit(text, (w - 350, h - 30))

        text = cls.FONT.render("R: reconocer  C: limpiar  0-9: escribir  ESC: salir", True, cls.GRAY)
        screen.blit(text, (w - 550, h - 14))


    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum_feedback(cls, screen, message: str, correct_count: int):
        """Dibuja el feedback durante el juego de sumas rápidas."""
        cls.init_font()
        w, h = screen.get_size()
        # Caja de feedback
        cls.overlay_rect(screen, 50, int(h*0.35), w-50, int(h*0.65))
        color = cls.GREEN if "CORRECTO" in message else cls.RED
        
        # Mensaje principal
        text = cls.FONT.render(message.split("!")[0] + "!", True, color)
        screen.blit(text, (int(w*0.15), int(h*0.45)))
        
        # Mostrar contador
        text = cls.FONT.render(f"Total: {correct_count}", True, cls.WHITE)
        screen.blit(text, (int(w*0.15), int(h*0.58)))

    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum_game_over(cls, screen, correct_count: int, message: str):
        """Dibuja la pantalla de fin de juego para sumas rápidas."""
        cls.init_font()
        w, h = screen.get_size()
        cls.overlay_rect(screen, 100, 108, 540, 372,
                         color=(0, 0, 40), alpha=0.88)
        
        color = cls.GREEN if correct_count > 10 else cls.ORANGE if correct_count > 5 else cls.RED
        text = cls.FONT.render("FIN DEL JUEGO", True, color)
        screen.blit(text, (180, 178))
        text = cls.FONT.render(f"Sumas correctas: {correct_count}", True, cls.WHITE)
        screen.blit(text, (150, 232))
        text = cls.FONT.render("ESPACIO = reintentar  |  Q = salir", True, cls.GREEN)
        screen.blit(text, (128, 338))

    # ----------------------------------------------------------
    @classmethod
    def draw_hand_cursor(cls, frame, hand_data: dict):
        """Dibuja el cursor de la mano sobre el frame."""
        if not hand_data.get("found"):
            return

        is_pinching = hand_data["is_pinching"]
        line_color  = cls.GREEN if is_pinching else cls.RED

        cv2.line(frame,
                 (hand_data["thumb_x"], hand_data["thumb_y"]),
                 (hand_data["index_x"], hand_data["index_y"]),
                 line_color, 2)
        cv2.circle(frame, (hand_data["thumb_x"], hand_data["thumb_y"]),
                   8, (255, 0, 0), -1)
        cv2.circle(frame, (hand_data["index_x"], hand_data["index_y"]),
                   8, cls.CYAN, -1)

        cursor_color = cls.GREEN if is_pinching else cls.RED
        cursor_fill  = -1 if is_pinching else 2
        cv2.circle(frame,
                   (hand_data["mid_x"], hand_data["mid_y"]),
                   20, cursor_color, cursor_fill)
