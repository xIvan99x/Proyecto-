import json
from Models import Recurso, Evento
from Scheduler import Scheduler

def cargar_datos():
    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    recursos = [Recurso(**r) for r in data["recursos"]]
    eventos = [Evento(**e) for e in data["eventos"]]
    return recursos, eventos

def guardar_datos(recursos, eventos):
    data = {
        "recursos": [r.__dict__ for r in recursos],
        "eventos": [
            {
                "id": e.id,
                "nombre": e.nombre,
                "inicio": e.inicio.isoformat(),
                "fin": e.fin.isoformat(),
                "recursos": e.recursos
            } for e in eventos
        ]
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def menu():
    recursos, eventos = cargar_datos()
    scheduler = Scheduler(recursos, eventos)

    while True:
        print("\n--- Planificador de Eventos ---")
        print("1. Listar eventos")
        print("2. Agregar evento")
        print("3. Eliminar evento")
        print("4. Salir")

        opcion = input("Elige una opción: ")

        if opcion == "1":
            scheduler.listar_eventos()
        elif opcion == "2":
            nombre = input("Nombre del evento: ")
            inicio = input("Inicio (YYYY-MM-DD HH:MM): ")
            fin = input("Fin (YYYY-MM-DD HH:MM): ")
            recursos_ids = list(map(int, input("IDs de recursos separados por coma: ").split(",")))
            nuevo = Evento(id=len(scheduler.eventos)+1, nombre=nombre, inicio=inicio, fin=fin, recursos=recursos_ids)
            try:
                scheduler.agregar_evento(nuevo)
                guardar_datos(recursos, scheduler.eventos)
            except ValueError as e:
                print(e)
        elif opcion == "3":
            id_evento = int(input("ID del evento a eliminar: "))
            scheduler.eliminar_evento(id_evento)
            guardar_datos(recursos, scheduler.eventos)
        elif opcion == "4":
            break

if __name__ == "__main__":
    menu()
