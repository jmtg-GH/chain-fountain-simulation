# src/physics.py

"""
Módulo para todas las funciones relacionadas con el cálculo de fuerzas
y derivadas del estado para la integración numérica (Scipy).
"""

import numpy as np
from . import constants as const 

def calcular_fuerzas_netas(posiciones, velocidades):
    """
    Calcula la fuerza neta sobre cada eslabón de la cadena, incluyendo
    gravedad, fuerza de resorte y amortiguamiento.

    Args:
        posiciones (np.ndarray): Array de forma (N, 2) con las posiciones actuales.
        velocidades (np.ndarray): Array de forma (N, 2) con las velocidades actuales.

    Returns:
        np.ndarray: Array de forma (N, 2) con el vector de fuerza neta para cada eslabón.
    """
    num_eslabones = const.NUM_ESLABONES
    fuerzas_netas = np.zeros((num_eslabones, 2), dtype=float)

    # --- 1. Aplicar la Fuerza de Gravedad ---
    # Se aplica a todos los eslabones por igual.
    fuerza_gravedad = const.GRAVEDAD * const.MASA_ESLABON
    fuerzas_netas += fuerza_gravedad

    # --- 2. Aplicar la Fuerza de Conexión (Resorte) ---
    # Se calcula para cada par de eslabones adyacentes.
    for i in range(num_eslabones - 1):
        # Vector que va del eslabón i al i+1
        vector_r = posiciones[i+1] - posiciones[i]
        distancia = np.linalg.norm(vector_r)
        
        # Evitar división por cero si los eslabones están en el mismo punto
        if distancia == 0:
            continue
            
        # Dirección del vector (vector unitario)
        direccion = vector_r / distancia
        
        # Magnitud de la fuerza de resorte (Ley de Hooke)
        magnitud_fuerza = const.K_RESORTE * (distancia - const.LONGITUD_ESLABON)
        
        # Se calcula el vector completo de la fuerza del resorte
        fuerza_resorte = magnitud_fuerza * direccion
        
        # Se aplica la fuerza a ambos eslabones (3ra Ley de Newton: acción y reacción)
        fuerzas_netas[i] += fuerza_resorte
        fuerzas_netas[i+1] -= fuerza_resorte

    # --- 3. Aplicar la Fuerza de Amortiguamiento (Fricción) ---
    # Esta fuerza se opone a la velocidad para disipar energía y estabilizar el sistema.
    fuerza_amortiguamiento = -const.COEF_AMORTIGUAMIENTO * velocidades
    fuerzas_netas += fuerza_amortiguamiento
    
    # --- 4. APLICAR LA FUERZA DE LA FUENTE (REACCIÓN ANÓMALA) ---
    # Iteramos desde el final de la cadena hacia el principio.
    for i in range(num_eslabones - 1, 0, -1):
        # Condición: El eslabón está en la pila Y se está moviendo hacia arriba.
        if posiciones[i, 1] < const.ALTURA_PILA_UMBRAL and velocidades[i, 1] > 0:
            
            # Calcular la magnitud de la velocidad al cuadrado
            v_squared = np.linalg.norm(velocidades[i])**2
            
            # Calcular la magnitud de la fuerza de la fuente
            magnitud_fuerza_fuente = const.DENSIDAD_LINEAL * v_squared
            
            # Aplicar la fuerza como un empuje puramente vertical
            fuerzas_netas[i] += np.array([0.0, magnitud_fuerza_fuente])
            
            # Esta fuerza solo actúa en un eslabón a la vez, así que salimos del bucle
            break

    return fuerzas_netas

def obtener_derivadas(t, estado_concatenado):
    """
    Función requerida por scipy.integrate.solve_ivp.
    Calcula dS/dt dado el estado actual S.
    
    Args:
        t (float): El tiempo actual de la simulación.
        estado_concatenado (np.ndarray): Vector 1D que contiene [posiciones, velocidades].
        
    Returns:
        np.ndarray: Vector 1D con las derivadas [velocidades, aceleraciones].
    """
    # 1. DESEMPAQUETAR EL ESTADO
    # El vector viene plano, necesitamos reconstruir la forma (N, 2)
    N = const.NUM_ESLABONES
    mitad = 2 * N
    
    # Extraemos y re-formamos
    posiciones_planas = estado_concatenado[:mitad]
    velocidades_planas = estado_concatenado[mitad:]
    
    posiciones = posiciones_planas.reshape((N, 2))
    velocidades = velocidades_planas.reshape((N, 2))
    
    # 2. CALCULAR FUERZAS
    fuerzas = calcular_fuerzas_netas(posiciones, velocidades)
    
    # 3. CALCULAR DERIVADAS
    # a) Derivada de la posición (dr/dt) es la velocidad
    d_posicion_dt = velocidades  
    
    # b) Derivada de la velocidad (dv/dt) es la aceleración (F/m)
    d_velocidad_dt = fuerzas / const.MASA_ESLABON 
    
    # 4. APLANAR Y CONCATENAR PARA SCIPY
    # Scipy espera un vector 1D plano de vuelta
    d_estado_dt = np.concatenate([
        d_posicion_dt.flatten(), # Primero las derivadas de posición (velocidades)
        d_velocidad_dt.flatten() # Luego las derivadas de velocidad (aceleraciones)
    ])
    
    return d_estado_dt