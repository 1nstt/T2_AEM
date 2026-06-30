# -*- coding: utf-8 -*-
"""
Funcion encargada del parseo subiendo un nivel hacia la carpeta 'instancias/'.
"""
import os
from modelo import ProblemaProyectos

def cargar_instancia(nombre_archivo):
    """
    Lee un caso de prueba desde el directorio '../instancias/' y construye
    un objeto de la clase ProblemaProyectos.
    """
    # Determinar la ruta absoluta de la carpeta 'codigos' donde esta este script
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    
    # Subir un nivel e ingresar a la carpeta 'instancias'
    ruta_completa = os.path.abspath(os.path.join(directorio_actual, "..", "instancias", nombre_archivo))
    
    if not os.path.exists(ruta_completa):
        raise FileNotFoundError(f"El archivo '{nombre_archivo}' no existe en la ruta calculada: {ruta_completa}")
        
    with open(ruta_completa, "r") as f:
        lineas = [l.strip() for l in f.readlines() if l.strip() and not l.startswith("#")]
        
    # Linea 1: m, n, ne, B
    meta_datos = lineas[0].split()
    m = int(meta_datos[0])
    n = int(meta_datos[1])
    ne = int(meta_datos[2])
    B = float(meta_datos[3])
    
    # Linea 2: Beneficios de cada alternativa i
    beneficios = [float(val) for val in lineas[1].split()]
    
    # Linea 3: Peso/Costo de cada recurso j
    costos = [float(val) for val in lineas[2].split()]
    
    # Inicializar matriz binaria A con dimensiones (m x n)
    matriz_A = [[0] * n for _ in range(m)]
    
    # Siguientes 'ne' lineas: Relacion Alternativa_i Recurso_j (Restamos 1 por indexacion 0 de Python)
    for k in range(3, 3 + ne):
        relacion = lineas[k].split()
        idx_proyecto = int(relacion[0]) - 1
        idx_recurso = int(relacion[1]) - 1
        
        matriz_A[idx_proyecto][idx_recurso] = 1
        
    # Construir objeto mapeado
    problema = ProblemaProyectos(m, n, ne, B, beneficios, costos, matriz_A)
    
    # Mostrar mensaje de exito en consola
    print("==========================================================")
    print(f"[EXITO] Instancia '{nombre_archivo}' cargada correctamente.")
    print("==========================================================")
    print(f" -> Alternativas (Proyectos): {problema.I}")
    print(f" -> Recursos Totales:        {problema.J}")
    print(f" -> Relaciones mapeadas:     {problema.ne}")
    print(f" -> Presupuesto Maximo (B):  {problema.B}")
    print("==========================================================\n")
    
    return problema

# --- EJEMPLO DE USO RAPIDO ---
if __name__ == "__main__":
    try:
        # Busca automáticamente en la carpeta de al lado de forma segura
        prob_easy = cargar_instancia("easy.txt")
    except Exception as e:
        print(f"[ERROR] Ocurrio un problema al cargar: {e}")