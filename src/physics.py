# src/physics.py
import numpy as np
from scipy.integrate import RK45
import constants as ct

class ChainSimulation:
    """
    Controlador principal de la simulación física.
    Maneja el estado del sistema (posiciones y velocidades) y la integración numérica.
    """

    def __init__(self):
        # El estado se almacena como un vector plano para SciPy: [x0, y0, ... xN, yN, vx0, vy0, ... vxN, vyN]
        # Tamaño total: 4 * N
        self.y = np.zeros(4 * ct.N)
        self.t = 0.0
        
        # Inicializar la geometría de la cadena (Pila en reposo)
        self._initialize_pile()
        
        # Configurar el integrador RK45 (Runge-Kutta-Fehlberg)
        # Usamos una tolerancia baja para priorizar velocidad sobre precisión extrema
        self.solver = RK45(self._derivatives, self.t, self.y, t_bound=100.0, max_step=ct.dt_min)

    def _initialize_pile(self):
        """
        Construye la cadena apilada en espiral dentro del vaso.
        Estado inicial: Velocidad cero.
        """
        r = np.zeros((ct.N, 2))
        
        for i in range(ct.N):
            # Generar una espiral densa para empaquetar la cadena
            angle = i * 0.5
            radius = 0.08 - (0.00015 * i)
            radius = max(radius, 0.01) # Radio mínimo
            
            # Centrar en el vaso
            cx = (ct.X_wall_left + ct.X_wall_inner) / 2.0
            
            # Altura incremental (apilamiento)
            cy = ct.H_table + ct.bead_radius + (i * ct.L_0 * 0.3)
            
            r[i] = [cx + radius * np.cos(angle), cy]
        
        # Empaquetar en el vector de estado plano
        # Primeros 2*N elementos: Posiciones
        # Últimos 2*N elementos: Velocidades (0)
        self.y[:2*ct.N] = r.flatten()
        self.y[2*ct.N:] = 0.0

    def throw_chain(self):
        """
        Simula el evento de lanzamiento ("The Toss").
        Aplica una velocidad inicial a los últimos eslabones para sacarlos del vaso.
        """
        # Desempaquetar velocidades
        v = self.y[2*ct.N:].reshape(ct.N, 2)
        
        # Seleccionar la punta de la cadena (últimos 30 eslabones)
        nodes_to_throw = 30
        for i in range(nodes_to_throw):
            idx = ct.N - 1 - i
            # Velocidad: Derecha (salir) y Arriba (saltar pared)
            v[idx] = [3.0, 4.5] 
            
        # Actualizar el estado interno del solver
        self.y[2*ct.N:] = v.flatten()
        self.solver.y = self.y.copy() # Forzar actualización en SciPy

    def step(self):
        """Avanza un paso en la simulación usando el integrador."""
        self.solver.step()
        self.t = self.solver.t
        self.y = self.solver.y
        return self.t

    def get_state(self):
        """Devuelve posiciones (Nx2) y velocidades (Nx2) desempaquetadas."""
        r = self.y[:2*ct.N].reshape(ct.N, 2)
        v = self.y[2*ct.N:].reshape(ct.N, 2)
        return r, v

    def _derivatives(self, t, y):
        """
        Función de derivadas para el integrador (dy/dt).
        Calcula F = ma para obtener aceleraciones.
        
        Args:
            t (float): Tiempo actual.
            y (array): Vector de estado plano.
            
        Returns:
            dydt (array): Derivadas [velocidades, aceleraciones].
        """
        # 1. Desempaquetar estado
        r = y[:2*ct.N].reshape(ct.N, 2)
        v = y[2*ct.N:].reshape(ct.N, 2)
        
        F = np.zeros((ct.N, 2))
        
        # --- FUERZAS EXTERNAS ---
        F[:, 1] -= ct.m * ct.g      # Gravedad
        F -= ct.gamma_air * v       # Fricción aire
        
        # --- FUERZAS INTERNAS (RESORTES) ---
        # Vectorización: Calculamos todos los enlaces simultáneamente
        delta = r[1:] - r[:-1]
        dist = np.linalg.norm(delta, axis=1)
        dist = np.maximum(dist, 1e-6) # Evitar div/0
        
        force_mag = ct.k_spring * (dist - ct.L_0)
        force_vec = (delta / dist[:, np.newaxis]) * force_mag[:, np.newaxis]
        
        # Aplicar a vecinos (3ra Ley de Newton)
        F[:-1] += force_vec
        F[1:]  -= force_vec
        
        # --- RIGIDEZ A LA FLEXIÓN (BENDING STIFFNESS) ---
        # Calcula la resistencia a doblarse usando 3 puntos vecinos
        vec_prev = r[:-2] - r[1:-1]
        vec_next = r[2:] - r[1:-1]
        vec_sum = vec_prev + vec_next
        mag_sum = np.linalg.norm(vec_sum, axis=1)
        
        valid_bend = mag_sum > 1e-7
        if np.any(valid_bend):
            # Magnitud proporcional a la curvatura
            bending_amount = (mag_sum[valid_bend] / 2.0) - ct.delta_offset
            f_stiff_mag = ct.k_stiff * np.maximum(0, bending_amount)
            f_stiff_dir = vec_sum[valid_bend] / mag_sum[valid_bend, np.newaxis]
            
            F_bending = f_stiff_mag[:, np.newaxis] * f_stiff_dir
            
            # Aplicar fuerzas: Centro vs Vecinos
            F[1:-1][valid_bend] += F_bending
            F[:-2][valid_bend] -= 0.5 * F_bending
            F[2:][valid_bend]  -= 0.5 * F_bending

        # --- COLISIONES CON EL ENTORNO ---
        self._apply_collisions(r, v, F)
        
        # --- RESULTADO ---
        a = F / ct.m
        
        # Retornar vector plano [velocidad, aceleración]
        return np.concatenate((v.flatten(), a.flatten()))

    def _apply_collisions(self, r, v, F):
        """Calcula y aplica fuerzas de penalización por colisión."""
        
        # A) SUELO DEL LABORATORIO (y=0)
        under_floor = r[:, 1] < ct.bead_radius
        if np.any(under_floor):
            pen = ct.bead_radius - r[under_floor, 1]
            F[under_floor, 1] += ct.k_ground * pen - ct.gamma_ground * v[under_floor, 1]
            F[under_floor, 0] -= ct.gamma_ground * v[under_floor, 0] # Fricción tangencial

        # B) SUELO DEL VASO
        in_beaker_x = (r[:, 0] > ct.X_wall_left + ct.bead_radius) & \
                      (r[:, 0] < ct.X_wall_inner - ct.bead_radius)
        hit_table = in_beaker_x & \
                    (r[:, 1] < ct.H_table + ct.bead_radius) & \
                    (r[:, 1] > ct.H_table - 0.2)
        
        if np.any(hit_table):
            pen = (ct.H_table + ct.bead_radius) - r[hit_table, 1]
            F[hit_table, 1] += ct.k_ground * pen - ct.gamma_ground * v[hit_table, 1]
            F[hit_table, 0] -= 2.0 * v[hit_table, 0] # Fricción alta en la pila

        # C) PARED IZQUIERDA
        hit_left = (r[:, 0] < ct.X_wall_left + ct.bead_radius) & \
                   (r[:, 1] > ct.H_table) & (r[:, 1] < ct.H_vaso_top)
        if np.any(hit_left):
            pen = (ct.X_wall_left + ct.bead_radius) - r[hit_left, 0]
            F[hit_left, 0] += ct.k_ground * pen - ct.gamma_ground * v[hit_left, 0]

        # D) PARED DERECHA (INTERNA)
        hit_inner = (r[:, 0] > ct.X_wall_inner - ct.bead_radius) & \
                    (r[:, 0] < ct.rim_center[0]) & \
                    (r[:, 1] > ct.H_table) & (r[:, 1] < ct.rim_center[1])
        if np.any(hit_inner):
            pen = r[hit_inner, 0] - (ct.X_wall_inner - ct.bead_radius)
            F[hit_inner, 0] -= ct.k_ground * pen + ct.gamma_ground * v[hit_inner, 0]

        # E) BORDE REDONDEADO (RIM)
        vec_to_center = r - ct.rim_center
        dist_to_center = np.linalg.norm(vec_to_center, axis=1)
        collision_dist = ct.rim_radius + ct.bead_radius
        
        hit_rim = dist_to_center < collision_dist
        if np.any(hit_rim):
            normal = vec_to_center[hit_rim] / dist_to_center[hit_rim, np.newaxis]
            pen = collision_dist - dist_to_center[hit_rim]
            
            elastic = normal * ct.k_ground * pen[:, np.newaxis]
            F[hit_rim] += elastic
            F[hit_rim] -= ct.gamma_ground * v[hit_rim]