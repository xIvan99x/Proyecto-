import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import Calendar
import json
from Models import Recurso, Evento
from Scheduler import Scheduler

# --- Funciones de carga y guardado ---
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

# --- GUI principal ---
class PlanificadorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Planificador de Eventos")

        # Cargar datos
        self.recursos, self.eventos = cargar_datos()
        self.scheduler = Scheduler(self.recursos, self.eventos)

        # Campo de búsqueda
        frame_busqueda = tk.Frame(root)
        frame_busqueda.pack(pady=5)

        tk.Label(frame_busqueda, text="Buscar:").pack(side=tk.LEFT)
        self.entry_busqueda = tk.Entry(frame_busqueda, width=30)
        self.entry_busqueda.pack(side=tk.LEFT, padx=5)
        tk.Button(frame_busqueda, text="Filtrar", command=self.filtrar_eventos).pack(side=tk.LEFT)
        tk.Button(frame_busqueda, text="Limpiar", command=self.limpiar_busqueda).pack(side=tk.LEFT)

        # Lista de eventos
        self.lista_eventos = tk.Listbox(root, width=100, height=15)
        self.lista_eventos.pack(pady=10)
        self.actualizar_lista()

        # Botones principales
        frame_botones = tk.Frame(root)
        frame_botones.pack()

        tk.Button(frame_botones, text="Agregar Evento", command=self.agregar_evento).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Eliminar Evento", command=self.eliminar_evento).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Ver Detalles", command=self.ver_detalles).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Info Sala", command=self.ver_info_sala).grid(row=0, column=3, padx=5)

    def actualizar_lista(self, eventos=None):
        self.lista_eventos.delete(0, tk.END)
        eventos = eventos or self.scheduler.eventos
        eventos_ordenados = sorted(eventos, key=lambda ev: ev.inicio)

        for ev in eventos_ordenados:
            recursos_nombres = [self.scheduler.recursos[r].nombre for r in ev.recursos]
            recursos_texto = ", ".join(recursos_nombres)
            texto = f"{ev.id} - {ev.nombre} ({ev.inicio.strftime('%Y-%m-%d %H:%M')} - {ev.fin.strftime('%H:%M')}) | Recursos: {recursos_texto}"

            # Insertar evento en la lista
            self.lista_eventos.insert(tk.END, texto)

            # Verificar si el evento está en conflicto con otros
            try:
                self.scheduler.validar_conflictos(ev, ignorar_id=ev.id)
            except ValueError:
                # Si hay conflicto, colorear en rojo
                self.lista_eventos.itemconfig(tk.END, {'fg': 'red'})


    def filtrar_eventos(self):
        criterio = self.entry_busqueda.get().lower()
        if not criterio:
            self.actualizar_lista()
            return
        filtrados = []
        for ev in self.scheduler.eventos:
            recursos_nombres = [self.scheduler.recursos[r].nombre.lower() for r in ev.recursos]
            if criterio in ev.nombre.lower() or any(criterio in r for r in recursos_nombres):
                filtrados.append(ev)
        self.actualizar_lista(filtrados)

    def limpiar_busqueda(self):
        self.entry_busqueda.delete(0, tk.END)
        self.actualizar_lista()

    def agregar_evento(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Nuevo Evento")

        tk.Label(ventana, text="Nombre:").grid(row=0, column=0)
        entry_nombre = tk.Entry(ventana)
        entry_nombre.grid(row=0, column=1)

        tk.Label(ventana, text="Fecha:").grid(row=1, column=0)
        cal = Calendar(ventana, selectmode="day", date_pattern="yyyy-mm-dd")
        cal.grid(row=1, column=1)

        tk.Label(ventana, text="Hora inicio (HH:MM):").grid(row=2, column=0)
        spin_hora_inicio = tk.Spinbox(ventana, from_=0, to=23, width=5)
        spin_min_inicio = tk.Spinbox(ventana, from_=0, to=59, width=5)
        spin_hora_inicio.grid(row=2, column=1)
        spin_min_inicio.grid(row=2, column=2)

        tk.Label(ventana, text="Hora fin (HH:MM):").grid(row=3, column=0)
        spin_hora_fin = tk.Spinbox(ventana, from_=0, to=23, width=5)
        spin_min_fin = tk.Spinbox(ventana, from_=0, to=59, width=5)
        spin_hora_fin.grid(row=3, column=1)
        spin_min_fin.grid(row=3, column=2)

        tk.Label(ventana, text="Recursos:").grid(row=4, column=0)
        listbox_recursos = tk.Listbox(ventana, selectmode=tk.MULTIPLE, height=6, width=40)
        listbox_recursos.grid(row=4, column=1, columnspan=2)
        for r in self.recursos:
            listbox_recursos.insert(tk.END, f"{r.id} - {r.nombre}")

        def confirmar():
            try:
                nombre = entry_nombre.get()
                fecha = cal.get_date()
                hora_inicio = spin_hora_inicio.get().zfill(2)
                min_inicio = spin_min_inicio.get().zfill(2)
                hora_fin = spin_hora_fin.get().zfill(2)
                min_fin = spin_min_fin.get().zfill(2)

                inicio = f"{fecha}T{hora_inicio}:{min_inicio}:00"
                fin = f"{fecha}T{hora_fin}:{min_fin}:00"

                seleccionados = listbox_recursos.curselection()
                recursos_ids = [int(listbox_recursos.get(i).split(" - ")[0]) for i in seleccionados]

                nuevo = Evento(
                    id=len(self.scheduler.eventos)+1,
                    nombre=nombre,
                    inicio=inicio,
                    fin=fin,
                    recursos=recursos_ids
                )
                self.scheduler.agregar_evento(nuevo)
                guardar_datos(self.recursos, self.scheduler.eventos)
                self.actualizar_lista()
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(ventana, text="Confirmar", command=confirmar).grid(row=5, column=0, columnspan=2)

    def eliminar_evento(self):
        seleccion = self.lista_eventos.curselection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un evento para eliminar.")
            return
        id_evento = int(self.lista_eventos.get(seleccion[0]).split(" - ")[0])
        self.scheduler.eliminar_evento(id_evento)
        guardar_datos(self.recursos, self.scheduler.eventos)
        self.actualizar_lista()

    def ver_detalles(self):
        seleccion = self.lista_eventos.curselection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un evento para ver detalles.")
            return
        id_evento = int(self.lista_eventos.get(seleccion[0]).split(" - ")[0])
        evento = next(ev for ev in self.scheduler.eventos if ev.id == id_evento)
        recursos = [self.scheduler.recursos[r].nombre for r in evento.recursos]
        messagebox.showinfo("Detalles del Evento", f"Nombre: {evento.nombre}\nInicio: {evento.inicio}\nFin: {evento.fin}\nRecursos: {', '.join(recursos)}")

    def ver_info_sala(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Información de Salas")

        frame = tk.Frame(ventana)
        frame.pack(pady=10, padx=10)

        # Lista de salas
        listbox_salas = tk.Listbox(frame, width=40, height=10)
        listbox_salas.grid(row=0, column=0, padx=10)

        # Panel lateral para mostrar detalles
        text_info = tk.Text(frame, width=60, height=15, state=tk.DISABLED)
        text_info.grid(row=0, column=1, padx=10)

        # Insertar recursos en la lista
        for r in self.recursos:
            listbox_salas.insert(tk.END, f"{r.id} - {r.nombre}")

        # Función que actualiza el panel lateral al seleccionar
        def mostrar_info(event):
            seleccion = listbox_salas.curselection()
            if not seleccion:
                return
            recurso_id = int(listbox_salas.get(seleccion[0]).split(" - ")[0])
            recurso = self.scheduler.recursos[recurso_id]

            atributos = "\n".join([f"{k}: {v}" for k, v in recurso.atributos.items()])

            # Buscar eventos futuros que usan este recurso
            eventos_recurso = [
                ev for ev in self.scheduler.eventos if recurso_id in ev.recursos
            ]
            eventos_texto = "\n".join([
                f"- {ev.nombre} ({ev.inicio.strftime('%Y-%m-%d %H:%M')} - {ev.fin.strftime('%H:%M')})"
                for ev in sorted(eventos_recurso, key=lambda e: e.inicio)
            ]) or "No hay eventos programados."

            # Actualizar panel lateral
            text_info.config(state=tk.NORMAL)
            text_info.delete("1.0", tk.END)
            text_info.insert(tk.END, f"Nombre: {recurso.nombre}\n")
            text_info.insert(tk.END, f"Tipo: {recurso.tipo}\n\n")
            text_info.insert(tk.END, "Atributos:\n")
            text_info.insert(tk.END, atributos + "\n\n")
            text_info.insert(tk.END, "Eventos futuros:\n")
            text_info.insert(tk.END, eventos_texto)
            text_info.config(state=tk.DISABLED)

        # Vincular selección de la lista con actualización del panel
        listbox_salas.bind("<<ListboxSelect>>", mostrar_info)


# --- Ejecutar ---
if __name__ == "__main__":
    root = tk.Tk()
    app = PlanificadorGUI(root)
    root.mainloop()
