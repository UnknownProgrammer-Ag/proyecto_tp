import customtkinter as ctk
from typing import Callable, Dict

from frontend.config import COLORS


class LibroCard(ctk.CTkFrame):
    """Tarjeta de un libro: ID, nombre, ejemplares y acciones."""

    def __init__(
        self,
        master,
        libro: Dict,
        on_edit: Callable[[Dict], None],
        on_delete: Callable[[Dict], None],
    ):
        super().__init__(master, corner_radius=8, fg_color=COLORS["bg_card"])
        self.libro = libro

        self.lbl_info = ctk.CTkLabel(
            self,
            text=f"#{libro['id']}  {libro['nombre']}",
            anchor="w",
            font=ctk.CTkFont(size=14),
        )
        self.lbl_info.pack(side="left", padx=(15, 8), pady=10, fill="x", expand=True)

        # Ejemplares en verde si hay stock, ambar si esta en 0 (mismo criterio
        # que la vista de retiros).
        if libro["ejemplares"] > 0:
            texto_stock = f"Ejemplares: {libro['ejemplares']}"
            color_stock = COLORS["status_ok"]
        else:
            texto_stock = "Ejemplares: 0 (sin stock)"
            color_stock = COLORS["status_warn"]

        self.lbl_stock = ctk.CTkLabel(
            self,
            text=texto_stock,
            text_color=color_stock,
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.lbl_stock.pack(side="left", padx=8, pady=10)

        self.btn_delete = ctk.CTkButton(
            self,
            text="Eliminar",
            width=70,
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            command=lambda: on_delete(libro),
        )
        self.btn_delete.pack(side="right", padx=(5, 10), pady=8)

        self.btn_edit = ctk.CTkButton(
            self,
            text="Editar",
            width=70,
            fg_color=COLORS["info"],
            hover_color=COLORS["info_hover"],
            command=lambda: on_edit(libro),
        )
        self.btn_edit.pack(side="right", padx=5, pady=8)
