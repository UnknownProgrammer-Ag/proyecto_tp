import customtkinter as ctk
from tkinter import messagebox

from frontend.components.cards import LibroCard
from frontend.components.forms import LibroForm
from frontend.config import COLORS
from frontend.services.libro_service import LibroService


class LibroView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.form = LibroForm(self, on_save=self.handle_save)
        self.form.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        self.list_container = ctk.CTkFrame(self, corner_radius=10)
        self.list_container.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        header_frame = ctk.CTkFrame(self.list_container, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(
            header_frame,
            text="Catálogo de Libros",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(side="left")

        ctk.CTkButton(
            header_frame, text="Actualizar", width=90, command=self.load_libros
        ).pack(side="right")

        self.scroll_area = ctk.CTkScrollableFrame(self.list_container)
        self.scroll_area.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.load_libros()

    def load_libros(self):
        for widget in self.scroll_area.winfo_children():
            widget.destroy()

        libros, error = LibroService.get_all()
        if error:
            self.form.set_status(error, is_error=True)
            return

        if not libros:
            ctk.CTkLabel(
                self.scroll_area,
                text="No hay libros registrados.",
                text_color=COLORS["muted_text"],
            ).pack(pady=20)
            return

        for libro in libros:
            card = LibroCard(
                self.scroll_area,
                libro=libro,
                on_edit=self.form.populate,
                on_delete=self.handle_delete,
            )
            card.pack(fill="x", padx=5, pady=5)

    def handle_save(self, libro_id, nombre: str, ejemplares: int):
        if libro_id is None:
            _, error = LibroService.create(nombre, ejemplares)
            mensaje_ok = "Libro agregado correctamente."
        else:
            _, error = LibroService.update(libro_id, nombre, ejemplares)
            mensaje_ok = "Libro actualizado correctamente."

        if error:
            self.form.set_status(error, is_error=True)
            return

        self.form.set_status(mensaje_ok)
        self.form.clear()
        self.load_libros()

    def handle_delete(self, libro):
        confirmar = messagebox.askyesno(
            "Confirmar", f"¿Eliminar el libro '{libro['nombre']}' (#{libro['id']})?"
        )
        if not confirmar:
            return

        ok, error = LibroService.delete(libro["id"])
        if not ok:
            self.form.set_status(error or "Error al eliminar.", is_error=True)
            return

        self.form.set_status("Libro eliminado.")
        self.load_libros()

    def refresh(self):
        self.load_libros()
