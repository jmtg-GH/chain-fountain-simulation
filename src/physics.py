# src/physics.py

import numpy as np
import constants as ct

F_gravity = np.zeros((ct.N,2))
F_gravity += [0, -ct.m * ct.g]

r = np.zeros((ct.N,2)) # Array de posiciones

# Posición inicial (Cadena verticalmente soltada desde y = 2)
for i in range(ct.N):
    r[i] = [0, 2.0 + i * ct.L_0]

v = np.zeros((ct.N,2))
a = np.zeros((ct.N,2))

steps = 10000        # Simulación


#    La ley de Hooke dicta \vec{F} = k (|d| - L_0) \hat{d}. Lo que quiere decir que la fuerza
#    de un resorte está en función de su longitud natural (L_0), su constante k y la distancia
#    que el resorte se haya comprimido o estirado.

#    Para evitar calcular el vector unitario en la dirección del resorte, podemos decir que
#    \hat{d} = \vec{d}/|d| con lo que la Fuerza del resorte sería: F = k (1 - L_0/|d|)d


# La magnitud del vector d

# dists = np.linalg.norm(delta_r, axis=1)

# dists = dists[:, np.newaxis]

# Calculando fuerzas de resorte...
# f_springs = ct.k*(1 - ct.L_0/dists)*delta_r

# Creando array de fuerzas totales...
# F = F_gravity.copy()
# F[:-1] += f_springs
# F[1:] -= f_springs

# mask = r[:, 1] < 0  # Crea un array de True/False
#   r[mask] selecciona solo las filas donde la condición es True

# underground = ct.r[:, 1] < 0

# F[underground, 1] = F[underground, 1] - ct.k_ground*ct.r[underground, 1]

# Para que la cadena no rebote, se necesita una fricción. El modelo más simple es el de la fricción
#   viscosa F = -\gamma v, donde \gamma es el coeficiente de fricción.


# F = F - ct.gamma * ct.v

for step in range(steps - 1):
    #Reinicio de Fuerzas en cada paso
    F = np.zeros((ct.N,2))

    # Gravedad
    F = F_gravity.copy()
    # Fricción
    # Para que la cadena no rebote infinitamente, se necesita una fricción.
    #   El modelo más simple es el de la fricción viscosa
    #   F = -\gamma v, donde \gamma es el coeficiente de fricción.
    F = F - ct.gamma * v
    # Ley de Hooke
    delta_r = r[1: ,:] - r[:-1,:] # Vector que separa a las masas
    
    dists = np.linalg.norm(delta_r, axis=1) # Distancia entre las masas
    
    dists = dists[:, np.newaxis] # De arreglo plano a columna
    
    f_springs = ct.k * (1 - ct.L_0/dists) * delta_r # Fuerzas de resorte
    F[:-1,:] = F[:-1,:] + f_springs # Agregando fuerzas de resortes derechos
    F[1: ,:] = F[1: ,:] - f_springs # Agregando fuerzas de resortes izquierdos
    # Colisión con el suelo
    underground = r[:, 1] - 1e-14 < 0 # Arreglo booleano para saber qué masa está bajo el suelo
    F[underground, 1] = F[underground, 1] - ct.k_ground * r[underground, 1] # Si la masa intenta
                                        #   traspasar el suelo, recibe una fuerza de resorte

    a = F / ct.m        # Cálculo de aceleración
    v =  v + a * ct.dt  # Velocidad
    r =  r + v * ct.dt  # Posición

    if step % 100 == 0:
        print(f"Step {step}: Y_min = {np.min(r[:,1]):.4f}")