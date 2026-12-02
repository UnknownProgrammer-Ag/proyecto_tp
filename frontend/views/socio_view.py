import customtkinter as ctk
from tkinter import messagebox

from frontend.config import COLORS
from frontend.services.socio_service import SocioService


class SocioView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self._construir_formulario()
        self._construir_listado()

        self.load_socios()

    def _construir_formulario(self):
        self.form_frame = ctk.CTkFrame(self, corner_radius=10)
        self.form_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.form_frame,
            text="Nuevo Socio",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(padx=20, pady=(20, 15))

        self.txt_legajo = ctk.CTkEntry(
            self.form_frame, placeholder_text="Legajo (4 a 8 dígitos)"
        )
        self.txt_legajo.pack(padx=20, pady=6, fill="x")

        self.txt_nombre = ctk.CTkEntry(
            self.form_frame, placeholder_text="Nombre completo"
        )
        self.txt_nombre.pack(padx=20, pady=6, fill="x")

        self.txt_email = ctk.CTkEntry(
            self.form_frame, placeholder_text="Correo electrónico (opcional)"
        )
        self.txt_email.pack(padx=20, pady=6, fill="x")

        self.txt_phone = ctk.CTkEntry(
            self.form_frame, placeholder_text="Teléfono (opcional)"
        )
        self.txt_phone.pack(padx=20, pady=6, fill="x")

        self.btn_guardar = ctk.CTkButton(
            self.form_frame,
            text="Agregar Socio",
            command=self.save_socio,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        )
        self.btn_guardar.pack(padx=20, pady=(15, 10), fill="x")

        self.status_lbl = ctk.CTkLabel(
            self.form_frame, text="", wraplength=240, justify="left"
        )
        self.status_lbl.pack(padx=20, pady=(0, 15))

    def _construir_listado(self):
        self.list_frame = ctk.CTkFrame(self, corner_radius=10)
        self.list_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.list_frame,
            text="Lista de Socios",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(anchor="w", padx=15, pady=15)

        self.scroll = ctk.CTkScrollableFrame(self.list_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def load_socios(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()

        socios, error = SocioService.get_all()
        if error:
            self._set_status(error, is_error=True)
            return

        if not socios:
            ctk.CTkLabel(
                self.scroll,
                text="No hay socios registrados.",
                text_color=COLORS["muted_text"],
            ).pack(anchor="w", pady=10)
            return

        for socio in socios:
            self._crear_card(socio)

    def _crear_card(self, socio):
        card = ctk.CTkFrame(self.scroll, corner_radius=8, fg_color=COLORS["bg_card"])
        card.pack(fill="x", padx=5, pady=5)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=8)

        ctk.CTkLabel(
            info,
            text=f"#{socio['id']} — {socio['nombre']} (legajo {socio['legajo']})",
            anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w")

        contacto = (
            " | ".join(dato for dato in (socio["email"], socio["phone"]) if dato)
            or "Sin datos de contacto"
        )
        ctk.CTkLabel(
            info,
            text=contacto,
            anchor="w",
            text_color=COLORS["muted_text"],
            font=ctk.CTkFont(size=11),
        ).pack(anchor="w")

        if socio["suspendido"]:
            estado, color = "SUSPENDIDO", COLORS["status_warn"]
        else:
            estado, color = "HABILITADO", COLORS["status_ok"]

        ctk.CTkLabel(
            card,
            text=estado,
            text_color=color,
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            card,
            text="Eliminar",
            width=70,
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            command=lambda s=socio: self.delete_socio(s),
        ).pack(side="right", padx=(4, 10), pady=8)

        if socio["suspendido"]:
            texto, color, hover = (
                "Reactivar",
                COLORS["success"],
                COLORS["success_hover"],
            )
        else:
            texto, color, hover = (
                "Suspender",
                COLORS["status_warn"],
                COLORS["cancel_hover"],
            )

        ctk.CTkButton(
            card,
            text=texto,
            width=80,
            fg_color=color,
            hover_color=hover,
            command=lambda s=socio: self.toggle_suspendido(s),
        ).pack(side="right", padx=4, pady=8)

    def save_socio(self):
        legajo = self.txt_legajo.get().strip()
        nombre = self.txt_nombre.get().strip()
        email = self.txt_email.get().strip()
        phone = self.txt_phone.get().strip()

        if not legajo:
            self._set_status("El legajo es obligatorio", is_error=True)
            return
        if not legajo.isdigit() or not (4 <= len(legajo) <= 8):
            self._set_status("El legajo debe tener entre 4 y 8 dígitos", is_error=True)
            return
        if not nombre:
            self._set_status("El nombre es obligatorio", is_error=True)
            return

        socio, error = SocioService.create(legajo, nombre, email, phone)
        if error:
            self._set_status(error, is_error=True)
            return

        self._set_status(
            f"Socio {socio['nombre']} creado correctamente", is_error=False
        )
        for entry in (self.txt_legajo, self.txt_nombre, self.txt_email, self.txt_phone):
            entry.delete(0, "end")
        self.load_socios()

    def toggle_suspendido(self, socio):
        nuevo_estado = not socio["suspendido"]
        actualizado, error = SocioService.set_suspendido(socio["id"], nuevo_estado)

        if error:
            self._set_status(error, is_error=True)
            return

        accion = "suspendido" if actualizado["suspendido"] else "reactivado"
        self._set_status(f"Socio {actualizado['nombre']} {accion}", is_error=False)
        self.load_socios()

    def delete_socio(self, socio):
        confirmar = messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar al socio {socio['nombre']} (legajo {socio['legajo']})?",
        )
        if not confirmar:
            return

        ok, error = SocioService.delete(socio["id"])
        if not ok:
            # Ej: el backend responde 400 si el socio tiene retiros
            self._set_status(error, is_error=True)
            return

        self._set_status("Socio eliminado", is_error=False)
        self.load_socios()

    def _set_status(self, texto, is_error=False):
        self.status_lbl.configure(
            text=texto,
            text_color=COLORS["status_err"] if is_error else COLORS["status_ok"],
        )

    def refresh(self):
        self.load_socios()
