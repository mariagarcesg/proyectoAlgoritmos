# error_log.py - Sistema de registro de errores
class ErrorLog:
    def __init__(self):
        self.log = Cola()
    
    def registrar_error(self, tipo: str, mensaje: str, comando: str = None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entrada = {
            'timestamp': timestamp,
            'tipo': tipo,
            'mensaje': mensaje,
            'comando': comando
        }
        self.log.encolar(entrada)
    
    def mostrar_errores(self, n: int = None) -> List[Dict]:
        resultados = []
        temp = Cola()
        count = 0
        
        while not self.log.esta_vacia():
            error = self.log.desencolar()
            temp.encolar(error)
            
            if n is None or count < n:
                resultados.append(error)
            
            count += 1
        
        while not temp.esta_vacia():
            self.log.encolar(temp.desencolar())
        
        return resultados