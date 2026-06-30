# -*- coding: utf-8 -*-
import time
from modelo import ProblemaProyectos

def ejecutar_greedy_determinista(problema):
    """
    Ejecuta el algoritmo Greedy Determinista utilizando el beneficio puro
    como criterio de ordenamiento y evaluando costos marginales.
    """
    inicio_tiempo = time.time()
    
    # 1. Ordenar los indices de los proyectos de mayor a menor beneficio
    orden_proyectos = sorted(range(problema.I), key=lambda i: problema.P[i], reverse=True)
    
    # 2. Inicializar vectores de solucion y soporte
    X = [0] * problema.I
    Y = [0] * problema.J
    costo_acumulado = 0
    beneficio_acumulado = 0
    
    # 3. Recorrer de forma secuencial y determinista
    for i in orden_proyectos:
        # Calcular el costo marginal usando el metodo de la clase modelo
        costo_marginal = problema.calcular_costo_marginal(i, Y)
        
        # Verificar si cumple con la restriccion de presupuesto
        if costo_acumulado + costo_marginal <= problema.B:
            X[i] = 1
            costo_acumulado += costo_marginal
            beneficio_acumulado += problema.P[i]
            
            # Activar los recursos asociados en el vector de soporte
            for j in range(problema.J):
                if problema.A[i][j] == 1:
                    Y[j] = 1
                    
    tiempo_ejecucion = time.time() - inicio_tiempo
    
    return {
        "solucion_X": X,
        "soporte_Y": Y,
        "beneficio": beneficio_acumulado,
        "costo": costo_acumulado,
        "tiempo": tiempo_ejecucion
    }