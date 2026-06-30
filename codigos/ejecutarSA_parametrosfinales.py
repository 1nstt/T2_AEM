# -*- coding: utf-8 -*-
"""
Modulo: ejecutarSA_parametrosfinales.py
Ubicacion: codigos/ejecutarSA_parametrosfinales.py
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

directorio_actual = os.path.dirname(os.path.abspath(__file__))
if directorio_actual not in sys.path:
    sys.path.append(directorio_actual)

from cargar_instancia import cargar_instancia
from greedy_determinista import ejecutar_greedy_determinista
from greedy_estocastico import ejecutar_greedy_estocastico
from simulated_annealing import ejecutar_simulated_annealing

def leer_todas_semillas():
    ruta_semillas = os.path.abspath(os.path.join(directorio_actual, "..", "semillas.txt"))
    with open(ruta_semillas, "r") as f:
        return [int(linea.strip()) for linea in f.readlines() if linea.strip()][:10]

def correr_experimento_final():
    print("========================================================================")
    print("EJECUTANDO ESTUDIO FINAL Y GENERANDO MÉTRICAS + GRÁFICOS SOLICITADOS")
    print("========================================================================")
    
    semillas = leer_todas_semillas()
    T0, Tf, alpha, iter_nivel = 1000.0, 0.01, 0.98, 50
    
    instancias = ["easy.txt", "medium1.txt", "medium2.txt", "hard.txt"]
    ruta_salida = os.path.abspath(os.path.join(directorio_actual, "..", "resultados", "simulated_annealing"))
    os.makedirs(ruta_salida, exist_ok=True)
    
    reporte_lineas = [
        "=" * 110,
        "REPORTE OFICIAL DE MÉTRICAS FINALES DE SIMULATED ANNEALING (10 RÉPLICAS)",
        "Parámetros: T0 = 1000.0 | Tf = 0.01 | alpha = 0.98 | Iter por Nivel = 50",
        "=" * 110 + "\n"
    ]

    for archivo in instancias:
        nombre_base = archivo.replace(".txt", "")
        print(f" -> Procesando métricas para {archivo}...")
        problema = cargar_instancia(archivo)

        # -------------------------------------------------------------
        # 1. EJECUCIONES CON BASE DETERMINISTA (SA-Det)
        # -------------------------------------------------------------
        res_det_base = ejecutar_greedy_determinista(problema)
        sol_inicial_det = res_det_base["solucion_X"]
        
        det_beneficios = []
        det_tiempos = []
        det_iteraciones = []
        
        mejor_det_z = -1
        historial_iter_grafico_det = []
        historial_fo_grafico_det = []
        
        for sem in semillas:
            res = ejecutar_simulated_annealing(problema, sol_inicial_det, T0, Tf, alpha, iter_nivel, semilla=sem)
            det_beneficios.append(res["beneficio"])
            det_tiempos.append(res["tiempo"])
            det_iteraciones.append(res["evaluaciones"])
            
            if res["beneficio"] > mejor_det_z:
                mejor_det_z = res["beneficio"]
                historial_iter_grafico_det = res["historial_iteraciones"]
                historial_fo_grafico_det = res["historial_fo"]

        # -------------------------------------------------------------
        # 2. EJECUCIONES CON BASE ESTOCÁSTICA (SA-Est)
        # -------------------------------------------------------------
        est_beneficios = []
        est_tiempos = []
        est_iteraciones = []
        
        mejor_est_z = -1
        historial_iter_grafico_est = []
        historial_fo_grafico_est = []
        
        for sem in semillas:
            res_g = ejecutar_greedy_estocastico(problema, k=3, semilla=sem)
            res = ejecutar_simulated_annealing(problema, res_g["solucion_X"], T0, Tf, alpha, iter_nivel, semilla=sem)
            est_beneficios.append(res["beneficio"])
            est_tiempos.append(res["tiempo"])
            est_iteraciones.append(res["evaluaciones"])
            
            if res["beneficio"] > mejor_est_z:
                mejor_est_z = res["beneficio"]
                historial_iter_grafico_est = res["historial_iteraciones"]
                historial_fo_grafico_est = res["historial_fo"]

        # -------------------------------------------------------------
        # 3. GENERACIÓN DE LOS GRÁFICOS SOLICITADOS
        # -------------------------------------------------------------
        
        # --- GRÁFICO A: FO v/s Tiempo de Ejecución (Scatter Plot de las 10 corridas) ---
        plt.figure(figsize=(7, 4.5))
        plt.scatter(det_tiempos, det_beneficios, color="red", marker="o", s=60, alpha=0.7, label="SA-Determinista")
        plt.scatter(est_tiempos, est_beneficios, color="blue", marker="x", s=60, alpha=0.7, label="SA-Estocástico")
        plt.title(f"Función Objetivo (FO) v/s Tiempo de Ejecución\nInstancia: {nombre_base.upper()}", fontsize=11, fontweight="bold")
        plt.xlabel("Tiempo de Ejecución (segundos)", fontsize=10)
        plt.ylabel("Función Objetivo / Beneficio ($Z$)", fontsize=10)
        plt.grid(True, linestyle=":", alpha=0.6)
        plt.legend(loc="best")
        plt.tight_layout()
        plt.savefig(os.path.join(ruta_salida, f"{nombre_base}_FO_vs_tiempo.png"), dpi=130)
        plt.close()

        # --- GRÁFICO B: FO v/s Iteraciones (Curva del progreso de la mejor corrida) ---
        plt.figure(figsize=(7, 4.5))
        plt.plot(historial_iter_grafico_det, historial_fo_grafico_det, color="red", linewidth=2, label="Mejor SA-Determinista")
        plt.plot(historial_iter_grafico_est, historial_fo_grafico_est, color="blue", linewidth=2, label="Mejor SA-Estocástico")
        plt.title(f"Función Objetivo (FO) v/s Iteraciones\nInstancia: {nombre_base.upper()}", fontsize=11, fontweight="bold")
        plt.xlabel("Número de Iteraciones (Evaluaciones)", fontsize=10)
        plt.ylabel("Función Objetivo / Beneficio ($Z$)", fontsize=10)
        plt.grid(True, linestyle=":", alpha=0.6)
        plt.legend(loc="lower right")
        plt.tight_layout()
        plt.savefig(os.path.join(ruta_salida, f"{nombre_base}_FO_vs_iteraciones.png"), dpi=130)
        plt.close()

        # -------------------------------------------------------------
        # 4. VOLCADO DE MÉTRICAS EXPLICITAS AL TEXTO LOG
        # -------------------------------------------------------------
        reporte_lineas.append(f"==========================================================================================")
        reporte_lineas.append(f" INSTANCIA EVALUADA: {archivo.upper()}")
        reporte_lineas.append(f"==========================================================================================")
        reporte_lineas.append(f" ENFOQUE 1: BASE DETERMINISTA (SA-Det)")
        reporte_lineas.append(f"  - Mejor FO Encontrada   : {max(det_beneficios):.2f}")
        reporte_lineas.append(f"  - Peor FO Encontrada    : {min(det_beneficios):.2f}")
        reporte_lineas.append(f"  - Media de la FO        : {np.mean(det_beneficios):.2f}")
        reporte_lineas.append(f"  - Desviación Estándar   : {np.std(det_beneficios):.2f}")
        reporte_lineas.append(f"  - Tiempo Promedio Ejec. : {np.mean(det_tiempos):.6f} segundos")
        reporte_lineas.append(f"  - Iteraciones Totales   : {int(np.mean(det_iteraciones))} por corrida")
        reporte_lineas.append(f" -----------------------------------------------------------------------------------------")
        reporte_lineas.append(f" ENFOQUE 2: BASE ESTOCÁSTICA (SA-Est)")
        reporte_lineas.append(f"  - Mejor FO Encontrada   : {max(est_beneficios):.2f}")
        reporte_lineas.append(f"  - Peor FO Encontrada    : {min(est_beneficios):.2f}")
        reporte_lineas.append(f"  - Media de la FO        : {np.mean(est_beneficios):.2f}")
        reporte_lineas.append(f"  - Desviación Estándar   : {np.std(est_beneficios):.2f}")
        reporte_lineas.append(f"  - Tiempo Promedio Ejec. : {np.mean(est_tiempos):.6f} segundos")
        reporte_lineas.append(f"  - Iteraciones Totales   : {int(np.mean(est_iteraciones))} por corrida")
        reporte_lineas.append(f"==========================================================================================\n")

    # Escribir reporte estructurado final
    with open(os.path.join(ruta_salida, "evaluacion_final_sa.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(reporte_lineas))
        
    print("\n[PROCESO COMPLETADO COMPLETAMENTE]")
    print(" -> Archivo de métricas guardado en: resultados/simulated_annealing/evaluacion_final_sa.txt")
    print(" -> Gráficos exportados en formato .png a la misma carpeta.")

if __name__ == "__main__":
    correr_experimento_final()