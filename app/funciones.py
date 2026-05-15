import math

def predecir_raices(a, b, c):
    # Validar que 'a' no sea cero (para evitar división por cero)
    if a == 0:
        return {"raices": [], "mensaje": "No es de segundo grado"}
    
    discriminante = b ** 2 - 4 * a * c
    
    if discriminante < 0:
        return {"raices": [], "mensaje": "No hay raíces reales"}
    if discriminante == 0:
        x = -b / (2 * a)
        return {"raices": [x], "mensaje": "Una raíz real (doble)"}
    
    # Para mejor precisión numérica cuando b es grande
    sqrt_disc = math.sqrt(discriminante)
    x1 = (-b + sqrt_disc) / (2 * a)
    x2 = (-b - sqrt_disc) / (2 * a)
    return {"raices": [x1, x2], "mensaje": "Dos raíces reales"}