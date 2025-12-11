# src/visualization.py
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
import constants as ct
from physics import ChainSimulation

"""
SCRIPT DE VISUALIZACIÓN
-----------------------
Ejecuta la simulación paso a paso y renderiza los resultados en un GIF.
"""

# 1. Instanciar la simulación
sim = ChainSimulation()

# 2. Configuración de la Escena (Matplotlib)
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(-0.5, 1.5)
ax.set_ylim(-0.1, 3.0)
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
ax.set_title("Simulación Efecto Mould (Chain Fountain) - Integración RK45")
ax.set_xlabel("Posición X [m]")
ax.set_ylabel("Posición Y [m]")

# --- DIBUJO DEL ENTORNO ---
# Paredes del vaso
ax.plot([ct.X_wall_left, ct.X_wall_left], [ct.H_table, ct.H_vaso_top], 'k-', lw=3)
ax.plot([ct.X_wall_left, ct.X_wall_inner], [ct.H_table, ct.H_table], 'k-', lw=3)
ax.plot([ct.X_wall_inner, ct.X_wall_inner], [ct.H_table, ct.rim_center[1]], 'k-', lw=3)

# Borde redondeado (Visual)
rim_circle = plt.Circle(ct.rim_center, ct.rim_radius, color='gray', alpha=0.3)
ax.add_patch(rim_circle)
theta = np.linspace(0, 2*np.pi, 100)
ax.plot(ct.rim_center[0] + ct.rim_radius*np.cos(theta), 
        ct.rim_center[1] + ct.rim_radius*np.sin(theta), 'k-', lw=1)

# Suelo
ax.axhline(0, color='brown', lw=2, label='Suelo')

# --- OBJETO CADENA ---
# Usamos marcadores pequeños y líneas finas para ver los eslabones individuales
line, = ax.plot([], [], 'o-', lw=0.5, markersize=3, 
                color='tab:blue', markeredgecolor='black', markeredgewidth=0.2,
                label='Cadena')
time_text = ax.text(0.05, 0.95, '', transform=ax.transAxes, 
                    bbox=dict(facecolor='white', alpha=0.8))

# 3. Bucle de Animación
def update(frame):
    # Definimos cuántos segundos de física simular por cada cuadro de video
    # dt_visual = 0.03s (aprox 30 FPS)
    target_time = sim.t + 0.03
    
    # EVENTO: Lanzamiento de la cadena en el segundo 5
    if 0.90 < sim.t < 0.95 and not hasattr(sim, 'tossed'):
        print(f"[{sim.t:.2f}s] >>> LANZAMIENTO DE LA CADENA <<<")
        sim.throw_chain()
        sim.tossed = True
    
    # Avanzar el integrador hasta alcanzar el tiempo del cuadro
    while sim.t < target_time:
        sim.step()
    
    # Obtener estado para graficar
    r, _ = sim.get_state()
    
    # Actualizar gráficos
    line.set_data(r[:, 0], r[:, 1])
    time_text.set_text(f'Tiempo Simulado: {sim.t:.2f}s')
    
    # Log de progreso en consola
    if frame % 20 == 0:
        print(f"Renderizando Frame {frame}... (t={sim.t:.2f}s)")
        
    return line, time_text

# 4. Ejecución
print("Iniciando simulación con SciPy RK45...")
# Generamos 300 cuadros (aprox 10 segundos de video)
ani = FuncAnimation(fig, update, frames=600, interval=30, blit=True)

output_file = 'efecto_mould.gif'
ani.save(output_file, writer='pillow', fps=30)
print(f"¡Simulación completada! Guardada en {output_file}")