# -*- coding: utf-8 -*-
"""
Modulo: modelo.py
Describe la estructura y el estado del problema de seleccion de proyectos.
"""

class ProblemaProyectos:
    def __init__(self, m_alternativas, n_recursos, ne_relaciones, capacidad_B, beneficios, costos, matriz_A):
        """
        Constructor que mapea de forma exacta los conjuntos, parametros y 
        vectores de soporte descritos en el modelamiento teorico.
        """
        # Conjuntos y Dimensiones
        self.I = m_alternativas  # Numero total de alternativas de proyectos
        self.J = n_recursos      # Numero total de recursos disponibles
        self.ne = ne_relaciones  # Numero de relaciones proyecto-recurso
        
        # Parametros del Modelo
        self.B = capacidad_B       # Capacidad maxima de presupuesto
        self.P = beneficios        # Lista de beneficios indexada por i (0 a I-1)
        self.W = costos            # Lista de costos/pesos indexada por j (0 a J-1)
        self.A = matriz_A          # Matriz binaria a_ij de dimensiones I x J
        
    def calcular_costo_marginal(self, id_proyecto, vector_Y):
        """
        Calcula el costo marginal teorico de incorporar el proyecto i
        considerando los recursos compartidos que YA estan activados (Y_j = 1).
        """
        costo_marginal = 0
        for j in range(self.J):
            # Si el proyecto requiere el recurso y este aun no ha sido activado
            if self.A[id_proyecto][j] == 1 and vector_Y[j] == 0:
                costo_marginal += self.W[j]
        return costo_marginal

    def evaluar_solucion(self, vector_X):
        """
        Recibe un vector binario X de tamaño I. 
        Calcula el estado del vector de soporte Y, el costo total y el beneficio.
        Retorna: (es_factible, beneficio_total, costo_total, vector_Y)
        """
        # Inicializar vector de soporte Y en 0
        vector_Y = [0] * self.J
        
        # Restriccion de activacion: y_j = max_{i} (a_ij * x_i)
        for j in range(self.J):
            for i in range(self.I):
                if vector_X[i] == 1 and self.A[i][j] == 1:
                    vector_Y[j] = 1
                    break # Con que un proyecto lo active, es suficiente

        # Calcular FO y costos totales
        beneficio_total = sum(self.P[i] for i in range(self.I) if vector_X[i] == 1)
        costo_total = sum(self.W[j] for j in range(self.J) if vector_Y[j] == 1)
        
        # Restriccion de presupuesto: costo_total <= B
        es_factible = (costo_total <= self.B)
        
        return es_factible, beneficio_total, costo_total, vector_Y