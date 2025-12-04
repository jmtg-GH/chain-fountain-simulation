# src/physics.py

import numpy as np
import constants as ct

F_gravity = np.zeros((ct.N,2))
F_gravity += [0, -ct.m*ct.g]

delta_r = ct.r[1:]-ct.r[:-1]

"""
    La ley de Hooke dicta \vec{F} = k (|d| - L_0) \hat{d}. Lo que quiere decir que la fuerza
    de un resorte está en función de su longitud natural (L_0), su constante k y la distancia
    que el resorte se haya comprimido o estirado.

    Para evitar calcular el vector unitario en la dirección del resorte, podemos decir que
    \hat{d} = \vec{d}/|d| con lo que la Fuerza del resorte sería: F = k (1 - L_0/|d|)d
"""

# La magnitud del vector d

dists = np.linalg.norm(delta_r, axis=1)

dists = dists[:, np.newaxis]

# Calculando fuerzas de resorte...
f_springs = ct.k*(1 - ct.L_0/dists)*delta_r

# Creando array de fuerzas totales...
F = F_gravity.copy()
F[:-1] += f_springs
F[1:] -= f_springs

# mask = r[:, 1] < 0  # Crea un array de True/False
#   r[mask] selecciona solo las filas donde la condición es True

underground = ct.r[:, 1] < 0

F[underground, 1] = F[underground, 1] - ct.k_ground*ct.r[underground, 1]

