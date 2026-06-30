# -*- coding: utf-8 -*-
"""
Modulo: greedy_estocastico.py
Ubicacion: codigos/greedy_estocastico.py
Version Optimizada para ejecuciones masivas en sintonizacion de parametros.
"""
import random
import time
from modelo import ProblemaProyectos

def ejecutar_greedy_estocastico(problema: ProblemaProyectos, k=3, semilla=None):
    """
    Ejecuta el algoritmo Greedy Estocastico de forma eficiente, precomputando 
    las listas de criterios para evitar cuellos de botella en ejecuciones masivas.
    """
    if semilla is not None:
        random.seed(semilla)
        
    inicio_tiempo = time.time()
    
    X = [0] * problema.I
    Y = [0] * problema.J
    costo_acumulado = 0
    beneficio_acumulado = 0
    
    # 1. Calcular costos marginales iniciales
    costos_marginales = {}
    for i in range(problema.I):
        costos_marginales[i] = problema.calcular_costo_marginal(i, Y)
        
    # 2. Precomputar las 4 listas ordenadas UNA SOLA VEZ al principio
    lista_beneficio = sorted(range(problema.I), key=lambda i: problema.P[i], reverse=True)
    lista_costo     = sorted(range(problema.I), key=lambda i: costos_marginales[i])
    lista_ratio     = sorted(range(problema.I), key=lambda i: problema.P[i] / (costos_marginales[i] + 1e-9), reverse=True)
    lista_aleatoria = random.sample(range(problema.I), problema.I)
    
    listas = [lista_beneficio, lista_costo, lista_ratio, lista_aleatoria]
    proyectos_seleccionados = set()

    # 3. Bucle constructivo veloz
    while len(proyectos_seleccionados) < problema.I:
        # Seleccionar una de las 4 filosofias de ordenamiento al azar
        lista_elegida = random.choice(listas)
        
        # Filtrar candidatos que no hayan sido elegidos y que sean factibles con su costo marginal actual
        candidatos_factibles = []
        for i in lista_elegida:
            if i not in proyectos_seleccionados:
                cm_actual = problema.calcular_costo_marginal(i, Y)
                if costo_acumulado + cm_actual <= problema.B:
                    candidatos_factibles.append((i, cm_actual))
                else:
                    # Si ya no cabe con su costo marginal, lo marcamos para no ciclar infinitamente
                    proyectos_seleccionados.add(i)
            if len(candidatos_factibles) >= k:
                break # Solo necesitamos los primeros k para la RCL, no toda la lista
                
        # Si no se encontraron candidatos factibles en esta busqueda, revisamos si queda algo valido en general
        if not candidatos_factibles:
            # Validacion rapida de parada global
            hay_algun_factible = False
            for i in range(problema.I):
                if i not in proyectos_seleccionados:
                    if costo_acumulado + problema.calcular_costo_marginal(i, Y) <= problema.B:
                        hay_algun_factible = True
                        break
                    else:
                        proyectos_seleccionados.add(i)
            if not hay_algun_factible:
                break
            continue

        # 4. Conformar la Lista Restringida de Candidatos (RCL) y elegir al azar
        i_seleccionado, cm_seleccionado = random.choice(candidatos_factibles)
        
        # 5. Registrar seleccion y activar vectores de soporte
        X[i_seleccionado] = 1
        costo_acumulado += cm_seleccionado
        beneficio_acumulado += problema.P[i_seleccionado]
        
        for j in range(problema.J):
            if problema.A[i_seleccionado][j] == 1:
                Y[j] = 1
                
        proyectos_seleccionados.add(i_seleccionado)
        
    tiempo_ejecucion = time.time() - inicio_tiempo
    
    return {
        "solucion_X": X,
        "soporte_Y": Y,
        "beneficio": beneficio_acumulado,
        "costo": costo_acumulado,
        "tiempo": tiempo_ejecucion
    }