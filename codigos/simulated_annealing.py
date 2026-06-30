# -*- coding: utf-8 -*-
"""
Modulo: simulated_annealing.py
Ubicacion: codigos/simulated_annealing.py
"""
import math
import random
import time

def generar_vecino(problema, solucion_actual):
    X_vecino = list(solucion_actual)
    idx = random.randint(0, problema.I - 1)
    X_vecino[idx] = 1 - X_vecino[idx]
    
    es_factible, beneficio, _, _ = problema.evaluar_solucion(X_vecino)
    if es_factible:
        return X_vecino, beneficio
    return None, None

def ejecutar_simulated_annealing(problema, solucion_inicial, T0, Tf, alpha, iter_por_nivel, semilla=None):
    if semilla is not None:
        random.seed(semilla)
        
    inicio_tiempo = time.time()
    _, beneficio_inicial, _, _ = problema.evaluar_solucion(solucion_inicial)
    
    X_actual = list(solucion_inicial)
    z_actual = beneficio_inicial
    X_mejor = list(solucion_inicial)
    z_mejor = beneficio_inicial
    
    T = T0
    evaluaciones = 0
    
    # Listas para guardar la evolución de FO v/s Iteraciones
    historial_iteraciones = [0]
    historial_fo = [z_mejor]
    
    while T > Tf:
        for _ in range(iter_por_nivel):
            evaluaciones += 1
            X_vecino, z_vecino = generar_vecino(problema, X_actual)
            
            if X_vecino is None:
                historial_iteraciones.append(evaluaciones)
                historial_fo.append(z_mejor)
                continue
            
            delta = z_vecino - z_actual
            
            if delta > 0:
                X_actual = list(X_vecino)
                z_actual = z_vecino
                if z_vecino > z_mejor:
                    X_mejor = list(X_vecino)
                    z_mejor = z_vecino
            else:
                probabilidad = math.exp(delta / T)
                if random.random() < probabilidad:
                    X_actual = list(X_vecino)
                    z_actual = z_vecino
            
            historial_iteraciones.append(evaluaciones)
            historial_fo.append(z_mejor)
                    
        T = T * alpha
        
    tiempo_ejecucion = time.time() - inicio_tiempo
    
    return {
        "solucion_X": X_mejor,
        "beneficio": z_mejor,
        "tiempo": tiempo_ejecucion,
        "evaluaciones": evaluaciones,
        "historial_iteraciones": historial_iteraciones,
        "historial_fo": historial_fo
    }