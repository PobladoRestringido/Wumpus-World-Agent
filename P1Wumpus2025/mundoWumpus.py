"""
' Practica 1 RyRdC 2025
' Mundo Wumpus
'
' Creado por Diego Viejo el 16/09/2025
' Version: 0.2
'
"""

import sys
from tableroWumpus import *
from jugadorHumano import *
from agente import *
from random import seed
from time import perf_counter

TOTAL_FILAS = 4
TOTAL_COLUMNAS = 4

DIRECCIONES = {
    "n": "Norte",
    "N": "Norte",
    "s": "Sur",
    "S": "Sur",
    "e": "Este",
    "E": "Este",
    "o": "Oeste",
    "O": "Oeste",
}
ACCIONES = {
    "n": "Norte",
    "N": "Norte",
    "s": "Sur",
    "S": "Sur",
    "e": "Este",
    "E": "Este",
    "o": "Oeste",
    "O": "Oeste",
    "d": "Disparar",
    "D": "Disparar",
}


class mundoWumpus:

    def __init__(self, numF, numC, diff, human, it) -> None:
        self.miTablero = TableroWumpus(numF, numC, diff)
        self.tieneFlecha = True
        self.disparaFlecha = False
        self.dirFlecha = 0
        self.maxFilas = numF
        self.maxCols = numC
        self.posActual = self.miTablero.getPosInicial()
        self.interactivo = it
        self.esHumano = human
        if human:
            self.jugador = jugadorHumano()
        else:
            print("Cueva ", self.posActual, " de Mundo Wumpus")
            self.jugador = Agente(numF, numC)

        timestap = perf_counter()
        self.seed = timestap
        seed(timestap)

    def iniciarJuego(self):
        estaVivo = self.jugador.comenzarJuego(self.maxFilas, self.maxCols)

        while estaVivo:
            estadoJuego = self.miTablero.getEstado(self.posActual)
            estadoJuego.append(False)  # añadimos la percepción del oído

            # comprobamos si la última acción fue disparar una flecha
            if self.disparaFlecha:
                self.disparaFlecha = False
                estadoJuego[5] = self.miTablero.dispararFlecha(
                    self.posActual, self.dirFlecha
                )

            percepcion = estadoJuego[2:]
            self.jugador.notificarPercepcion(self.posActual, percepcion)

            # comprobamos las condiciones de finalización del juego
            if estadoJuego[0]:
                estaVivo = False
                print(
                    "El hedor de esta cueva satura el resto de tus sentidos. Notas que algo se mueve entre las sombras..."
                )
                print(
                    "El Wumpus se abalanza sobre tí y mueres en cuestión de segundos. Casi puedes considerarte una persona afortunada, podría haber sido mucho peor..."
                )
            elif estadoJuego[1]:
                estaVivo = False
                print("Apenas hay luz en esta cueva, así que te mueves a tientas")
                print("Pero no puedes evitar resbalar y caer por un agujero al vacío")
                print(
                    "Al caer, te rompes varios huesos que te provocan heridas por las que notas como pierdes sangre"
                )
                print(
                    "El dolor es agónico. No tienes cobertura y tus gritos no los oye nadie..."
                )
                print(
                    "Tu muerte es lenta y agónica. ¡Quizá hubiese sido mejor tropezar con el Wumpus!"
                )
            elif estadoJuego[4]:
                estaVivo = False
                print("Apenas hay luz en esta cueva, así que te mueves a tientas")
                print(
                    "De repente, ves algo brillar entre las rocas. No puedes creerlo, pero, ¡has encontrado el tesoro!"
                )
                print(
                    "Guardas todo el oro en tu mochila y sales de Mundo Wumpus siguiendo el camino inverso que te ha llevado hasta aquí"
                )
                print("¡Enhorabuena! ¡Disfruta de tus riquezas!")

            accionInvalida = estaVivo

            while accionInvalida:

                (accion, direccion) = self.jugador.tomarDecision()

                if not self.esHumano:
                    print("Acción escogida: ", ACCIONES[accion])
                    if self.interactivo:
                        desechable = input("Pulsa intro para continuar")

                if accion == "d" or accion == "D":
                    if self.tieneFlecha:
                        self.tieneFlecha = False
                        if direccion == "n" or direccion == "N":
                            print("Disparas una flecha en dirección NORTE")
                            self.dirFlecha = 0
                        elif direccion == "s" or direccion == "S":
                            print("Disparas una flecha en dirección SUR")
                            self.dirFlecha = 1
                        elif direccion == "e" or direccion == "E":
                            print("Disparas una flecha en dirección ESTE")
                            self.dirFlecha = 2
                        elif direccion == "o" or direccion == "O":
                            print("Disparas una flecha en dirección OESTE")
                            self.dirFlecha = 3
                        else:
                            print(
                                "Dirección inválida. Acción de disparo de flecha invalidada"
                            )
                            self.dirFlecha = -1
                        if self.dirFlecha != -1:
                            self.disparaFlecha = True
                            accionInvalida = False
                            self.tieneFlecha = True
                    else:
                        print(
                            "[mundoWumpus] ERROR: No te quedan flechas, no puedes realizar esta acción"
                        )
                else:
                    (fila, col) = self.posActual
                    accionInvalida = False
                    if accion == "n" or accion == "N":
                        fila += 1
                    elif accion == "s" or accion == "S":
                        fila -= 1
                    elif accion == "e" or accion == "E":
                        col += 1
                    elif accion == "o" or accion == "O":
                        col -= 1
                    else:
                        accionInvalida = True
                        print(
                            "[mundoWumpus] ERROR: No se reconoce esta accion (N-S-E-O-D): ",
                            accion,
                        )
                    # comprobamos límites del tablero y actualizamos la posición
                    if fila < 0:
                        fila = 0
                    if fila == self.maxFilas:
                        fila = self.maxFilas - 1
                    if col < 0:
                        col = 0
                    if col == self.maxCols:
                        col = self.maxCols - 1
                    self.posActual = (fila, col)
            # fin while accion
        # fin while juego
        print("Bye bye")
        self.miTablero.mostrarTablero()

    # fin método iniciarJuego


# fin clase MundoWumpus


"""
    Uso: $pyton3 mundoWumpus [-human] [-nF f] [-nC c] [-dif d] [-it]
    -human: juega el jugador humano. Si no se especifica, juega el agente inteligente del alumno
    -nF f: Número de filas del tablero
    -nC f: Número de columnas del tablero
    -dif f: dificultad de juego. Afecta al número de agujeros que se generan en el tablero. Debe ser un valor entre 0 y 10
    -it: Cada iteración del bucle requerirá de la interacción del usuario

    ejmplo de uso: panel 5x10 con dificultad 0.2 y jugador humano
        $ python3 mundoWumpus.py -human -nF 5 -nC 10

"""


def main() -> int:
    numFilas = TOTAL_FILAS
    numCols = TOTAL_COLUMNAS
    diff = 2
    it = False
    # Parsing main arguments
    arguments = sys.argv[1:]
    argN = len(arguments)
    juegaHumano = "-human" in arguments
    if "-nF" in arguments:
        pos = arguments.index("-nF") + 1
        if pos < argN:
            numFilas = int(arguments[pos])
    if "-nC" in arguments:
        pos = arguments.index("-nC") + 1
        if pos < argN:
            numCols = int(arguments[pos])
    if "-dif" in arguments:
        pos = arguments.index("-dif") + 1
        if pos < argN:
            diff = int(arguments[pos])
    if "-it" in arguments:
        it = True

    print("Resultado del parsing de argumentos: ")
    if juegaHumano:
        print("El jugador es humano")
    else:
        print("Juega el agente inteligente")
    print(
        "Mundo Wumpus con ",
        numFilas,
        " Filas y ",
        numCols,
        " Columnas. Dificultad: ",
        diff,
    )

    juegoWumpus = mundoWumpus(numFilas, numCols, diff, juegaHumano, it)
    juegoWumpus.iniciarJuego()

    return 0


if __name__ == "__main__":
    sys.exit(main())
