import customtkinter as ctk
from typing import Callable, Dict, Optional

from frontend.config import COLORS


class LibroForm(ctk.CTkFrame):
    def __init__(self, master, on_save: Callable[[Optional[int], str, int], None]):
        super().__init__(master, corner_radius=10)
        self.on_save = on_save
        self.current_editing_id: Optional[int] = None

        self.title_lbl = ctk.CTkLabel(
            self, text="Datos del Libro", font=ctk.CTkFont(size=18, weight="bold")
        )
        self.title_lbl.pack(padx=20, pady=(20, 15))

        self.txt_nombre = ctk.CTkEntry(self, placeholder_text="Nombre del libro")
        self.txt_nombre.pack(padx=20, pady=8, fill="x")

        self.txt_ejemplares = ctk.CTkEntry(
            self, placeholder_text="Ejemplares disponibles (0 o más)"
        )
        self.txt_ejemplares.pack(padx=20, pady=8, fill="x")

        self.btn_save = ctk.CTkButton(
            self,
            text="Agregar Libro",
            command=self._handle_save,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        )
        self.btn_save.pack(padx=20, pady=(15, 5), fill="x")

        self.btn_cancel = ctk.CTkButton(
            self,
            text="Cancelar Edición",
            command=self.clear,
            fg_color=COLORS["cancel"],
            hover_color=COLORS["cancel_hover"],
        )

        self.status_lbl = ctk.CTkLabel(
            self,
            text="",
            text_color=COLORS["status_ok"],
            wraplength=240,
            justify="left",
        )
        self.status_lbl.pack(padx=20, pady=12)

    def _handle_save(self):
        nombre = self.txt_nombre.get().strip()
        ejemplares_raw = self.txt_ejemplares.get().strip()

        if not nombre:
            self.set_status("El nombre del libro es obligatorio.", is_error=True)
            return

        if not ejemplares_raw:
            self.set_status("Ingresá los ejemplares (puede ser 0).", is_error=True)
            return

        try:
            ejemplares = int(ejemplares_raw)
        except ValueError:
            self.set_status("Los ejemplares deben ser un número entero.", is_error=True)
            return

        if ejemplares < 0:
            self.set_status("Los ejemplares no pueden ser negativos.", is_error=True)
            return

        self.on_save(self.current_editing_id, nombre, ejemplares)

    def populate(self, libro: Dict):
        self.current_editing_id = libro["id"]

        self.txt_nombre.delete(0, "end")
        self.txt_nombre.insert(0, libro["nombre"])

        self.txt_ejemplares.delete(0, "end")
        self.txt_ejemplares.insert(0, str(libro["ejemplares"]))

        self.btn_save.configure(text="Guardar Cambios", fg_color=COLORS["success"])
        self.btn_cancel.pack(padx=20, pady=(5, 0), fill="x")
        self.set_status(f"Modificando libro #{libro['id']}")

    def clear(self):
        self.current_editing_id = None
        self.txt_nombre.delete(0, "end")
        self.txt_ejemplares.delete(0, "end")
        self.btn_save.configure(text="Agregar Libro", fg_color=COLORS["primary"])
        self.btn_cancel.pack_forget()

    def set_status(self, text: str, is_error: bool = False):
        self.status_lbl.configure(
            text=text,
            text_color=COLORS["status_err"] if is_error else COLORS["status_ok"],
        )
