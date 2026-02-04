from datetime import time
from Models import Evento

class Scheduler:
    def __init__(self, recursos, eventos):
        self.recursos = {r.id: r for r in recursos}
        self.eventos = eventos

    def validar_restricciones(self, evento):
        for recurso_id in evento.recursos:
            recurso = self.recursos[recurso_id]

            # Restricción de horario
            if "horario" in recurso.atributos:
                inicio_str, fin_str = recurso.atributos["horario"].split("-")
                inicio_hora = time.fromisoformat(inicio_str)
                fin_hora = time.fromisoformat(fin_str)

                if not (inicio_hora <= evento.inicio.time() <= fin_hora and
                        inicio_hora <= evento.fin.time() <= fin_hora):
                    raise ValueError(
                        f"El recurso '{recurso.nombre}' solo puede usarse entre {inicio_str} y {fin_str}"
                    )

            # Restricción de capacidad (ejemplo simple)
            if "capacidad" in recurso.atributos:
                capacidad = int(recurso.atributos["capacidad"])
                if "pacientes" in evento.nombre.lower() and capacidad < 5:
                    raise ValueError(
                        f"El recurso '{recurso.nombre}' no tiene capacidad suficiente para este evento."
                    )

    def validar_conflictos(self, evento, ignorar_id=None):
        for ev in self.eventos:
            if ignorar_id and ev.id == ignorar_id:
                continue  # No comparar consigo mismo
            # Si hay solapamiento de tiempo
            if not (evento.fin <= ev.inicio or evento.inicio >= ev.fin):
                # Revisar si comparten algún recurso
                recursos_comunes = set(evento.recursos) & set(ev.recursos)
                if recursos_comunes:
                    nombres = [self.recursos[r].nombre for r in recursos_comunes]
                    raise ValueError(
                        f"Conflicto detectado: el recurso(s) {', '.join(nombres)} "
                        f"ya está(n) ocupado(s) en el evento '{ev.nombre}' "
                        f"({ev.inicio.strftime('%Y-%m-%d %H:%M')} - {ev.fin.strftime('%H:%M')})"
                    )


    def agregar_evento(self, evento):
        # Validar restricciones y conflictos antes de agregar
        self.validar_restricciones(evento)
        self.validar_conflictos(evento)
        self.eventos.append(evento)

    def eliminar_evento(self, id_evento):
        self.eventos = [ev for ev in self.eventos if ev.id != id_evento]
