#MODULO 3 ESTRUCTURA
class Cola:
    def __init__(self):
        self.elementos = []

    def encolar(self, elemento):
       #Para agregar un elemento final a la cola
        self.elementos.append(elemento)

    def desencolar(self):
        if not self.esta_vacia():
            return self.elementos.pop(0)
        return None

    def esta_vacia(self):
        #Para ver si la cola esta vacia
        return len(self.elementos) == 0

    def tamano(self):
        return len(self.elementos)

    def ver_primero(self):
       #Para ver el primer elemento de la cola
        if not self.esta_vacia():
            return self.elementos[0]
        return None


class Pila:
    def __init__(self):
        self.elementos = []

    def apilar(self, elemento):
        self.elementos.append(elemento)

    def desapilar(self):
        if not self.esta_vacia():
            return self.elementos.pop()
        return None

    def esta_vacia(self):
        return len(self.elementos) == 0

    def tamano(self):
        return len(self.elementos)

    def ver_tope(self):
       #Para mostrar el ultimo elemento
        if not self.esta_vacia():
            return self.elementos[-1]
        return None


class ListaEnlazada:
    class Nodo:
        def __init__(self, dato):
            self.dato = dato
            self.siguiente = None

    def __init__(self):
        self.cabeza = None
        self.tamano = 0

    def agregar(self, dato):
        #Para agregar un elemento al final de la lista
        nuevo_nodo = self.Nodo(dato)
        if self.cabeza is None:
            self.cabeza = nuevo_nodo
        else:
            actual = self.cabeza
            while actual.siguiente is not None:
                actual = actual.siguiente
            actual.siguiente = nuevo_nodo
        self.tamano += 1

    def eliminar(self, dato):
        actual = self.cabeza
        anterior = None
        
        while actual is not None:
            if actual.dato == dato:
                if anterior is None:
                    self.cabeza = actual.siguiente
                else:
                    anterior.siguiente = actual.siguiente
                self.tamano -= 1
                return True
            anterior = actual
            actual = actual.siguiente
        return False

    def buscar(self, dato):
       #Para  buscar un elemento de la lista
        actual = self.cabeza
        while actual is not None:
            if actual.dato == dato:
                return True
            actual = actual.siguiente
        return False

    def __iter__(self):
        #Itera para recorrer la lista
        actual = self.cabeza
        while actual is not None:
            yield actual.dato
            actual = actual.siguiente