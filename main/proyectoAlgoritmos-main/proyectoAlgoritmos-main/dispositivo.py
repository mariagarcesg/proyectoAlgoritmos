#MODULO 1 DISPOSITIVO
from avl_tree import AVLTree
from trie import Trie
class Dispositivo:
    def __init__(self, nombre, tipo):
        self.nombre = nombre
        self.tipo = tipo
        self.interfaces = {}
        self.estado = 'online'
        self.modo = 'usuario'
        self.historial = []
        self.cola_paquetes = []
        
        # Estructuras de árboles
        self.tabla_rutas = AVLTree()  # AVL para tabla de rutas
        self.politicas = Trie()       # Trie para políticas de prefijos
    
    def agregar_ruta(self, prefijo, mascara, siguiente_salto, metrica=10):
        self.tabla_rutas.insertar(prefijo, mascara, siguiente_salto, metrica)
    
    def eliminar_ruta(self, prefijo, mascara):
        self.tabla_rutas.eliminar(prefijo, mascara)
    
    def establecer_politica(self, prefijo, mascara, tipo, valor=None):
        return self.politicas.establecer_politica(prefijo, mascara, tipo, valor)
    
    

    def configurar_interfaz(self, nombre_interfaz, ip=None, estado=None):
        if nombre_interfaz not in self.interfaces:
            self.interfaces[nombre_interfaz] = {'ip': None, 'estado': 'down'}
        
        if ip is not None:
            self.interfaces[nombre_interfaz]['ip'] = ip
        if estado is not None:
            self.interfaces[nombre_interfaz]['estado'] = estado

    def cambiar_modo(self, nuevo_modo):
        self.modo = nuevo_modo

    def cambiar_estado(self, nuevo_estado):
        self.estado = nuevo_estado

    def agregar_al_historial(self, paquete):
        self.historial.append(paquete)

    def encolar_paquete(self, paquete):
        self.cola_paquetes.append(paquete)

    def procesar_paquete(self):
        if self.cola_paquetes:
            return self.cola_paquetes.pop(0)
        return None

    def mostrar_interfaces(self):
        resultado = f"Interfaces de {self.nombre}:\n"
        for interfaz, datos in self.interfaces.items():
            resultado += f" - {interfaz}: IP={datos['ip']}, Estado={datos['estado']}\n"
        return resultado

    def mostrar_historial(self):
        resultado = f"Historial de {self.nombre}:\n"
        for i, paquete in enumerate(reversed(self.historial), 1):
            resultado += f"{i}) {paquete.mostrar_info()}\n"
        return resultado
    
    # dispositivo.py - Clase Dispositivo con importación de árboles


    