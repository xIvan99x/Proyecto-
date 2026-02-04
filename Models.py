from datetime import datetime

class Recurso:
    def __init__(self, id, nombre, tipo, atributos=None):
        self.id = id
        self.nombre = nombre
        self.tipo = tipo
        self.atributos = atributos or {}

    def __repr__(self):
        return f"{self.nombre} ({self.tipo})"


class Evento:
    def __init__(self, id, nombre, inicio, fin, recursos):
        self.id = id
        self.nombre = nombre
        self.recursos = recursos

        # Acepta formato ISO con 'T' o con espacio
        try:
            self.inicio = datetime.fromisoformat(inicio)
        except ValueError:
            self.inicio = datetime.strptime(inicio, "%Y-%m-%dT%H:%M:%S")

        try:
            self.fin = datetime.fromisoformat(fin)
        except ValueError:
            self.fin = datetime.strptime(fin, "%Y-%m-%dT%H:%M:%S")

    def __repr__(self):
        return f"{self.nombre} [{self.inicio} - {self.fin}]"
