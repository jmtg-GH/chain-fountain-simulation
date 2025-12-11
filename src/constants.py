# src/constants.py
import numpy as np

"""
MÓDULO DE CONSTANTES FÍSICAS Y GEOMÉTRICAS
------------------------------------------
Define los parámetros que gobiernan la simulación del Efecto Mould.
Los valores han sido ajustados experimentalmente para garantizar estabilidad numérica
y la aparición del fenómeno de "fuente de cadena".
"""

# --- PARÁMETROS DE LA CADENA ---
N = 700                 # Número total de eslabones (masas puntuales)
m = 0.005               # Masa de cada eslabón [kg]
L_0 = 0.025             # Longitud natural del resorte entre masas [m]
bead_radius = 0.005     # Radio físico de la masa para colisiones [m]

# --- PARÁMETROS DE FUERZAS INTERNAS ---
# Rigidez Axial (Hooke): Evita que la cadena se estire como un elástico.
k_spring = 2000.0       # [N/m]

# Rigidez a la Flexión (Bending Stiffness):
# CRÍTICO PARA EL EFECTO MOULD. Penaliza que la cadena se doble demasiado.
# Esto obliga a la cadena a abrir su radio de giro al salir del vaso.
k_stiff = 150.0         # [N/rad]
delta_offset = 0.3      # Tolerancia de curvatura antes de aplicar fuerza

# --- PARÁMETROS DEL ENTORNO ---
g = 9.81                # Aceleración gravitacional [m/s^2]
gamma_air = 0.01        # Coeficiente de fricción viscosa con el aire (Bajo para conservar energía)

# Interacción con Superficies (Suelo/Paredes)
k_ground = 8000.0       # Rigidez de las paredes (Penalización por penetración) [N/m]
gamma_ground = 0.05      # Fricción/Amortiguamiento al chocar con superficies

# --- GEOMETRÍA DEL EXPERIMENTO (EL VASO) ---
H_table = 2.0           # Altura de la base del vaso [m]
H_vaso_height = 0.2     # Altura de las paredes del vaso [m]
H_vaso_top = H_table + H_vaso_height

# Definición de las paredes en el eje X
X_wall_left = -0.15     # Pared izquierda
X_wall_inner = 0.15     # Pared derecha (Cara interna)
X_wall_outer = 0.25     # Pared derecha (Cara externa/Grosor)

# El "Rodillo" o Borde del Vaso
# Se modela como un círculo para permitir un flujo suave de la cadena.
rim_radius = 0.05       # Radio del borde [m]
rim_center = np.array([X_wall_inner + rim_radius, H_vaso_top])

# --- CONTROL DE SIMULACIÓN ---
dt_min = 0.0001         # Paso de tiempo sugerido para la integración