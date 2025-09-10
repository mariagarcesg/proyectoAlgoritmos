#MODULO PAQUETE 2
class Paquete:
    def __init__(self, origen, destino, contenido, ttl=10):
        self.id = id(self) 
        self.origen = origen
        self.destino = destino
        self.contenido = contenido
        self.ttl = ttl
        self.ruta = [origen]  # Lista de dispositivos por los que ha pasado

    def decrementar_ttl(self):
        self.ttl -= 1
        return self.ttl > 0

    def agregar_salto(self, dispositivo):
        self.ruta.append(dispositivo)

    def mostrar_info(self):
       #Para mostrar informacion del paquete
        ruta_str = " → ".join(self.ruta)
        return (f"De {self.origen} a {self.destino}: \"{self.contenido}\" | "
                f"TTL restante: {self.ttl} | Ruta: {ruta_str}")