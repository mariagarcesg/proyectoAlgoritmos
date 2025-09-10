import json

class Persistencia:
    @staticmethod
    def guardar_configuracion(red, archivo='running-config.json'):
        #Para guardar la configuracion de red de un archivo json
        config = {
            'dispositivos': [],
            'conexiones': red.conexiones
        }
        
        for nombre, dispositivo in red.dispositivos.items():
            disp_config = {
                'nombre': dispositivo.nombre,
                'tipo': dispositivo.tipo,
                'estado': dispositivo.estado,
                'interfaces': dispositivo.interfaces
            }
            config['dispositivos'].append(disp_config)
        
        with open(archivo, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"Configuración guardada en {archivo}")

    @staticmethod
    def cargar_configuracion(red, archivo='running-config.json'):
        try:
            with open(archivo, 'r') as f:
                config = json.load(f)
            
            #Para limpiar la red actual
            red.dispositivos = {}
            red.conexiones = []
            
            # Esto carga los dispositivos
            for disp_config in config['dispositivos']:
                dispositivo = red.agregar_dispositivo(disp_config['nombre'], disp_config['tipo'])
                dispositivo.estado = disp_config['estado']
                dispositivo.interfaces = disp_config['interfaces']
            
            #Para cargar las conexiones
            red.conexiones = config['conexiones']
            
            print(f"Configuración cargada desde {archivo}")
            return True
        except FileNotFoundError:
            print(f"Error: Archivo {archivo} no encontrado")
            return False
        except json.JSONDecodeError:
            print(f"Error: Archivo {archivo} no es un JSON válido")
            return False
        except KeyError as e:
            print(f"Error: Falta clave requerida en el archivo de configuración: {str(e)}")
            return False