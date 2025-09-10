#MODULO RED 1
from b_tree import BTree
from error_log import ErrorLog
from dispositivo import Dispositivo

class Red:
    def __init__(self):
        self.dispositivos = {}
        self.conexiones = []
        self.btree = BTree()  # B-tree para índice de configuraciones
        self.error_log = ErrorLog()  # Sistema de registro de errores
    
    def guardar_snapshot(self, clave):
        # Usar B-tree para indexar configuración
        nombre_archivo = f"snap_{len(self.btree.inorden()) + 1:05d}.cfg"
        self.btree.insertar(clave, nombre_archivo)
        # Guardar configuración real...
        return nombre_archivo
    
    def cargar_configuracion(self, clave):
        nombre_archivo = self.btree.buscar(clave)
        if nombre_archivo:
            # Cargar configuración real...
            return True
        return False
    
    # Resto de métodos existentes...

    def agregar_dispositivo(self, nombre, tipo):
        if nombre in self.dispositivos:
            raise ValueError(f"Dispositivo {nombre} ya existe")
        self.dispositivos[nombre] = Dispositivo(nombre, tipo)
        return self.dispositivos[nombre]

    def conectar_interfaces(self, dispositivo1, interfaz1, dispositivo2, interfaz2):
        if dispositivo1 not in self.dispositivos or dispositivo2 not in self.dispositivos:
            raise ValueError("Alguno o ambos de los dispositivos ingresados no existen")
        
        # Para verificar que las interfaces existan en cada dispositivo
        if interfaz1 not in self.dispositivos[dispositivo1].interfaces:
            self.dispositivos[dispositivo1].configurar_interfaz(interfaz1)
        
        if interfaz2 not in self.dispositivos[dispositivo2].interfaces:
            self.dispositivos[dispositivo2].configurar_interfaz(interfaz2)
        
        # Conexion mutua
        conexion = {
            'dispositivo1': dispositivo1,
            'interfaz1': interfaz1,
            'dispositivo2': dispositivo2,
            'interfaz2': interfaz2
        }
        self.conexiones.append(conexion)
        
        # Activar las interfaces si estaban down
        self.dispositivos[dispositivo1].configurar_interfaz(interfaz1, estado='up')
        self.dispositivos[dispositivo2].configurar_interfaz(interfaz2, estado='up')

    def desconectar_interfaces(self, dispositivo1, interfaz1, dispositivo2, interfaz2):
        for conexion in self.conexiones[:]:
            if (conexion['dispositivo1'] == dispositivo1 and 
                conexion['interfaz1'] == interfaz1 and 
                conexion['dispositivo2'] == dispositivo2 and 
                conexion['interfaz2'] == interfaz2):
                self.conexiones.remove(conexion)
                return True
        return False

    def obtener_dispositivo(self, nombre):

        return self.dispositivos.get(nombre)

    def listar_dispositivos(self):
        return list(self.dispositivos.keys())

    def mostrar_topologia(self):
        resultado = "Topología de la red:\n"
        for conexion in self.conexiones:
            resultado += (f"{conexion['dispositivo1']}:{conexion['interfaz1']} <--> "
                         f"{conexion['dispositivo2']}:{conexion['interfaz2']}\n")
        return resultado

    def obtener_vecinos(self, dispositivo):
        vecinos = set()
        for conexion in self.conexiones:
            if conexion['dispositivo1'] == dispositivo:
                vecinos.add(conexion['dispositivo2'])
            elif conexion['dispositivo2'] == dispositivo:
                vecinos.add(conexion['dispositivo1'])
        return list(vecinos)