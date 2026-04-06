# ============================================================
#  game/states.py
#  Responsabilidad: definir todos los estados posibles de la app.
#  Usar estas constantes evita errores de tipeo con strings sueltos.
# ============================================================

class State:
    MENU          = "menu"
    MENU_GAME     = "menu_game"        # Elegir entre reto o sumas rápidas
    PLAYING       = "playing" 
    INSTRUCTIONS = "instructions"         # Reto matemático
    SUMAS_RAPIDAS = "sumas_rapidas"    # Modo sumas rápidas
    PRACTICE      = "practice"
    WAITING       = "waiting"          # feedback entre operaciones
    GAME_OVER     = "game_over"
