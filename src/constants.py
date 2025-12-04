# src/constants.py

"""
Módulo para definir todas las constantes físicas y de simulación del proyecto.
Centralizar las constantes aquí permite modificar los parámetros del experimento
fácilmente sin alterar la lógica del código.
"""

import numpy as np

m = 0.05            # Masa en kg
L_0 = 0.02          # Longitud natural del resorte
k = 10.0            # Constante de los resortes
dt =  0.0005        # Paso de tiempo
g = 9.778           # Gravedad en Bogotá/Colombia UNAL
steps = 50          # Simulación

N = 50              # Cantidad de masas
r = np.zeros((N,2)) #Array de posiciones

# En simulaciones físicas, el suelo se suele modelar como un resorte
#   muy rígido que solo se activa cuando penetras la superficie.
# Si y < 0, aplicamos una fuerza hacia arriba:
#   F_{suelo} = -k_{suelo} * y 
#       (Como y es negativo, la fuerza será positiva/hacia arriba).

k_ground = 10000