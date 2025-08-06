#MODULO 1 DISPOSITIVO
class Dispositivo:
    def __init__(self, nombre, tipo):
        self.nombre = nombre
        self.tipo = tipo  # 'router', 'switch', 'host'
        self.interfaces = {}  # Diccionario de interfaces
        self.estado = 'online'  # 'online' u 'offline'
        self.modo = 'usuario'  # 'usuario', 'privilegiado', 'config_global', 'config_interfaz'
        self.historial = []  # Pila de mensajes recibidos
        self.cola_paquetes = []  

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