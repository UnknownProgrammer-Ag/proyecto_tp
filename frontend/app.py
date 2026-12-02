import customtkinter as ctk

from frontend.components.sidebar import AppSidebar
from frontend.config import (
    COLOR_THEME,
    MIN_WINDOW_SIZE,
    THEME_MODE,
    WINDOW_SIZE,
    WINDOW_TITLE,
)
from frontend.views.libro_view import LibroView
from frontend.views.retiro_view import RetiroView
from frontend.views.socio_view import SocioView

ctk.set_appearance_mode(THEME_MODE)
ctk.set_default_color_theme(COLOR_THEME)


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(*MIN_WINDOW_SIZE)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = AppSidebar(self, on_navigate=self.show_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.content_area = ctk.CTkFrame(self)
        self.content_area.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        # Una instancia por pantalla (se crean una sola vez)
        self.views = {
            "libros": LibroView(self.content_area),
            "socios": SocioView(self.content_area),
            "retiros": RetiroView(self.content_area),
        }

        self.show_view("libros")

    def show_view(self, view_name: str):
        # Se desmontan todas y se monta solo la elegida
        for view in self.views.values():
            view.pack_forget()

        self.sidebar.set_active_button(view_name)

        selected_view = self.views.get(view_name)
        if selected_view:
            selected_view.pack(fill="both", expand=True)
            # Cada vista recarga sus datos al entrar
            if hasattr(selected_view, "refresh"):
                selected_view.refresh()
