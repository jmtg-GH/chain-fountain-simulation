# src/constants.py

"""
Módulo para definir todas las constantes físicas y de simulación del proyecto.
Centralizar las constantes aquí permite modificar los parámetros del experimento
fácilmente sin alterar la lógica del código.
"""

import numpy as np

m = 0.05            # Masa en kg
L_0 = 0.05          # Longitud natural del resorte
k = 1000.0          # Constante de los resortes
k_ground = 1000000.0  # Constante del suelo
dt =  0.001         # Paso de tiempo
g = 9.778           # Gravedad en Bogotá/Colombia UNAL
# Se necesita una fricción viscosa
gamma = 0.1

N = 50              # Cantidad de masas

# En simulaciones físicas, el suelo se suele modelar como un resorte
#   muy rígido que solo se activa cuando penetras la superficie.
# Si y < 0, aplicamos una fuerza hacia arriba:
#   F_{suelo} = -k_{suelo} * y 
#       (Como y es negativo, la fuerza será positiva/hacia arriba).

