# -*- coding: utf-8 -*-
"""
Modulo: comparacion_greedys.py
Ubicacion: codigos/comparacion_greedys.py
Ejecuta los experimentos de los algoritmos Greedy para las 4 instancias,
imprime los resultados en consola y los guarda de forma ordenada en la 
subcarpeta 'resultados/comparacion_greedys/'.
"""
import os
import numpy as np
from cargar_instancia import cargar_instancia
from greedy_determinista import ejecutar_greedy_determinista
from greedy_estocastico import ejecutar_greedy_estocastico

def obtener_o_crear_semillas():
    """
    creo las semillas y las guardo en un archivo 'semillas.txt' en la raiz del proyecto.
    """
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_semillas = os.path.abspath(os.path.join(directorio_actual, "..", "semillas.txt"))
    
    if not os.path.exists(ruta_semillas):
        print(f"[INFO] No se encontro 'semillas.txt'. Creando uno en la raíz con 10 semillas...")
        semillas_defecto = list(range(1, 11))
        with open(ruta_semillas, "w", encoding="utf-8") as f:
            for s in semillas_defecto:
                f.write(f"{s}\n")
        return semillas_defecto
    
    # Si ya existe, las leemos línea por línea
    with open(ruta_semillas, "r", encoding="utf-8") as f:
        semillas = [int(linea.strip()) for linea in f.readlines() if linea.strip()]
        
    if len(semillas) < 10:
        raise ValueError("[ERROR] El archivo 'semillas.txt' debe contener al menos 10 semillas.")
        
    return semillas[:10]

def ejecutar_y_retornar_metricas(nombre_instancia, semillas):
    print("-" * 60)
    print(f"Procesando: {nombre_instancia}")
    print("-" * 60)
    
    try:
        problema = cargar_instancia(nombre_instancia)
    except Exception as e:
        print(f"[ERROR] No se pudo cargar la instancia {nombre_instancia}: {e}\n")
        return None

    # 1. Ejecutar Greedy Determinista (3 veces por consistencia)
    resultados_det = [ejecutar_greedy_determinista(problema) for _ in range(3)]
    beneficios_det = [r['beneficio'] for r in resultados_det]
    tiempos_det = [r['tiempo'] for r in resultados_det]
    es_consistente = all(b == beneficios_det[0] for b in beneficios_det)

    # 2. Ejecutar Greedy Estocástico (10 veces utilizando las semillas de la raíz)
    resultados_est = []
    for semilla in semillas:
        res = ejecutar_greedy_estocastico(problema, k=3, semilla=semilla)
        resultados_est.append(res)

    beneficios_est = [r['beneficio'] for r in resultados_est]
    tiempos_est = [r['tiempo'] for r in resultados_est]
    
    # Calcular estadísticas específicas solicitadas por la rúbrica
    mejor_est = max(beneficios_est)
    peor_est = min(beneficios_est)
    promedio_est = np.mean(beneficios_est)
    std_est = np.std(beneficios_est)
    tiempo_prom_est = np.mean(tiempos_est)
    tiempo_prom_det = np.mean(tiempos_det)

    # 3. Construir el reporte de texto detallado para la instancia individual
    lineas = [
        "=" * 70,
        f"REPORTE EXPERIMENTAL GREEDY - INSTANCIA: {nombre_instancia}",
        "=" * 70 + "\n",
        "----------------------------------------------------------------------",
        "1. RESULTADOS DETALLADOS: GREEDY DETERMINISTA (3 Ejecuciones)",
        "----------------------------------------------------------------------"
    ]
    for idx, r in enumerate(resultados_det, 1):
        lineas.append(f" Ejecución {idx}: Beneficio = {r['beneficio']:.2f} | Costo = {r['costo']:.2f} | Tiempo = {r['tiempo']:.6f}s")
    lineas.append(f" -> ¿Resultados consistentes e idénticos?: {'SÍ' if es_consistente else 'NO'}\n")

    lineas.append("----------------------------------------------------------------------")
    lineas.append("2. RESULTADOS DETALLADOS: GREEDY ESTOCÁSTICO (10 Ejecuciones)")
    lineas.append("----------------------------------------------------------------------")
    for idx, (semilla, r) in enumerate(zip(semillas, resultados_est), 1):
        lineas.append(f" Ejecución {idx:02d} (Semilla {semilla:02d}): Beneficio = {r['beneficio']:.2f} | Costo = {r['costo']:.2f} | Tiempo = {r['tiempo']:.6f}s")
    
    lineas.append("\n----------------------------------------------------------------------")
    lineas.append("3. RESUMEN ESTADÍSTICO DE LA INSTANCIA")
    lineas.append("----------------------------------------------------------------------")
    lineas.append(f" Métrica                      | Greedy Det.        | Greedy Estocástico")
    lineas.append(f" --------------------------------------------------------------------")
    lineas.append(f" Mejor Beneficio Encontrado   | {beneficios_det[0]:<18.2f} | {mejor_est:<18.2f}")
    lineas.append(f" Peor Beneficio Encontrado    | {beneficios_det[0]:<18.2f} | {peor_est:<18.2f}")
    lineas.append(f" Promedio Beneficio (Z)       | {beneficios_det[0]:<18.2f} | {promedio_est:<18.2f}")
    lineas.append(f" Desviación Estándar (std)    | {0.0:<18.2f} | {std_est:<18.2f}")
    lineas.append(f" Tiempo Promedio Ejecución    | {tiempo_prom_det:<17.6f}s | {tiempo_prom_est:<17.6f}s")
    lineas.append("=" * 70 + "\n")

    # Retornamos el reporte formateado y el diccionario compacto de datos
    return "\n".join(lineas), {
        "det_z": beneficios_det[0], "det_t": tiempo_prom_det,
        "est_mejor": mejor_est, "est_peor": peor_est, "est_prom": promedio_est, "est_std": std_est, "est_t": tiempo_prom_est
    }

def generar_reporte_maestro():
    # Obtener o crear las semillas de forma centralizada
    try:
        semillas = obtener_o_crear_semillas()
    except Exception as e:
        print(e)
        return

    # Estructurar directorio de salida: resultados/comparacion_greedys/
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_destino = os.path.abspath(os.path.join(directorio_actual, "..", "resultados", "comparacion_greedys"))
    os.makedirs(ruta_destino, exist_ok=True)

    instancias = {
        "easy.txt": "easy",
        "medium1.txt": "medium1",
        "medium2.txt": "medium2",
        "hard.txt": "hard"
    }

    datos_globales = {}

    print("=" * 60)
    print("INICIANDO PROCESAMIENTO MASIVO DE ALGORITMOS GREEDY")
    print("=" * 60)

    # 1. Correr experimentos y guardar los 4 reportes individuales ordenados
    for archivo, nombre_base in instancias.items():
        reporte_txt, resumen_datos = ejecutar_y_retornar_metricas(archivo, semillas)
        if resumen_datos is not None:
            datos_globales[nombre_base] = resumen_datos
            
            ruta_archivo = os.path.join(ruta_destino, f"ejecucion_{nombre_base}.txt")
            with open(ruta_archivo, "w", encoding="utf-8") as f:
                f.write(reporte_txt)

    # 2. Construir la Tabla Comparativa Global Completa (Incluye Est. Peor)
    lineas_globales = [
        "=" * 115,
        "REPORTE CONSOLIDADO MAESTRO: TABLA COMPARATIVA GENERAL DE ALGORITMOS GREEDY",
        "=" * 115 + "\n",
        f" {'Instancia':<12} | {'Greedy Det. (Z)':<17} | {'Est. Peor':<15} | {'Est. Mejor':<15} | {'Est. Promedio':<15} | {'Desv. Std (std)':<15}",
        "-" * 115
    ]
    
    for nombre_base in ["easy", "medium1", "medium2", "hard"]:
        if nombre_base in datos_globales:
            d = datos_globales[nombre_base]
            lineas_globales.append(
                f" {nombre_base:<12} | {d['det_z']:<17.2f} | {d['est_peor']:<15.2f} | {d['est_mejor']:<15.2f} | {d['est_prom']:<15.2f} | {d['est_std']:<15.2f}"
            )
            
    lineas_globales.append("-" * 115)
    lineas_globales.append("\n TABLA DE TIEMPOS PROMEDIO DE EJECUCIÓN")
    lineas_globales.append("-" * 115)
    lineas_globales.append(f" {'Instancia':<12} | {'Tiempo Promedio Greedy Det.':<35} | {'Tiempo Promedio Greedy Est.':<35}")
    lineas_globales.append("-" * 115)
    
    for nombre_base in ["easy", "medium1", "medium2", "hard"]:
        if nombre_base in datos_globales:
            d = datos_globales[nombre_base]
            lineas_globales.append(
                f" {nombre_base:<12} | {d['det_t']:<34.6f}s | {d['est_t']:<34.6f}s"
            )
    lineas_globales.append("=" * 115 + "\n")

    texto_maestro = "\n".join(lineas_globales)
    
    # Imprimir resumen de cierre en consola
    print("\n" + texto_maestro)
    
    # Guardar archivo maestro consolidado en la misma subcarpeta
    ruta_comparacion = os.path.join(ruta_destino, "comparacion.txt")
    with open(ruta_comparacion, "w", encoding="utf-8") as f:
        f.write(texto_maestro)
        
    print(f"[PROCESO COMPLETADO]")
    print(f" -> Semillas cargadas desde:  semillas.txt")
    print(f" -> Archivo maestro generado: resultados/comparacion_greedys/comparacion.txt\n")

if __name__ == "__main__":
    generar_reporte_maestro()