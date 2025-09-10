from dispositivo import Dispositivo
from red import Red
from paquete import Paquete
from estadisticas import Estadisticas
from persistencia import Persistencia

class CLI:
    def __init__(self):
        self.red = Red()
        self.dispositivo_actual = None
        self.corriendo = True
        self.estadisticas = Estadisticas(self.red)
        self.comandos = {
            'usuario': {
                'enable': self.cambiar_modo_privilegiado,
                'send': self.enviar_paquete,
                'ping': self.ping_simulado,
                'exit': self.salir,
                'console': self.cambiar_dispositivo
            },
            'privilegiado': {
                'configure': self.entrar_modo_configuracion,
                'add_device': self.agregar_dispositivo_cli,
                'show': self.mostrar,
                'connect': self.conectar_interfaces,
                'disconnect': self.desconectar_interfaces,
                'set_device_status': self.cambiar_estado_dispositivo,
                'list_devices': self.listar_dispositivos,
                'disable': self.cambiar_modo_usuario,
                'exit': self.salir,
                'tick': self.procesar_tick,
                'process': self.procesar_tick,
                'save': self.guardar_configuracion,
                'load': self.cargar_configuracion,
                'console': self.cambiar_dispositivo
            },
            'config_global': {
                'hostname': self.cambiar_nombre_dispositivo,
                'interface': self.entrar_modo_interfaz,
                'exit': self.salir_modo_configuracion,
                'end': self.salir_modo_privilegiado
            },
            'config_interfaz': {
                'ip': self.configurar_ip_interfaz,
                'shutdown': self.desactivar_interfaz,
                'no': self.activar_interfaz,
                'exit': self.salir_modo_interfaz
            }
        }

    def iniciar(self):
        print("Bienvenido a la Red LAN")
        self.dispositivo_actual = self.red.agregar_dispositivo("Router1", "router")
        
        while self.corriendo:
            self.mostrar_prompt()
            entrada = input().strip()
            if not entrada:
                continue
            
            partes = entrada.split()
            comando_principal = partes[0].lower()
            argumentos = partes[1:]
            
            modo_actual = self.dispositivo_actual.modo
            if comando_principal in self.comandos.get(modo_actual, {}):
                try:
                    self.comandos[modo_actual][comando_principal](*argumentos)
                except TypeError as e:
                    print(f"Error: Argumentos no validos: {comando_principal}")
                except Exception as e:
                    print(f"Error: {str(e)}")
            else:
                print(f"Comando '{comando_principal}' no esta disponible o no se reconoce")

    def mostrar_prompt(self):
        nombre = self.dispositivo_actual.nombre
        modo = self.dispositivo_actual.modo
        
        if modo == 'usuario':
            print(f"{nombre}> ", end="")
        elif modo == 'privilegiado':
            print(f"{nombre}# ", end="")
        elif modo == 'config_global':
            print(f"{nombre}(config)# ", end="")
        elif modo == 'config_interfaz':
            print(f"{nombre}(config-if)# ", end="")

    def cambiar_modo_privilegiado(self):
        self.dispositivo_actual.cambiar_modo('privilegiado')
        print(f"Se ha activado el modo privilegiado para {self.dispositivo_actual.nombre}")
    
    def agregar_dispositivo_cli(self, nombre, tipo):
        tipos_validos = ['router', 'switch', 'host', 'firewall']
    
       
        try:
            self.red.agregar_dispositivo(nombre, tipo.lower())
            print(f"Dispositivo {nombre} ({tipo}) agregado con éxito")
        except ValueError as e:
            print(f"Error: {str(e)}")    
    

    def enviar_paquete(self, destino, mensaje, ttl=10):
        if not self.dispositivo_actual.interfaces:
            print("Error: No se encontraron interfaces configuradas para este dispositivo")
            return
        
        interfaz_origen = None
        for interfaz, datos in self.dispositivo_actual.interfaces.items():
            if datos['ip'] is not None and datos['estado'] == 'up':
                interfaz_origen = datos['ip']
                break
        
        if not interfaz_origen:
            print("Error: No hay interfaces activas con IP configurada")
            return
        
        paquete = Paquete(interfaz_origen, destino, mensaje, int(ttl))
        self.dispositivo_actual.encolar_paquete(paquete)
        self.estadisticas.registrar_envio()
        print(f"Mensaje en cola para entrega de {interfaz_origen} a {destino}")

    def ping_simulado(self, destino):
        
        print(f"Enviando ping a {destino}...")
       
        print("Respuesta recibida (simulada)")

    def cambiar_dispositivo(self, nombre_dispositivo):
        dispositivo = self.red.obtener_dispositivo(nombre_dispositivo)
        if dispositivo:
            self.dispositivo_actual = dispositivo
            print(f"Conectado a {nombre_dispositivo}")
        else:
            print(f"Error: Dispositivo {nombre_dispositivo} no pudo ser encontrado")

    def entrar_modo_configuracion(self, *args):
        if args and args[0].lower() == 'terminal':
            self.dispositivo_actual.cambiar_modo('config_global')
            print(f"Modo configuración global activado para {self.dispositivo_actual.nombre}")
        else:
            print("Uso: configure terminal")

    def mostrar(self, subcomando, *args):
        if subcomando == 'interfaces':
            print(self.dispositivo_actual.mostrar_interfaces())
        elif subcomando == 'history':
            print(self.dispositivo_actual.mostrar_historial())
        elif subcomando == 'statistics':
            print(self.estadisticas.mostrar_estadisticas())
        else:
            print(f"Subcomando '{subcomando}' no pudo ser reconocido")

    def conectar_interfaces(self, interfaz1, dispositivo2, interfaz2):
        dispositivo1 = self.dispositivo_actual.nombre
        try:
            self.red.conectar_interfaces(dispositivo1, interfaz1, dispositivo2, interfaz2)
            print(f"Conectado {dispositivo1}:{interfaz1} a {dispositivo2}:{interfaz2}")
        except ValueError as e:
            print(f"Error: {str(e)}")

    def desconectar_interfaces(self, interfaz1, dispositivo2, interfaz2):
        dispositivo1 = self.dispositivo_actual.nombre
        if self.red.desconectar_interfaces(dispositivo1, interfaz1, dispositivo2, interfaz2):
            print(f"Desconectado {dispositivo1}:{interfaz1} de {dispositivo2}:{interfaz2}")
        else:
            print("Error: Conexión no encontrada")

    def cambiar_estado_dispositivo(self, nombre_dispositivo, estado):
        dispositivo = self.red.obtener_dispositivo(nombre_dispositivo)
        if dispositivo:
            if estado.lower() in ['online', 'offline']:
                dispositivo.cambiar_estado(estado.lower())
                print(f"Estado de {nombre_dispositivo} cambiado a {estado.lower()}")
            else:
                print("Error: Estado debe ser 'online' u 'offline'")
        else:
            print(f"Error: Dispositivo {nombre_dispositivo} no encontrado")

    def listar_dispositivos(self):
        dispositivos = self.red.listar_dispositivos()
        print("Dispositivos en la red:")
        for dispositivo in dispositivos:
            estado = self.red.obtener_dispositivo(dispositivo).estado
            print(f" - {dispositivo} ({estado})")

    def cambiar_modo_usuario(self):
        self.dispositivo_actual.cambiar_modo('usuario')
        print(f"Modo usuario activado para {self.dispositivo_actual.nombre}")

    def procesar_tick(self):
        print("[Tick] Procesando paquetes en la red...")
        print("Tick completado (simulación básica)")

    def guardar_configuracion(self, *args):
        archivo = 'running-config.json'
        if args:
            archivo = args[0]
        Persistencia.guardar_configuracion(self.red, archivo)

    def cargar_configuracion(self, archivo):

        Persistencia.cargar_configuracion(self.red, archivo)
        if self.dispositivo_actual.nombre in self.red.dispositivos:
            self.dispositivo_actual = self.red.obtener_dispositivo(self.dispositivo_actual.nombre)
        else:
            self.dispositivo_actual = next(iter(self.red.dispositivos.values()))

    def cambiar_nombre_dispositivo(self, nuevo_nombre):
        antiguo_nombre = self.dispositivo_actual.nombre
        self.dispositivo_actual.nombre = nuevo_nombre
        self.red.dispositivos[nuevo_nombre] = self.red.dispositivos.pop(antiguo_nombre)
        print(f"Nombre cambiado de {antiguo_nombre} a {nuevo_nombre}")

    def entrar_modo_interfaz(self, nombre_interfaz):
        if nombre_interfaz not in self.dispositivo_actual.interfaces:
            self.dispositivo_actual.configurar_interfaz(nombre_interfaz)
        self.dispositivo_actual.cambiar_modo('config_interfaz')
        self.interfaz_actual = nombre_interfaz
        print(f"Modo configuración de interfaz {nombre_interfaz}")

    def salir_modo_configuracion(self):
        self.dispositivo_actual.cambiar_modo('privilegiado')
        print("Modo configuración global finalizado")

    def salir_modo_privilegiado(self):
        self.dispositivo_actual.cambiar_modo('privilegiado')
        print("Modo configuración finalizado")

    def configurar_ip_interfaz(self, direccion_ip):
        self.dispositivo_actual.configurar_interfaz(self.interfaz_actual, ip=direccion_ip)
        print(f"IP {direccion_ip} asignada a {self.interfaz_actual}")

    def desactivar_interfaz(self):
        self.dispositivo_actual.configurar_interfaz(self.interfaz_actual, estado='down')
        print(f"Interfaz {self.interfaz_actual} desactivada (shutdown)")

    def activar_interfaz(self, *args):
        if args and args[0] == 'shutdown':
            self.dispositivo_actual.configurar_interfaz(self.interfaz_actual, estado='up')
            print(f"Interfaz {self.interfaz_actual} activada (no shutdown)")
        else:
            print("Uso: no shutdown")

    def salir_modo_interfaz(self):
        self.dispositivo_actual.cambiar_modo('config_global')
        print(f"Modo configuración de interfaz {self.interfaz_actual} finalizado")
        self.interfaz_actual = None

    def salir(self):
        self.corriendo = False
        print("Saliendo de la configuracion")