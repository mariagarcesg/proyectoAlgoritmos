#MODULO 5 ESTADISTICAS
class Estadisticas:
    def __init__(self, red):
        self.red = red
        self.paquetes_enviados = 0
        self.paquetes_recibidos = 0
        self.paquetes_descartados = 0
        self.saltos_totales = 0
        self.dispositivos_activos = {}

    def registrar_envio(self):
        self.paquetes_enviados += 1

    def registrar_recepcion(self, saltos):
        self.paquetes_recibidos += 1
        self.saltos_totales += saltos

    def registrar_descarte(self):
        self.paquetes_descartados += 1

    def registrar_actividad(self, dispositivo):
        if dispositivo in self.dispositivos_activos:
            self.dispositivos_activos[dispositivo] += 1
        else:
            self.dispositivos_activos[dispositivo] = 1

    def mostrar_estadisticas(self):
        resultado = "Estadísticas y reportes de la red:\n"
        resultado += f"Paquetes enviados: {self.paquetes_enviados}\n"
        resultado += f"Paquetes recibidos: {self.paquetes_recibidos}\n"
        resultado += f"Paquetes descartados: {self.paquetes_descartados}\n"
        
        if self.paquetes_recibidos > 0:
            promedio_saltos = self.saltos_totales / self.paquetes_recibidos
            resultado += f"Promedio de saltos: {promedio_saltos:.1f}\n"
        else:
            resultado += "Promedio de saltos: 0\n"
        
        if self.dispositivos_activos:
            top_talker = max(self.dispositivos_activos.items(), key=lambda x: x[1])
            resultado += f"Dispositivo más activo: {top_talker[0]} (procesó {top_talker[1]} paquetes)\n"
        
        return resultado