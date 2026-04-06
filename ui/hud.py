# ============================================================
#  ui/hud.py
#  Paleta: F5276C (rosa), F54927 (naranja rojo), F5B027 (amarillo)
#  Posiciones RELATIVAS — funciona en cualquier resolución.
# ============================================================

import pygame
import cv2
import numpy as np
import time
from config import TIME_LIMIT


class HUD:
    FONT        = None
    FONT_LARGE  = None
    FONT_SMALL  = None
    FONT_TITLE  = None

    # ── Paleta principal ───────────────────────────────────────
    PINK    = (245,  39, 108)   # F5276C
    ORANGE  = (245,  73,  39)   # F54927
    YELLOW  = (245, 176,  39)   # F5B027
    WHITE   = (255, 255, 255)
    BLACK   = (0,   0,   0)
    DARK    = (15,   8,  18)    # fondo oscuro cálido
    DARK2   = (30,  12,  28)    # variante panel
    GRAY    = (180, 150, 160)   # gris rosado
    GREEN   = (80,  220, 120)   # solo para correcto/vidas
    RED_ERR = (220,  50,  50)   # solo para errores

    # Variables para la animación
    TUTORIAL_FRAMES  = []   # lista de surfaces pygame
    TUTORIAL_TIMER   = 0.0  # tiempo del último frame
    TUTORIAL_INDEX   = 0    # frame actual
    TUTORIAL_FPS     = 2   # fotogramas por segundo    

    # ----------------------------------------------------------

    @classmethod
    def load_tutorial(cls, folder_path: str):
        """Carga todos los PNG de la carpeta en orden."""
        import os, re
        if cls.TUTORIAL_FRAMES:
            return  # ya cargados

        if not os.path.exists(folder_path):
            print(f"[HUD] ⚠ No encontrada carpeta tutorial: {folder_path}")
            return

        files = sorted([
            f for f in os.listdir(folder_path)
            if f.lower().endswith(".png")
        ])

        for f in files:
            full = os.path.join(folder_path, f)
            cls.TUTORIAL_FRAMES.append(
                pygame.image.load(full).convert_alpha()
            )

        print(f"[HUD] ✓ Tutorial: {len(cls.TUTORIAL_FRAMES)} frames cargados")
    @classmethod
    def init_font(cls):
        screen = pygame.display.get_surface()
        w = screen.get_width() if screen else 640
        base = max(16, int(w * 0.022))
        cls.FONT_SMALL = pygame.font.SysFont("Consolas", int(base * 0.75))
        cls.FONT       = pygame.font.SysFont("Consolas", base)
        cls.FONT_LARGE = pygame.font.SysFont("Consolas", int(base * 1.8))
        cls.FONT_TITLE = pygame.font.SysFont("Consolas", int(base * 2.8))

    @classmethod
    def _blit_centered(cls, screen, surf, cx, cy):
        rect = surf.get_rect(center=(cx, cy))
        screen.blit(surf, rect)

    @classmethod
    def overlay_rect(cls, screen, x1, y1, x2, y2, color=(0,0,0), alpha=0.75):
        w = max(1, x2 - x1)
        h = max(1, y2 - y1)
        surf = pygame.Surface((w, h))
        surf.set_alpha(int(alpha * 255))
        surf.fill(color)
        screen.blit(surf, (x1, y1))

    @classmethod
    def _blit_canvas(cls, screen, canvas_surface):
        if canvas_surface is None:
            return
        try:
            w, h = screen.get_size()
            rgb     = cv2.cvtColor(canvas_surface.copy(), cv2.COLOR_BGR2RGB)
            swapped = np.ascontiguousarray(np.swapaxes(rgb, 0, 1))
            pg      = pygame.surfarray.make_surface(swapped)
            scaled  = pygame.transform.scale(pg, (w, h))
            screen.blit(scaled, (0, 0), special_flags=pygame.BLEND_ADD)
        except Exception as e:
            print(f"[HUD] canvas error: {e}")

    # ----------------------------------------------------------
    @classmethod
    def _draw_button(cls, screen, btn, accent=None):
        """Botón con borde izquierdo grueso de acento."""
        x1, y1 = btn["x1"], btn["y1"]
        x2, y2 = btn["x2"], btn["y2"]
        bw, bh = x2 - x1, y2 - y1
        color  = accent or cls.PINK

        cls.overlay_rect(screen, x1, y1, x2, y2, color=cls.DARK2, alpha=0.88)
        pygame.draw.rect(screen, color, (x1, y1, 4, bh))
        pygame.draw.rect(screen, color, (x1, y1, bw, bh), 1)

        label = btn.get("label", "")
        t = cls.FONT.render(label, True, cls.WHITE)
        cls._blit_centered(screen, t, x1 + bw // 2, y1 + bh // 2)

    # ----------------------------------------------------------
    @classmethod
    def _decorative_lines(cls, screen):
        """Líneas decorativas en las cuatro esquinas."""
        w, h = screen.get_size()
        s     = int(min(w, h) * 0.06)
        thick = 2
        pygame.draw.line(screen, cls.PINK,   (0, s),      (s, 0),      thick)
        pygame.draw.line(screen, cls.ORANGE, (0, s*2),    (s*2, 0),    thick)
        pygame.draw.line(screen, cls.PINK,   (w-s, 0),    (w, s),      thick)
        pygame.draw.line(screen, cls.ORANGE, (w-s*2, 0),  (w, s*2),    thick)
        pygame.draw.line(screen, cls.PINK,   (0, h-s),    (s, h),      thick)
        pygame.draw.line(screen, cls.ORANGE, (0, h-s*2),  (s*2, h),    thick)
        pygame.draw.line(screen, cls.PINK,   (w-s, h),    (w, h-s),    thick)
        pygame.draw.line(screen, cls.ORANGE, (w-s*2, h),  (w, h-s*2),  thick)

    # ----------------------------------------------------------
    @classmethod
    def draw_menu(cls, screen):
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen, 0, 0, w, h, color=cls.DARK, alpha=0.78)
        cls._decorative_lines(screen)

        px1, py1 = int(w*0.15), int(h*0.08)
        px2, py2 = int(w*0.85), int(h*0.94)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK2, alpha=0.80)
        pygame.draw.rect(screen, cls.PINK,   (px1, py1, px2-px1, py2-py1), 2)
        pygame.draw.rect(screen, cls.ORANGE, (px1+3, py1+3, px2-px1-6, py2-py1-6), 1)

        # Título
        t1 = cls.FONT_TITLE.render("JUEGO MATEMÁTICO", True, cls.PINK)
        cls._blit_centered(screen, t1, w//2, int(h*0.18))
        t2 = cls.FONT_LARGE.render("R Á P I D O", True, cls.YELLOW)
        cls._blit_centered(screen, t2, w//2, int(h*0.28))

        pygame.draw.line(screen, cls.ORANGE,
                         (int(w*0.22), int(h*0.34)),
                         (int(w*0.78), int(h*0.34)), 1)

        bx1, bx2  = int(w*0.28), int(w*0.72)
        accents   = [cls.PINK, cls.ORANGE, cls.YELLOW, cls.PINK]
        buttons   = {
            "play": {
                "label": "JUGAR",
                "x1": bx1, "y1": int(h*0.38),
                "x2": bx2, "y2": int(h*0.49),
                "action": "start_game"
            },
            "practice": {
                "label": "MODO PRACTICA",
                "x1": bx1, "y1": int(h*0.52),
                "x2": bx2, "y2": int(h*0.63),
                "action": "start_practice"
            },
            "instructions": {                       
                "label": "INSTRUCCIONES",
                "x1": bx1, "y1": int(h*0.62),
                "x2": bx2, "y2": int(h*0.72),
                "action": "show_instructions"
            },
            "quit": {
                "label": "SALIR",
                "x1": bx1, "y1": int(h*0.66),
                "x2": bx2, "y2": int(h*0.77),
                "action": "quit"
            }
        }

        for i, (key, btn) in enumerate(buttons.items()):
            cls._draw_button(screen, btn, accent=accents[i])

        tips = [
            "Pellizca pulgar + indice para dibujar",
            "Cierra el puno para enviar tu respuesta",
        ]
        for i, txt in enumerate(tips):
            t = cls.FONT_SMALL.render(txt, True, cls.GRAY)
            cls._blit_centered(screen, t, w//2, int(h*0.84) + i * int(h*0.04))

        return buttons



    # ----------------------------------------------------------
    @classmethod
    def draw_menu_game(cls, screen, rapid_time: int = 60):
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen, 0, 0, w, h, color=cls.DARK, alpha=0.78)
        cls._decorative_lines(screen)

        px1, py1 = int(w*0.12), int(h*0.08)
        px2, py2 = int(w*0.88), int(h*0.94)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK2, alpha=0.80)
        pygame.draw.rect(screen, cls.PINK,   (px1, py1, px2-px1, py2-py1), 2)
        pygame.draw.rect(screen, cls.ORANGE, (px1+3, py1+3, px2-px1-6, py2-py1-6), 1)

        t = cls.FONT_LARGE.render("ELIGE MODO DE JUEGO", True, cls.PINK)
        cls._blit_centered(screen, t, w//2, int(h*0.17))
        pygame.draw.line(screen, cls.ORANGE,
                         (int(w*0.22), int(h*0.24)),
                         (int(w*0.78), int(h*0.24)), 1)

        bx1, bx2 = int(w*0.18), int(w*0.82)
        buttons  = {
            "reto": {
                "label": "RETO MATEMATICO  —  5 vidas, suma y resta",
                "x1": bx1, "y1": int(h*0.28),
                "x2": bx2, "y2": int(h*0.39),
                "action": "start_reto"
            },
            "sumas": {
                "label": f"SUMAS RAPIDAS  —  {rapid_time}s, solo sumas",
                "x1": bx1, "y1": int(h*0.42),
                "x2": bx2, "y2": int(h*0.53),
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
        times = [(60, "1 min"), (180, "3 min"), (300, "5 min")]
        n     = len(times)
        btn_w = int((bx2 - bx1 - int(w*0.04) * (n-1)) / n)
        tx    = bx1
        ty1, ty2 = int(h*0.58), int(h*0.67)

        t = cls.FONT_SMALL.render("Duracion de sumas rapidas:", True, cls.GRAY)
        cls._blit_centered(screen, t, w//2, int(h*0.565))

        for sec, label in times:
            selected = (sec == rapid_time)
            color = cls.YELLOW if selected else cls.GRAY
            bg    = (40, 20, 10) if selected else cls.DARK2
            cls.overlay_rect(screen, tx, ty1, tx+btn_w, ty2, color=bg, alpha=0.90)
            pygame.draw.rect(screen, color, (tx, ty1, btn_w, ty2-ty1), 3 if selected else 1)
            if selected:
                pygame.draw.rect(screen, color, (tx, ty1, 4, ty2-ty1))
            t_lbl = cls.FONT_SMALL.render(label, True, color)
            cls._blit_centered(screen, t_lbl, tx + btn_w//2, (ty1+ty2)//2)
            buttons[f"time_{sec}"] = {
                "x1": tx, "y1": ty1,
                "x2": tx+btn_w, "y2": ty2,
                "action": f"set_time_{sec}"
            }
            tx += btn_w + int(w*0.04)

        accents = [cls.PINK, cls.ORANGE, cls.YELLOW, cls.PINK]
        for i, (key, btn) in enumerate([(k, v) for k, v in buttons.items()
                                         if not k.startswith("time_")]):
            cls._draw_button(screen, btn, accent=accents[i % 3])

        return buttons
    # ----------------------------------------------------------
    @classmethod
    def draw_instructions(cls, screen):
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen, 0, 0, w, h, color=cls.DARK, alpha=0.78)
        cls._decorative_lines(screen)

        px1, py1 = int(w*0.05), int(h*0.05)
        px2, py2 = int(w*0.95), int(h*0.95)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK2, alpha=0.88)
        pygame.draw.rect(screen, cls.PINK,   (px1, py1, px2-px1, py2-py1), 2)
        pygame.draw.rect(screen, cls.ORANGE, (px1+3, py1+3, px2-px1-6, py2-py1-6), 1)

        # Título
        t = cls.FONT_LARGE.render("COMO JUGAR", True, cls.PINK)
        cls._blit_centered(screen, t, w//2, int(h*0.11))
        pygame.draw.line(screen, cls.ORANGE,
                        (int(w*0.15), int(h*0.17)),
                        (int(w*0.85), int(h*0.17)), 1)

        # ── Animación GIF ──────────────────────────────────────
        gif_x1 = int(w*0.08)
        gif_y1 = int(h*0.20)
        gif_w  = int(w*0.50)
        gif_h  = int(h*0.55)

        if cls.TUTORIAL_FRAMES:
            now     = time.time()
            interval = 1 / cls.TUTORIAL_FPS  # ej: 0.5 segundos por frame

            if cls.TUTORIAL_TIMER == 0.0:
                cls.TUTORIAL_TIMER = now  # inicializar la primera vez

            if now - cls.TUTORIAL_TIMER >= interval:
                cls.TUTORIAL_INDEX = (cls.TUTORIAL_INDEX + 1) % len(cls.TUTORIAL_FRAMES)
                cls.TUTORIAL_TIMER = now  # resetear desde ahora

            frame = pygame.transform.scale(
                cls.TUTORIAL_FRAMES[cls.TUTORIAL_INDEX], (gif_w, gif_h)
            )
            screen.blit(frame, (gif_x1, gif_y1))
            pygame.draw.rect(screen, cls.ORANGE, (gif_x1, gif_y1, gif_w, gif_h), 2)
        else:
            cls.overlay_rect(screen, gif_x1, gif_y1,
                            gif_x1+gif_w, gif_y1+gif_h,
                            color=(30,15,25), alpha=0.90)
            pygame.draw.rect(screen, cls.GRAY, (gif_x1, gif_y1, gif_w, gif_h), 1)
            t = cls.FONT_SMALL.render("sin animacion", True, cls.GRAY)
            cls._blit_centered(screen, t, gif_x1+gif_w//2, gif_y1+gif_h//2)

        # ── Texto sincronizado con el frame ───────────────────
        idx = cls.TUTORIAL_INDEX

        if idx <= 8:
            step_num    = ""
            step_title  = "PELLIZCA"
            step_color  = cls.PINK
            step_lines  = [
                "Junta el pulgar y el indice",
                "como si tomaras un lapiz",
                "",
                "Cuando los dedos esten juntos",
                "el cursor se pone verde",
            ]
        elif idx <= 15:
            step_num    = ""
            step_title  = "ESCRIBE"
            step_color  = cls.ORANGE
            step_lines  = [
                "Dibuja la respuesta en el aire",
                "frente a la camara",
                "",
                "Mueve la mano despacio",
                "para un trazo mas preciso",
            ]
        else:
            step_num    = ""
            step_title  = "ENVIA"
            step_color  = cls.YELLOW
            step_lines  = [
                "Cierra todos los dedos",
                "formando un puño",
                "",
                "El juego leera tu respuesta",
                "automaticamente",
            ]

        # Panel del texto
        tx1 = gif_x1 + gif_w + int(w*0.04)
        tx2 = int(w*0.93)
        ty1 = gif_y1
        ty2 = gif_y1 + gif_h
        cls.overlay_rect(screen, tx1, ty1, tx2, ty2, color=cls.DARK, alpha=0.60)
        pygame.draw.rect(screen, step_color, (tx1, ty1, 4, ty2-ty1))
        pygame.draw.rect(screen, step_color, (tx1, ty1, tx2-tx1, ty2-ty1), 1)

        # Número de paso grande
        t = cls.FONT_TITLE.render(step_num, True, step_color)
        t.set_alpha(40)  # muy tenue de fondo
        screen.blit(t, (tx1 + int(w*0.01), ty1 + int(h*0.02)))

        # Título del paso
        t = cls.FONT_LARGE.render(step_title, True, step_color)
        screen.blit(t, (tx1 + int(w*0.02), ty1 + int(h*0.08)))

        pygame.draw.line(screen, step_color,
                        (tx1 + int(w*0.01), ty1 + int(h*0.18)),
                        (tx2 - int(w*0.01), ty1 + int(h*0.18)), 1)

        # Líneas de descripción
        for i, line in enumerate(step_lines):
            if line == "":
                continue
            t = cls.FONT_SMALL.render(line, True, cls.WHITE if i < 2 else cls.GRAY)
            screen.blit(t, (tx1 + int(w*0.02), ty1 + int(h*0.22) + i * int(h*0.07)))

        # Indicador de pasos (3 puntos)
        dot_y = int(h*0.79)
        dot_cx = w // 2
        steps_labels = ["PELLIZCA", "ESCRIBE", "ENVIA"]
        step_actual  = 0 if idx <= 8 else 1 if idx <= 15 else 2
        for i, label in enumerate(steps_labels):
            active = (i == step_actual)
            color  = [cls.PINK, cls.ORANGE, cls.YELLOW][i]
            r      = int(h*0.018) if active else int(h*0.010)
            cx     = dot_cx + (i - 1) * int(w*0.12)
            pygame.draw.circle(screen, color, (cx, dot_y), r)
            if not active:
                pygame.draw.circle(screen, color, (cx, dot_y), r, 1)
            t = cls.FONT_SMALL.render(label, True, color if active else cls.GRAY)
            cls._blit_centered(screen, t, cx, dot_y + int(h*0.04))

        # Botón continuar
        bx1, bx2 = int(w*0.35), int(w*0.65)
        by1, by2 = int(h*0.87), int(h*0.94)
        buttons = {
            "continue": {
                "label": "CONTINUAR",
                "x1": bx1, "y1": by1,
                "x2": bx2, "y2": by2,
                "action": "continue"
            }
        }
        cls._draw_button(screen, buttons["continue"], accent=cls.PINK)

        return buttons

    # ----------------------------------------------------------
    @classmethod
    def draw_practice(cls, screen, canvas_surface,
                      prediction: str, confidence: float, clear_zone=None):
        cls.init_font()
        w, h = screen.get_size()

        cls._blit_canvas(screen, canvas_surface)

        if clear_zone:
            x1, y1, x2, y2 = clear_zone
            cls.overlay_rect(screen, x1, y1, x2, y2, color=(60,10,20), alpha=0.50)
            pygame.draw.rect(screen, cls.PINK, (x1, y1, x2-x1, y2-y1), 2)
            t = cls.FONT_SMALL.render("BORRAR", True, cls.PINK)
            cls._blit_centered(screen, t, (x1+x2)//2, (y1+y2)//2)

        bar_h = int(h * 0.11)
        cls.overlay_rect(screen, 0, 0, w, bar_h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.PINK,   (0, bar_h),   (w, bar_h),   2)
        pygame.draw.line(screen, cls.ORANGE, (0, bar_h+2), (w, bar_h+2), 1)

        t = cls.FONT_LARGE.render("MODO PRACTICA", True, cls.PINK)
        screen.blit(t, (int(w*0.03), int(h*0.025)))
        t = cls.FONT_SMALL.render("ESC = menu", True, cls.GRAY)
        screen.blit(t, (w - int(w*0.16), int(h*0.04)))

        bot_y = int(h * 0.88)
        cls.overlay_rect(screen, 0, bot_y, w, h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.PINK,   (0, bot_y),   (w, bot_y),   2)
        pygame.draw.line(screen, cls.ORANGE, (0, bot_y+2), (w, bot_y+2), 1)

        if prediction:
            cc = cls.GREEN if confidence > 70 else cls.YELLOW
            t = cls.FONT_LARGE.render(f"Leyo: {prediction}", True, cc)
            screen.blit(t, (int(w*0.03), bot_y + int(h*0.02)))
            t = cls.FONT.render(f"Confianza: {confidence:.0f}%", True, cc)
            screen.blit(t, (int(w*0.03), bot_y + int(h*0.07)))
        else:
            t = cls.FONT.render("Pellizca para dibujar  •  R = reconocer", True, cls.GRAY)
            screen.blit(t, (int(w*0.03), bot_y + int(h*0.04)))

        t = cls.FONT_SMALL.render("R: reconocer  |  C: limpiar  |  0-9: guardar muestra  |  Q: salir",
                                   True, cls.GRAY)
        screen.blit(t, (w - int(w*0.55), bot_y + int(h*0.07)))

    # ----------------------------------------------------------
    @classmethod
    def draw_game(cls, screen, canvas_surface, game, clear_zone=None):
        cls.init_font()
        w, h = screen.get_size()

        cls._blit_canvas(screen, canvas_surface)

        if clear_zone:
            x1, y1, x2, y2 = clear_zone
            cls.overlay_rect(screen, x1, y1, x2, y2, color=(60,10,20), alpha=0.50)
            pygame.draw.rect(screen, cls.PINK, (x1, y1, x2-x1, y2-y1), 2)
            t = cls.FONT_SMALL.render("BORRAR", True, cls.PINK)
            cls._blit_centered(screen, t, (x1+x2)//2, (y1+y2)//2)

        bar_h = int(h * 0.13)
        cls.overlay_rect(screen, 0, 0, w, bar_h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.PINK,   (0, bar_h),   (w, bar_h),   2)
        pygame.draw.line(screen, cls.ORANGE, (0, bar_h+2), (w, bar_h+2), 1)

        t = cls.FONT_LARGE.render(game.current_op + " = ?", True, cls.WHITE)
        screen.blit(t, (int(w*0.03), int(h*0.035)))

        tv = game.time_left()
        tc = cls.GREEN if tv > 7 else cls.YELLOW if tv > 3 else cls.PINK
        t  = cls.FONT_LARGE.render(f"{int(tv)}s", True, tc)
        screen.blit(t, (w - int(w*0.11), int(h*0.035)))

        bx  = int(w * 0.55)
        by  = int(h * 0.055)
        btw = int(w * 0.28)
        bth = int(h * 0.022)
        fw  = int((tv / TIME_LIMIT) * btw)
        pygame.draw.rect(screen, (40, 20, 30), (bx, by, btw, bth))
        pygame.draw.rect(screen, tc,            (bx, by, fw,  bth))
        pygame.draw.rect(screen, cls.GRAY,      (bx, by, btw, bth), 1)

        bot_y = int(h * 0.87)
        cls.overlay_rect(screen, 0, bot_y, w, h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.PINK,   (0, bot_y),   (w, bot_y),   2)
        pygame.draw.line(screen, cls.ORANGE, (0, bot_y+2), (w, bot_y+2), 1)

        t = cls.FONT.render(f"Nivel: {game.level}", True, cls.ORANGE)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.02)))
        t = cls.FONT.render(f"Pts: {game.score}", True, cls.YELLOW)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.07)))

        hcx = int(w * 0.28)
        hcy = bot_y + int(h * 0.065)
        hr  = int(h * 0.022)
        hg  = int(h * 0.058)
        for i in range(5):
            color = cls.PINK if i < game.lives else (50, 25, 35)
            pygame.draw.circle(screen, color, (hcx + i * hg, hcy), hr)
            pygame.draw.circle(screen, cls.GRAY, (hcx + i * hg, hcy), hr, 1)

        t = cls.FONT_SMALL.render("R: responder  |  C: limpiar  |  Puno: enviar  |  Q: salir",
                                   True, cls.GRAY)
        screen.blit(t, (w - int(w*0.50), bot_y + int(h*0.07)))

    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum(cls, screen, current_sum: str, correct_count: int,
                       time_left: float, difficulty: int, time_limit: float = 60.0,
                       canvas_surface=None, prediction: str = "", confidence: float = 0.0):
        cls.init_font()
        w, h = screen.get_size()

        cls._blit_canvas(screen, canvas_surface)

        bar_h = int(h * 0.20)
        cls.overlay_rect(screen, 0, 0, w, bar_h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.PINK,   (0, bar_h),   (w, bar_h),   2)
        pygame.draw.line(screen, cls.ORANGE, (0, bar_h+2), (w, bar_h+2), 1)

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
            pygame.draw.line(screen, cls.ORANGE,
                             (col_x - 5, int(h*0.145)),
                             (col_x + int(w*0.14), int(h*0.145)), 2)
        else:
            t = cls.FONT_LARGE.render(current_sum + " = ?", True, cls.WHITE)
            screen.blit(t, (int(w*0.03), int(h*0.06)))

        tl_ratio = time_left / time_limit if time_limit > 0 else 0
        tc = cls.GREEN if tl_ratio > 0.5 else cls.YELLOW if tl_ratio > 0.2 else cls.PINK
        t  = cls.FONT_LARGE.render(f"{int(time_left)}s", True, tc)
        screen.blit(t, (w - int(w*0.11), int(h*0.04)))

        bx  = int(w * 0.50)
        by  = int(h * 0.07)
        btw = int(w * 0.35)
        bth = int(h * 0.022)
        fw  = int(tl_ratio * btw)
        pygame.draw.rect(screen, (40, 20, 30), (bx, by, btw, bth))
        pygame.draw.rect(screen, tc,            (bx, by, fw,  bth))
        pygame.draw.rect(screen, cls.GRAY,      (bx, by, btw, bth), 1)

        bot_y = int(h * 0.87)
        cls.overlay_rect(screen, 0, bot_y, w, h, color=cls.DARK, alpha=0.90)
        pygame.draw.line(screen, cls.PINK,   (0, bot_y),   (w, bot_y),   2)
        pygame.draw.line(screen, cls.ORANGE, (0, bot_y+2), (w, bot_y+2), 1)

        t = cls.FONT.render(f"Correctas: {correct_count}", True, cls.YELLOW)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.02)))
        t = cls.FONT.render(f"Nivel: {difficulty}", True, cls.ORANGE)
        screen.blit(t, (int(w*0.03), bot_y + int(h*0.07)))

        if prediction:
            cc = cls.GREEN if confidence > 70 else cls.YELLOW
            t  = cls.FONT.render(f"Leyo: {prediction}  ({confidence:.0f}%)", True, cc)
            screen.blit(t, (int(w*0.35), bot_y + int(h*0.04)))

        t = cls.FONT_SMALL.render("R: reconocer  |  C: limpiar  |  0-9: escribir  |  ESC: salir",
                                   True, cls.GRAY)
        screen.blit(t, (w - int(w*0.52), bot_y + int(h*0.07)))

    # ----------------------------------------------------------
    @classmethod
    def draw_feedback(cls, screen, message: str):
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen, int(w*0.10), int(h*0.35),
                         int(w*0.90), int(h*0.65), color=cls.DARK2, alpha=0.94)

        is_correct = "CORRECTO" in message
        color  = cls.GREEN  if is_correct else cls.PINK
        accent = cls.YELLOW if is_correct else cls.ORANGE

        pygame.draw.rect(screen, color,
                         (int(w*0.10), int(h*0.35),
                          int(w*0.80), int(h*0.30)), 2)
        pygame.draw.rect(screen, accent,
                         (int(w*0.10), int(h*0.35), 5, int(h*0.30)))

        if len(message) > 40:
            parts = message.split(", ", 1)
            t = cls.FONT_LARGE.render(parts[0], True, color)
            cls._blit_centered(screen, t, w//2, int(h*0.46))
            if len(parts) > 1:
                t = cls.FONT.render(parts[1], True, accent)
                cls._blit_centered(screen, t, w//2, int(h*0.57))
        else:
            t = cls.FONT_LARGE.render(message, True, color)
            cls._blit_centered(screen, t, w//2, int(h*0.50))

    # ----------------------------------------------------------
    @classmethod
    def draw_game_over(cls, screen, score: int, level: int):
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen, 0, 0, w, h, color=cls.DARK, alpha=0.70)
        cls._decorative_lines(screen)

        px1, py1 = int(w*0.15), int(h*0.18)
        px2, py2 = int(w*0.85), int(h*0.84)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK2, alpha=0.92)
        pygame.draw.rect(screen, cls.PINK,   (px1, py1, px2-px1, py2-py1), 2)
        pygame.draw.rect(screen, cls.ORANGE, (px1+3, py1+3, px2-px1-6, py2-py1-6), 1)
        pygame.draw.rect(screen, cls.PINK,   (px1, py1, 5, py2-py1))

        t = cls.FONT_TITLE.render("GAME OVER", True, cls.PINK)
        cls._blit_centered(screen, t, w//2, int(h*0.32))

        pygame.draw.line(screen, cls.ORANGE,
                         (int(w*0.25), int(h*0.42)),
                         (int(w*0.75), int(h*0.42)), 1)

        t = cls.FONT_LARGE.render(f"Puntuacion: {score}", True, cls.WHITE)
        cls._blit_centered(screen, t, w//2, int(h*0.52))
        t = cls.FONT_LARGE.render(f"Nivel alcanzado: {level}", True, cls.YELLOW)
        cls._blit_centered(screen, t, w//2, int(h*0.61))
        t = cls.FONT.render("ESPACIO = reintentar  |  Q = salir |  m = menu", True, cls.ORANGE)
        cls._blit_centered(screen, t, w//2, int(h*0.73))

    # ----------------------------------------------------------
    @classmethod
    def draw_rapid_sum_game_over(cls, screen, correct_count: int, message: str):
        cls.init_font()
        w, h = screen.get_size()

        cls.overlay_rect(screen, 0, 0, w, h, color=cls.DARK, alpha=0.70)
        cls._decorative_lines(screen)

        px1, py1 = int(w*0.15), int(h*0.18)
        px2, py2 = int(w*0.85), int(h*0.84)
        cls.overlay_rect(screen, px1, py1, px2, py2, color=cls.DARK2, alpha=0.92)

        color = cls.YELLOW if correct_count > 10 else cls.ORANGE if correct_count > 5 else cls.PINK
        pygame.draw.rect(screen, color, (px1, py1, px2-px1, py2-py1), 2)
        pygame.draw.rect(screen, color, (px1, py1, 5, py2-py1))

        t = cls.FONT_TITLE.render("FIN DEL JUEGO", True, color)
        cls._blit_centered(screen, t, w//2, int(h*0.32))

        pygame.draw.line(screen, cls.ORANGE,
                         (int(w*0.25), int(h*0.42)),
                         (int(w*0.75), int(h*0.42)), 1)

        t = cls.FONT_LARGE.render(f"Sumas correctas: {correct_count}", True, cls.WHITE)
        cls._blit_centered(screen, t, w//2, int(h*0.52))
        if message:
            t = cls.FONT.render(message, True, cls.GRAY)
            cls._blit_centered(screen, t, w//2, int(h*0.62))
        t = cls.FONT.render("ESPACIO = reintentar  |  Q = salir", True, cls.ORANGE)
        cls._blit_centered(screen, t, w//2, int(h*0.73))

    # ----------------------------------------------------------
    @classmethod
    def check_button_click(cls, buttons: dict, x: int, y: int) -> str:
        for key, btn in buttons.items():
            if btn["x1"] <= x <= btn["x2"] and btn["y1"] <= y <= btn["y2"]:
                return btn["action"]
        return ""

    # ----------------------------------------------------------
    @classmethod
    def draw_hand_cursor(cls, frame, hand_data: dict):
        if not hand_data.get("found"):
            return
        is_pinching = hand_data["is_pinching"]
        lc = (245, 39, 108) if is_pinching else (245, 73, 39)
        cv2.line(frame,
                 (hand_data["thumb_x"], hand_data["thumb_y"]),
                 (hand_data["index_x"], hand_data["index_y"]), lc, 2)
        cv2.circle(frame, (hand_data["thumb_x"], hand_data["thumb_y"]), 8, (245, 176, 39), -1)
        cv2.circle(frame, (hand_data["index_x"], hand_data["index_y"]), 8, (245,  39, 108), -1)
        cv2.circle(frame, (hand_data["mid_x"],   hand_data["mid_y"]),
                   20, lc, -1 if is_pinching else 2)