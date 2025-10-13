'''
Esta clase permite que un humano juegue a mundoWumpus desde la terminal
'''

class jugadorHumano:
    def __init__(self):
        pass

    def comenzarJuego(self, maxF, maxC):
        print('Bienvenido al Mundo Wumpus')
        respuesta = input('¿Te atreves a entrar y buscar el tesoro (S/n)? ')

        estaVivo = False
        if(respuesta != 'n' and respuesta != 'N'):
            print('Eres muy valiente. El mundo Wumpus es un lugar peligroso y casi nadie sale vivo de aquí')
            print('En esta ocasión, el mundo Wumpus tiene un tamaño de ',maxF, ' filas y ', maxC, ' columnas')
            estaVivo = True
        else:
            print('Seguiras siendo pobre, pero al menos sigues respirando')
        return estaVivo

    def notificarPercepcion(self, pos, percepcion):
        print('Estás en la cueva ', pos, ' de Mundo Wumpus')
        if percepcion[0] or percepcion[1] or percepcion[3]:
            print('En esta cueva percibes', end=':')
            if percepcion[0]:
                print(' Hedor', end=',')
            if percepcion[1]:
                print(' Viento', end=',')
            if percepcion[3]:
                print(' Aullido')
        else:
            print('En esta cueva no percibes nada')


    def tomarDecision(self):
        direccion = 'N'
        print('Es el momento de tomar una decisión.')
        print(' - Para avanzar a la cueva al norte, intruduce N')
        print(' - Para avanzar a la cueva al sur, intruduce S')
        print(' - Para avanzar a la cueva al este, intruduce E')
        print(' - Para avanzar a la cueva al oeste, intruduce O')
        print(' - Para disparar una flecha, intruduce D')
        accion = input('¿Qué acción vas a realizar? ')

        if accion == 'd' or accion == 'D':
            direccion = input('¿Dirección del disparo (N, S, E, O)? ')


        return (accion, direccion)
