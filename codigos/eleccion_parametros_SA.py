# -*- coding: utf-8 -*-
"""
Modulo: eleccion_parametros_SA.py
Ubicacion: codigos/eleccion_parametros_SA.py
Ejecuta la sintonizacion de parametros de SA para las 4 instancias en una sola corrida,
guardando los desgloses por instancia y un resumen global con las recomendaciones.
"""
import os
import numpy as np
from cargar_instancia import cargar_instancia
from greedy_determinista import ejecutar_greedy_determinista
from greedy_estocastico import ejecutar_greedy_estocastico
from simulated_annealing import ejecutar_simulated_annealing

def leer_semillas():
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_semillas = os.path.abspath(os.path.join(directorio_actual, "..", "semillas.txt"))
    with open(ruta_semillas, "r") as f:
        return [int(linea.strip()) for linea in f.readlines() if linea.strip()][:5]

def calibrar_instancia(instancia_archivo, semillas, ruta_destino):
    try:
        problema = cargar_instancia(instancia_archivo)
    except Exception as e:
        print(f"[ERROR] No se pudo cargar la instancia {instancia_archivo}: {e}")
        return None

    # Definición de las 6 configuraciones a evaluar
    configuraciones = {
        "Config_1": {"init": "EST", "T0": 1000.0, "Tf": 0.01, "alpha": 0.98, "iter": 50, "desc": "Estocastico Lento"},
        "Config_2": {"init": "EST", "T0": 500.0,  "Tf": 0.1,  "alpha": 0.90, "iter": 20, "desc": "Estocastico Rapido"},
        "Config_3": {"init": "EST", "T0": 100.0,  "Tf": 0.05, "alpha": 0.85, "iter": 100, "desc": "Estocastico Agresivo"},
        "Config_4": {"init": "DET", "T0": 1000.0, "Tf": 0.01, "alpha": 0.98, "iter": 50, "desc": "Determinista Lento"},
        "Config_5": {"init": "DET", "T0": 500.0,  "Tf": 0.1,  "alpha": 0.90, "iter": 20, "desc": "Determinista Rapido"},
        "Config_6": {"init": "DET", "T0": 250.0,  "Tf": 0.05, "alpha": 0.95, "iter": 30, "desc": "Determinista Moderado"},
    }

    # Obtener solución inicial del determinista una sola vez para esta instancia
    res_det_puro = ejecutar_greedy_determinista(problema)
    sol_inicial_det = res_det_puro["solucion_X"]

    resultados_instancia = {}
    lineas_detalladas = [
        "=" * 90,
        f"DESGLOSE DE CALIBRACIÓN COMPLETA - INSTANCIA: {instancia_archivo}",
        "=" * 90 + "\n"
    ]

    for c_name, params in configuraciones.items():
        lineas_detalladas.append(f"--- {c_name} ({params['desc']}) ---")
        lineas_detalladas.append(f" Parametros: T0={params['T0']}, Tf={params['Tf']}, alpha={params['alpha']}, Iter={params['iter']}")
        lineas_detalladas.append(f" Solución Inicial: {'Greedy Estocastico' if params['init'] == 'EST' else 'Greedy Determinista'}")
        
        beneficios = []
        tiempos = []
        
        for idx, semilla in enumerate(semillas, 1):
            if params["init"] == "EST":
                res_greedy = ejecutar_greedy_estocastico(problema, k=3, semilla=semilla)
                sol_inicial = res_greedy["solucion_X"]
            else:
                sol_inicial = sol_inicial_det
                
            res_sa = ejecutar_simulated_annealing(
                problema=problema,
                solucion_inicial=sol_inicial,
                T0=params["T0"],
                Tf=params["Tf"],
                alpha=params["alpha"],
                iter_por_nivel=params["iter"],
                semilla=semilla
            )
            beneficios.append(res_sa["beneficio"])
            tiempos.append(res_sa["tiempo"])
            
            lineas_detalladas.append(f"   Corrida {idx} (Semilla {semilla}): Z = {res_sa['beneficio']:.2f} | Tiempo = {res_sa['tiempo']:.5f}s")
        
        mejor_z = max(beneficios)
        promedio_z = np.mean(beneficios)
        std_z = np.std(beneficios)
        tiempo_prom = np.mean(tiempos)
        
        lineas_detalladas.append(f" -> RESUMEN: Mejor Z = {mejor_z:.2f} | Promedio Z = {promedio_z:.2f} | Desv. Std = {std_z:.2f}\n")
        
        resultados_instancia[c_name] = {
            "mejor": mejor_z,
            "promedio": promedio_z,
            "std": std_z,
            "tiempo": tiempo_prom,
            "params": params
        }

    # Guardar el archivo de texto individual detallado para esta dificultad
    nombre_base = instancia_archivo.replace(".txt", "")
    ruta_txt_instancia = os.path.join(ruta_destino, f"calibracion_{nombre_base}.txt")
    with open(ruta_txt_instancia, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas_detalladas))
        
    return resultados_instancia

def ejecutar_calibracion_global():
    # 1. Preparar entorno y cargar semillas fijas
    try:
        semillas = leer_semillas()
    except Exception as e:
        print(f"[ERROR] No se pudieron leer las semillas: {e}")
        return

    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_destino = os.path.abspath(os.path.join(directorio_actual, "..", "resultados", "eleccion_parametros"))
    os.makedirs(ruta_destino, exist_ok=True)

    instancias = ["easy.txt", "medium1.txt", "medium2.txt", "hard.txt"]
    tabla_maestra = {}

    print("=" * 70)
    print("INICIANDO CALIBRACIÓN GLOBAL DE PARÁMETROS PARA LAS 4 INSTANCIAS")
    print("=" * 70)

    # 2. Correr la calibración de forma secuencial para cada archivo
    for archivo in instancias:
        print(f" -> Evaluando configuraciones en {archivo}...")
        res_instancia = calibrar_instancia(archivo, semillas, ruta_destino)
        if res_instancia is not None:
            tabla_maestra[archivo] = res_instancia

    # 3. Construir el reporte consolidado global con los veredictos automáticos
    lineas_resumen = [
        "=" * 110,
        "REPORTE MAESTRO CONSOLIDADO: SELECCIÓN GLOBAL DE PARÁMETROS OPTIMOS DE SA",
        "=" * 110 + "\n",
        "Este archivo contiene la recomendacion automatica de la mejor configuracion encontrada para cada",
        "una de las instancias, basada estrictamente en el mayor beneficio obtenido (Mejor Z) en las pruebas.",
        "------------------------------------------------------------------------------------------------------\n"
    ]

    for archivo in instancias:
        if archivo in tabla_maestra:
            res_dict = tabla_maestra[archivo]
            # Encontrar cual de las 6 configuraciones obtuvo el mayor 'mejor Z' para esta instancia
            mejor_cfg = max(res_dict, key=lambda k: res_dict[k]["mejor"])
            ganador = res_dict[mejor_cfg]
            
            lineas_resumen.append(f"======================================================================================")
            lineas_resumen.append(f" VEREDICTO PARA LA INSTANCIA: {archivo.upper()}")
            lineas_resumen.append(f"======================================================================================")
            lineas_resumen.append(f" Configuracion Recomendada   : {mejor_cfg} ({ganador['params']['desc']})")
            lineas_resumen.append(f" Algoritmo Solucion Inicial  : {'Greedy Estocastico' if ganador['params']['init'] == 'EST' else 'Greedy Determinista'}")
            lineas_resumen.append(f" Parametros Seleccionados    : T0 = {ganador['params']['T0']:.1f}, Tf = {ganador['params']['Tf']:.2f}, alpha = {ganador['params']['alpha']:.2f}, Iter por Nivel = {ganador['params']['iter']}")
            lineas_resumen.append(f" Desempeño Estadistico       : Mejor Z = {ganador['mejor']:.2f} | Promedio Z = {ganador['promedio']:.2f} | Desv. Std = {ganador['std']:.2f}")
            lineas_resumen.append(f" Tabla de Desempeño Comparativo de la Instancia:")
            lineas_resumen.append(f"   {'Config':<10} | {'Sol. Inicial':<13} | {'Mejor Z':<10} | {'Promedio Z':<10} | {'Desv. Std':<9} | {'Tiempo Prom':<10}")
            lineas_resumen.append(f"   ---------------------------------------------------------------------------------")
            
            for c_name, datos in res_dict.items():
                init_str = "Estocastico" if datos["params"]["init"] == "EST" else "Determinista"
                lineas_resumen.append(
                    f"   {c_name:<10} | {init_str:<13} | {datos['mejor']:<10.2f} | {datos['promedio']:<10.2f} | {datos['std']:<9.2f} | {datos['tiempo']:.4f}s"
                )
            lineas_resumen.append("======================================================================================\n")

    texto_resumen_global = "\n".join(lineas_resumen)
    print(texto_resumen_global)

    # Guardar el gran archivo resumen maestro en el disco
    ruta_maestro = os.path.join(ruta_destino, "resumen_seleccion_global.txt")
    with open(ruta_maestro, "w", encoding="utf-8") as f:
        f.write(texto_resumen_global)

    print(f"[PROCESO FINALIZADO COMPLETAMENTE]")
    print(f" -> Desgloses por archivos  : resultados/eleccion_parametros/calibracion_[instancia].txt")
    print(f" -> Reporte maestro global : resultados/eleccion_parametros/resumen_seleccion_global.txt\n")

if __name__ == "__main__":
    ejecutar_calibracion_global()