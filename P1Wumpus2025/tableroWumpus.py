'''
 ' TableroWumpus
 ' Esta clase representa el tablero del mundo Wumpus. El tablero se crea de un tamaño que se recibe como parametro. También se indica un
 ' valor de dificultad que incide en el número de agujeros del mundo Wumpus. La dificultad será un valor >0 y <10. A más dificultad, más agujeros.
'''
import random

class celdaTablero:
    def __init__(self):
        self.hayWumpus = False
        self.hayAgujero = False
        self.hayOlor = False
        self.hayViento = False
        self.hayOro = False

    def setWumpus(self):
        self.hayWumpus = True

    def setAgujero(self):
        self.hayAgujero = True
    
    def setViento(self):
        self.hayViento = True
    
    def setOlor(self):
        self.hayOlor = True

    def setOro(self):
        self.hayOro = True

    def getStatus(self):
        return [self.hayWumpus, self.hayAgujero, self.hayOlor, self.hayViento, self.hayOro]

class TableroWumpus:
    def __init__(self, maxF = 4, maxC = 4, diff = 2, inic = None) -> None:
        self.maxFilas = maxF
        self.maxCols = maxC
        self.difficulty = diff / 10.0
        # Creamos un tablero
        self.tablero = {}
        holeRate = diff/10
        random.seed()
        for fila in range(maxF):
            for col in range(maxC):
                self.tablero[(fila, col)] = celdaTablero()
        # Posición inicial
        if inic:
            self.posInic = inic
        else:
            self.posInic = (random.randrange(0,maxF), random.randrange(0, maxC))
        
        #posicionamos el wumpus
        self.wumpusVive = True
        self.posWumpus = (random.randrange(0,maxF), random.randrange(0, maxC))
        while self.posInic == self.posWumpus: 
            self.posWumpus = (random.randrange(0,maxF), random.randrange(0, maxC))
        self.tablero[self.posWumpus].setWumpus()
        #esparcimos el 'olor'
        (fila, col) = self.posWumpus

        if fila > 0:
            self.tablero[(fila-1, col)].setOlor()
        if fila < maxF -1:
            self.tablero[(fila+1, col)].setOlor()
        if col > 0:
            self.tablero[(fila, col-1)].setOlor()
        if col < maxC - 1:
            self.tablero[(fila, col+1)].setOlor()
        # creamos los agujeros
        for fila in range(maxF):
            for col in range(maxC):
                if((fila, col)!=self.posInic and random.random()<holeRate):
                    self.tablero[(fila, col)].setAgujero()
                    # esparcimos el 'viento'
                    if fila > 0:
                        self.tablero[(fila-1, col)].setViento()
                    if fila < maxF -1:
                        self.tablero[(fila+1, col)].setViento()
                    if col > 0:
                        self.tablero[(fila, col-1)].setViento()
                    if col < maxC - 1:
                        self.tablero[(fila, col+1)].setViento()
        #posicionamos el tesoro.  No puede coincidir con la posición de inicio, ni del wumpus ni un agujero
        posOro = (random.randrange(0,maxF), random.randrange(0, maxC))
        while self.posInic == posOro or self.posWumpus == posOro or self.tablero[posOro].hayAgujero: 
            posOro = (random.randrange(0,maxF), random.randrange(0, maxC))
        self.tablero[posOro].setOro()

    # El estado de una casilla del tablero vendrá determinado por una tupla: 
    # <hayWumpus, hayAgujero, hayOlor, hayViento, hayOro>
    def getEstado(self, casilla):
        (fila, col) = casilla
        if fila < 0 or fila >= self.maxFilas or col < 0 or col >= self.maxCols:
            ret = [False, False, False, False, False]
            print('[TableroWumpus.getStatus] ERROR: casilla inválida: ', casilla)
        else: 
            ret = self.tablero[casilla].getStatus()
            ret[0] = ret[0] and self.wumpusVive
        return ret

    def getPosInicial(self):
        return self.posInic
    
    # Se dispara una flecha desde la casilla que se recibe como parámetro
    # La flecha recorre el tablero en dirección dir (Norte, Sur, Este, Oeste) hasta alcanzar al Wumpus o salirse del tablero
    # Si alcanza al Wumpus, la función devuelve True. En caso contrario, devuelve False
    # El parametro dir será un entero [0-3], donde 0: Norte; 1: Sur; 2: Este; 3: Oeste TODO Cambiar por un enum
    def dispararFlecha(self, casilla, dir):
        ret = False
        (fila, col) = casilla
        if fila < 0 or fila >= self.maxFilas or col < 0 or col >= self.maxCols:
            print('[TableroWumpus.dispararFlecha] ERROR: casilla inválida: ', casilla)
        else: 
            (filaW, colW) = self.posWumpus
            #Norte
            if dir == 0 and col == colW and fila < filaW: 
                ret = True
            #Sur
            if dir == 1 and col == colW and fila > filaW: 
                ret = True
            #Este
            if dir == 2 and fila == filaW and col < colW:
                ret = True
            #Oeste
            if dir == 3 and fila == filaW and col > colW:
                ret = True
            if ret:
                self.wumpusVive = False
        return ret
    

    '''
    Muestra la información de cada celda del tablero de forma ordenada. La celda (0, 0) es la de la parte inferior izquierda
    Cada celda muestra: 
    +---------+
    | Wumpus  |
    | Agujero |
    | Oro     |
    | Hedor   |
    | Viento  |
    +---------+
    '''
    def mostrarTablero(self):

        for fila in range(self.maxFilas-1,-1, -1):
            for col in range(self.maxCols):
                print('+---------', end='')
            print('+')
            for col in range(self.maxCols):
                if self.tablero[(fila, col)].hayWumpus:
                    print('| Wumpus  ', end='')
                else:
                    print('|         ', end='')
            print('|')
            for col in range(self.maxCols):
                if self.tablero[(fila, col)].hayAgujero:
                    print('| Agujero ', end='')
                else:
                    print('|         ', end='')
            print('|')
            for col in range(self.maxCols):
                if self.tablero[(fila, col)].hayOro:
                    print('| Oro     ', end='')
                else:
                    print('|         ', end='')
            print('|')
            for col in range(self.maxCols):
                if self.tablero[(fila, col)].hayOlor:
                    print('| Hedor   ', end='')
                else:
                    print('|         ', end='')
            print('|')
            for col in range(self.maxCols):
                if self.tablero[(fila, col)].hayViento:
                    print('| Viento  ', end='')
                else:
                    print('|         ', end='')
            print('|')
        for col in range(self.maxCols):
            print('+---------', end='')
        print('+')

        return 0
