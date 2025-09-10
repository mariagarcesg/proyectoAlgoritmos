# b_tree.py - Implementación del B-Tree para índice de configuraciones
from ast import Dict
from typing import List, Tuple, Optional


class NodoB:
    def __init__(self, hoja: bool = True):
        self.claves = []
        self.hijos = []
        self.hoja = hoja
        self.valores = []


class BTree:
    def __init__(self, orden: int = 4):
        self.raiz = NodoB()
        self.orden = orden
        self.altura = 1
        self.contador_splits = 0
        self.contador_merges = 0
    
    def insertar(self, clave: str, valor: str):
        if len(self.raiz.claves) == (2 * self.orden) - 1:
            nueva_raiz = NodoB(False)
            nueva_raiz.hijos.append(self.raiz)
            self._split_hijo(nueva_raiz, 0)
            self.raiz = nueva_raiz
            self.altura += 1
            self.contador_splits += 1
        
        self._insertar_no_lleno(self.raiz, clave, valor)
    
    def buscar(self, clave: str) -> Optional[str]:
        return self._buscar(self.raiz, clave)
    
    def inorden(self) -> List[Tuple[str, str]]:
        resultado = []
        self._inorden(self.raiz, resultado)
        return resultado
    
    def obtener_estadisticas(self) -> Dict[str, any]:
        return {
            'orden': self.orden,
            'altura': self.altura,
            'nodos': self._contar_nodos(self.raiz),
            'splits': self.contador_splits,
            'merges': self.contador_merges
        }

