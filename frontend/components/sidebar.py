import customtkinter as ctk

from frontend.config import COLORS


class AppSidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate):
        super().__init__(master, width=200, corner_radius=0)
        self.on_navigate = on_navigate
        self.buttons = {}

        ctk.CTkLabel(
            self, text="Menú", font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10))

        # Las claves coinciden con self.views en MainWindow
        nav_items = [
            ("Libros", "libros"),
            ("Socios", "socios"),
            ("Retiros", "retiros"),
        ]

        for texto, clave in nav_items:
            boton = ctk.CTkButton(
                self,
                text=texto,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                anchor="w",
                command=lambda k=clave: self.on_navigate(k),
            )
            boton.pack(fill="x", padx=10, pady=5)
            self.buttons[clave] = boton

    def set_active_button(self, view_name: str):
        for clave, boton in self.buttons.items():
            if clave == view_name:
                boton.configure(fg_color=COLORS["primary"])
            else:
                boton.configure(fg_color="transparent")
