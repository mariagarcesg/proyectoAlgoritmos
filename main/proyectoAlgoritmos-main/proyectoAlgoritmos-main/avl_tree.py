from typing import Optional, List, Dict

# avl_tree.py - Implementación del Árbol AVL para tablas de rutas
class NodoAVL:
    def __init__(self, prefijo: str, mascara: str, siguiente_salto: str, metrica: int = 10):
        self.prefijo = prefijo
        self.mascara = mascara
        self.siguiente_salto = siguiente_salto
        self.metrica = metrica
        self.izquierda = None
        self.derecha = None
        self.altura = 1

    def __str__(self):
        return f"{self.prefijo}/{self.mascara_a_prefijo()} via {self.siguiente_salto} metric {self.metrica}"
    
    def mascara_a_prefijo(self):
        if '.' in self.mascara:
            return sum(bin(int(x)).count('1') for x in self.mascara.split('.'))
        return self.mascara


class AVLTree:
    def __init__(self):
        self.raiz = None
        self.contador_rotaciones = {'LL': 0, 'LR': 0, 'RL': 0, 'RR': 0}
    
    def insertar(self, prefijo: str, mascara: str, siguiente_salto: str, metrica: int = 10):
        self.raiz = self._insertar(self.raiz, prefijo, mascara, siguiente_salto, metrica)
    
    def _insertar(self, nodo: NodoAVL, prefijo: str, mascara: str, siguiente_salto: str, metrica: int):
        # Implementación completa de inserción AVL
        pass
    
    def eliminar(self, prefijo: str, mascara: str):
        self.raiz = self._eliminar(self.raiz, prefijo, mascara)
    
    def _eliminar(self, nodo: NodoAVL, prefijo: str, mascara: str):
        # Implementación completa de eliminación AVL
        pass
    
    def buscar_mejor_ruta(self, destino: str) -> Optional[NodoAVL]:
        return self._buscar_mejor_ruta(self.raiz, destino)
    
    def inorden(self) -> List[NodoAVL]:
        resultado = []
        self._inorden(self.raiz, resultado)
        return resultado
    
    def obtener_estadisticas(self) -> Dict[str, any]:
        return {
            'nodos': self._contar_nodos(self.raiz),
            'altura': self._altura(self.raiz),
            'rotaciones': self.contador_rotaciones
        }
    
    def mostrar_arbol(self, nivel: int = 0, prefijo: str = "Raíz: ", nodo: NodoAVL = None) -> str:
        # Implementación para mostrar árbol
        pass
    
    # Resto de métodos auxiliares...