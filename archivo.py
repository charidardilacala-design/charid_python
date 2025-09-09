#!/usr/bin/env python
# Reenviador de puertos en Python 2.7
import argparse
import asyncore
import socket

# Configuración por defecto
SERVIDOR_LOCAL = 'localhost'
SERVIDOR_REMOTO = 'www.google.com'
TAMANIO_BUFFER = 4096

# Clase principal del reenviador de puertos
class ReenviadorDePuerto(asyncore.dispatcher):
    def __init__(self, ip, puerto, ip_remota, puerto_remoto, backlog=5):
        asyncore.dispatcher.__init__(self)
        self.ip_remota = ip_remota
        self.puerto_remoto = puerto_remoto
        self.create_socket(socket.AF_INET, socket.SOCK_STREAM)
        self.set_reuse_addr()
        self.bind((ip, puerto))
        self.listen(backlog)

    def handle_accept(self):
        conexion, direccion = self.accept()
        print "Conectado a:", direccion
        Remitente(Receptor(conexion), self.ip_remota, self.puerto_remoto)

# Clase que maneja la conexión del cliente local
class Receptor(asyncore.dispatcher):
    def __init__(self, conexion):
        asyncore.dispatcher.__init__(self, conexion)
        self.buffer_desde_remoto = ''
        self.buffer_hacia_remoto = ''
        self.remitente = None

    def handle_connect(self):
        pass

    def handle_read(self):
        datos = self.recv(TAMANIO_BUFFER)
        self.buffer_desde_remoto += datos

    def writable(self):
        return len(self.buffer_hacia_remoto) > 0

    def handle_write(self):
        enviados = self.send(self.buffer_hacia_remoto)
        self.buffer_hacia_remoto = self.buffer_hacia_remoto[enviados:]

    def handle_close(self):
        self.close()
        if self.remitente:
            self.remitente.close()

# Clase que maneja la conexión con el servidor remoto
class Remitente(asyncore.dispatcher):
    def __init__(self, receptor, direccion_remota, puerto_remoto):
        asyncore.dispatcher.__init__(self)
        self.receptor = receptor
        receptor.remitente = self
        self.create_socket(socket.AF_INET, socket.SOCK_STREAM)
        self.connect((direccion_remota, puerto_remoto))

    def handle_connect(self):
        pass

    def handle_read(self):
        datos = self.recv(TAMANIO_BUFFER)
        self.receptor.buffer_hacia_remoto += datos

    def writable(self):
        return len(self.receptor.buffer_desde_remoto) > 0

    def handle_write(self):
        enviados = self.send(self.receptor.buffer_desde_remoto)
        self.receptor.buffer_desde_remoto = self.receptor.buffer_desde_remoto[enviados:]

    def handle_close(self):
        self.close()
        self.receptor.close()

# Código principal
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Ejemplo de reenvío de puertos')
    parser.add_argument('--host-local', dest="host_local", default=SERVIDOR_LOCAL)
    parser.add_argument('--puerto-local', dest="puerto_local", type=int, required=True)
    parser.add_argument('--host-remoto', dest="host_remoto", default=SERVIDOR_REMOTO)
    parser.add_argument('--puerto-remoto', dest="puerto_remoto", type=int, default=80)

    args = parser.parse_args()

    host_local = args.host_local
    host_remoto = args.host_remoto
    puerto_local = args.puerto_local
    puerto_remoto = args.puerto_remoto

    print "Iniciando reenvío de puerto %s:%s => %s:%s" % (host_local, puerto_local, host_remoto, puerto_remoto)

    ReenviadorDePuerto(host_local, puerto_local, host_remoto, puerto_remoto)
    asyncore.loop()