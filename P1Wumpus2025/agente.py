'''
Agente Inteligente. Prática 1. RyRdC 2025

Código del alumno
'''

import random

class Agente:
    '''
    Constructor del agente. En el momento de su construcción, el agente recibe el número de filas y columnas que tiene el mundo Wumpus

    '''
    def __init__(self, maxF, maxC):
        self.nombre = "Nombre y Apellidos del Alumno" #Escribe aquí tu nombre y apellidos
        random.seed()
        #Base de hechos. Declaración de los datos que el agente necesite mantener para hacer su trabajo

    # Por compatibilidad. No se puede cambiar este método
    def comenzarJuego(self, maxF=0, maxC=0):
        return True

    
    def notificarPercepcion(self, pos, percepcion):
        #actualización de la base de hechos con la posición y la percepción del agente
        #conjunto de reglas que permiten la actualización de la base de hechos
        pass

    '''
    Método tomarDecision
    Devuelve una tupla con la acción: (N, S, E, O, D) y la dirección en caso de que la acción sea del tipo disparo. 
    '''
    def tomarDecision(self):
        accion = 'N'
        direccion = 'N'
        actionNumber = random.randint(1, 5)
        if actionNumber==0:
            accion = 'N'
        elif actionNumber==1:
            accion = 'S'
        elif actionNumber==2:
            accion = 'E'
        else:
            accion = 'O'
        #base de conocimiento: conjunto de reglas que permiten tomar una decisión sobre la acción a realizar
        return (accion, direccion)