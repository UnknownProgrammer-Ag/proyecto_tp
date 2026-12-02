import customtkinter as ctk
from tkinter import messagebox

from frontend.config import COLORS
from frontend.services.libro_service import LibroService
from frontend.services.retiro_service import RetiroService
from frontend.services.socio_service import SocioService

# Misma regla que el Model (app/models/retiro.py)
MAX_EJEMPLARES_POR_LIBRO = 2


class RetiroView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # ---- Estado de la vista ----
        self.socio_fijado = None
        self.libro_fijado = None
        self.detalle = []  # [{"libro_id", "nombre", "ejemplares"}]

        self._construir_panel_retiro()
        self._construir_panel_historial()

        self.load_history()

    # ------------------------------------------------------------------
    # Construccion de la interfaz
    # ------------------------------------------------------------------
    def _construir_panel_retiro(self):
        self.panel = ctk.CTkScrollableFrame(
            self,
            corner_radius=10,
            label_text="Nuevo Retiro",
            label_font=ctk.CTkFont(size=18, weight="bold"),
        )
        self.panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.panel,
            text="1. Buscá el socio por legajo",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(5, 2))

        fila_socio = ctk.CTkFrame(self.panel, fg_color="transparent")
        fila_socio.pack(fill="x", padx=10, pady=(2, 4))

        self.txt_legajo = ctk.CTkEntry(fila_socio, placeholder_text="Legajo (ej: 1001)")
        self.txt_legajo.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.txt_legajo.bind("<Return>", self.search_socio)

        self.btn_buscar_socio = ctk.CTkButton(
            fila_socio, text="Buscar", width=80, command=self.search_socio
        )
        self.btn_buscar_socio.pack(side="right")

        self.lbl_socio = ctk.CTkLabel(
            self.panel, text="", anchor="w", justify="left", wraplength=250
        )
        self.lbl_socio.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(
            self.panel,
            text="2. Buscá el libro por nombre",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(5, 2))

        fila_libro = ctk.CTkFrame(self.panel, fg_color="transparent")
        fila_libro.pack(fill="x", padx=10, pady=(2, 4))

        self.txt_busqueda_libro = ctk.CTkEntry(
            fila_libro, placeholder_text="Parte del nombre (ej: cien)"
        )
        self.txt_busqueda_libro.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.txt_busqueda_libro.bind("<Return>", self.search_libros)

        self.btn_buscar_libro = ctk.CTkButton(
            fila_libro, text="Buscar", width=80, command=self.search_libros
        )
        self.btn_buscar_libro.pack(side="right")

        self.results_frame = ctk.CTkFrame(self.panel, fg_color="transparent")
        self.results_frame.pack(fill="x", padx=10)

        self.lbl_libro = ctk.CTkLabel(
            self.panel, text="", anchor="w", justify="left", wraplength=250
        )
        self.lbl_libro.pack(fill="x", padx=12, pady=(0, 6))

        self.txt_cantidad = ctk.CTkEntry(
            self.panel, placeholder_text=f"Cantidad (máx. {MAX_EJEMPLARES_POR_LIBRO})"
        )
        self.txt_cantidad.pack(fill="x", padx=10, pady=(2, 4))

        self.btn_agregar = ctk.CTkButton(
            self.panel,
            text="Agregar al detalle",
            command=self.add_to_detalle,
            fg_color=COLORS["info"],
        )
        self.btn_agregar.pack(fill="x", padx=10, pady=4)

        self.lbl_aviso = ctk.CTkLabel(
            self.panel, text="", anchor="w", justify="left", wraplength=250
        )
        self.lbl_aviso.pack(fill="x", padx=12, pady=(0, 2))

        ctk.CTkLabel(
            self.panel,
            text="Detalle del retiro",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(5, 2))

        self.txt_detalle = ctk.CTkTextbox(self.panel, height=90)
        self.txt_detalle.pack(fill="x", padx=10, pady=(2, 4))
        self.txt_detalle.configure(state="disabled")

        self.btn_vaciar = ctk.CTkButton(
            self.panel,
            text="Vaciar detalle",
            height=26,
            fg_color=COLORS["cancel"],
            hover_color=COLORS["cancel_hover"],
            command=self.clear_detalle,
        )
        self.btn_vaciar.pack(fill="x", padx=10, pady=(0, 4))

        self.lbl_total = ctk.CTkLabel(
            self.panel,
            text="Total: 0 ejemplares",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.lbl_total.pack(padx=10, pady=4)

        self.btn_confirmar = ctk.CTkButton(
            self.panel,
            text="Confirmar Retiro",
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            command=self.process_retiro,
            state="disabled",
        )
        self.btn_confirmar.pack(fill="x", padx=10, pady=(4, 10))

    def _construir_panel_historial(self):
        self.history_frame = ctk.CTkFrame(self, corner_radius=10)
        self.history_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.history_frame,
            text="Registro de Retiros",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(anchor="w", padx=15, pady=15)

        self.scroll = ctk.CTkScrollableFrame(self.history_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def search_socio(self, event=None):
        legajo = self.txt_legajo.get().strip()

        if not legajo:
            self._error_socio("Ingresá un legajo para buscar")
            return
        if not legajo.isdigit() or not (4 <= len(legajo) <= 8):
            self._error_socio("El legajo debe tener entre 4 y 8 dígitos")
            return

        socio, error = SocioService.search_by_legajo(legajo)
        if error:
            self._error_socio(error)
            return

        self._fijar_socio(socio)

    def _fijar_socio(self, socio):
        self.socio_fijado = socio
        self._aviso("")

        if socio["suspendido"]:
            marca, estado, color = "⚠", "SUSPENDIDO", COLORS["status_warn"]
        else:
            marca, estado, color = "✓", "HABILITADO", COLORS["status_ok"]

        texto = (
            f"{marca} Socio #{socio['id']} — {socio['nombre']}\n"
            f"Legajo {socio['legajo']} — {estado}"
        )
        self.lbl_socio.configure(text=texto, text_color=color)

        if socio["suspendido"]:
            self._aviso(
                "Socio suspendido: podés cargar libros, pero no confirmar el retiro",
                "warn",
            )
        self._actualizar_botones()

    def _error_socio(self, mensaje):
        self.socio_fijado = None
        self.lbl_socio.configure(text=f"✗ {mensaje}", text_color=COLORS["status_err"])
        self._actualizar_botones()

    def _limpiar_socio(self):
        self.socio_fijado = None
        self.lbl_socio.configure(text="", text_color=COLORS["muted_text"])
        self._actualizar_botones()

    def search_libros(self, event=None):
        texto = self.txt_busqueda_libro.get().strip()

        self.libro_fijado = None

        if not texto:
            self._limpiar_resultados()
            self.lbl_libro.configure(
                text="✗ Escribí al menos una parte del nombre",
                text_color=COLORS["status_err"],
            )
            return

        libros, error = LibroService.search_by_nombre(texto)
        if error:
            self._limpiar_resultados()
            self.lbl_libro.configure(text=f"✗ {error}", text_color=COLORS["status_err"])
            return

        if not libros:
            self._limpiar_resultados()
            self.lbl_libro.configure(
                text=f"✗ No se encontraron libros con '{texto}'",
                text_color=COLORS["status_err"],
            )
            return

        if len(libros) == 1:
            self._limpiar_resultados()
            self._fijar_libro(libros[0])
            return

        self._render_resultados(libros)

    def _render_resultados(self, libros):
        """Varios resultados: listado para elegir (no un desplegable)."""
        self._limpiar_resultados()
        self.lbl_libro.configure(
            text=f"{len(libros)} resultados: elegí un libro",
            text_color=COLORS["muted_text"],
        )

        for libro in libros:
            fila = ctk.CTkFrame(self.results_frame, fg_color=COLORS["bg_card"])
            fila.pack(fill="x", pady=2)

            ctk.CTkLabel(
                fila,
                text=(
                    f"#{libro['id']} — {libro['nombre']} — "
                    f"Ejemplares: {libro['ejemplares']}"
                ),
                anchor="w",
            ).pack(side="left", padx=8, pady=6, fill="x", expand=True)

            ctk.CTkButton(
                fila,
                text="Elegir",
                width=60,
                command=lambda l=libro: self._elegir_libro(l),
            ).pack(side="right", padx=6, pady=6)

    def _elegir_libro(self, libro):
        self._limpiar_resultados()
        self._fijar_libro(libro)

    def _fijar_libro(self, libro):
        self.libro_fijado = libro

        if libro["ejemplares"] > 0:
            marca, color = "✓", COLORS["status_ok"]
        else:
            marca, color = "⚠", COLORS["status_warn"]

        self.lbl_libro.configure(
            text=(
                f"{marca} Libro #{libro['id']} — {libro['nombre']}\n"
                f"Ejemplares disponibles: {libro['ejemplares']}"
            ),
            text_color=color,
        )
        self.txt_cantidad.delete(0, "end")
        self.txt_cantidad.focus_set()

    def _limpiar_libro(self):
        self.libro_fijado = None
        self.lbl_libro.configure(text="", text_color=COLORS["muted_text"])

    def _limpiar_resultados(self):
        for widget in self.results_frame.winfo_children():
            widget.destroy()

    def add_to_detalle(self):
        if not self.libro_fijado:
            self._aviso("Primero buscá y fijá un libro", "err")
            return

        libro = self.libro_fijado
        cantidad_texto = self.txt_cantidad.get().strip()

        if not cantidad_texto.isdigit():
            self._aviso("Ingresá una cantidad numérica", "err")
            return

        cantidad = int(cantidad_texto)

        if cantidad < 1:
            self._aviso("La cantidad debe ser al menos 1", "err")
            return
        if cantidad > libro["ejemplares"]:
            if libro["ejemplares"] >= MAX_EJEMPLARES_POR_LIBRO:
                messagebox.showwarning(
                    "Máximo de ejemplares",
                    f"Máximo {MAX_EJEMPLARES_POR_LIBRO} ejemplares por libro",
                    parent=self,
                )
            else:
                messagebox.showerror(
                    "Ejemplares insuficientes",
                    f"Solo hay {libro['ejemplares']} ejemplares disponibles de '{libro['nombre']}'",
                    parent=self,
                )
            return
        if cantidad > MAX_EJEMPLARES_POR_LIBRO:
            messagebox.showwarning(
                "Máximo de ejemplares",
                f"Máximo {MAX_EJEMPLARES_POR_LIBRO} ejemplares por libro",
                parent=self,
            )
            return
        if any(item["libro_id"] == libro["id"] for item in self.detalle):
            self._aviso("Ese libro ya está en el detalle", "err")
            return

        self.detalle.append(
            {
                "libro_id": libro["id"],
                "nombre": libro["nombre"],
                "ejemplares": cantidad,
            }
        )
        self.update_detalle_display()
        self._aviso(f"'{libro['nombre']}' agregado al detalle", "ok")

        self._limpiar_libro()
        self._limpiar_resultados()
        self.txt_busqueda_libro.delete(0, "end")
        self.txt_cantidad.delete(0, "end")

    def clear_detalle(self):
        self.detalle.clear()
        self.update_detalle_display()
        self._aviso("Detalle vaciado", "info")

    def update_detalle_display(self):
        self.txt_detalle.configure(state="normal")
        self.txt_detalle.delete("1.0", "end")

        total = 0
        if not self.detalle:
            self.txt_detalle.insert("end", "Sin libros cargados.\n")
        for item in self.detalle:
            self.txt_detalle.insert("end", f"{item['nombre']}  x{item['ejemplares']}\n")
            total += item["ejemplares"]

        self.txt_detalle.configure(state="disabled")
        self.lbl_total.configure(text=f"Total: {total} ejemplares")
        self._actualizar_botones()

    def _actualizar_botones(self):
        puede_confirmar = (
            self.socio_fijado is not None
            and not self.socio_fijado["suspendido"]
            and len(self.detalle) > 0
        )
        self.btn_confirmar.configure(state="normal" if puede_confirmar else "disabled")

    def process_retiro(self):
        if not self.socio_fijado:
            messagebox.showwarning(
                "Atención", "Primero buscá y fijá un socio por legajo"
            )
            return
        if self.socio_fijado["suspendido"]:
            messagebox.showwarning(
                "Atención", "El socio está suspendido y no puede retirar"
            )
            return
        if not self.detalle:
            messagebox.showwarning("Atención", "El detalle está vacío")
            return

        items = [
            {"libro_id": item["libro_id"], "ejemplares": item["ejemplares"]}
            for item in self.detalle
        ]

        ok, error = RetiroService.create_retiro(self.socio_fijado["id"], items)
        if not ok:
            messagebox.showerror("No se pudo registrar el retiro", error)
            return

        messagebox.showinfo("Éxito", "Retiro registrado correctamente")
        self.detalle.clear()
        self.update_detalle_display()
        self._limpiar_libro()
        self._limpiar_resultados()
        self.txt_busqueda_libro.delete(0, "end")
        self._aviso(
            "Retiro registrado. Podés cargar otro detalle para el mismo socio.", "ok"
        )
        self.load_history()

    def load_history(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()

        retiros, error = RetiroService.get_all()
        if error:
            ctk.CTkLabel(self.scroll, text=error, text_color=COLORS["status_err"]).pack(
                anchor="w", pady=10
            )
            return

        if not retiros:
            ctk.CTkLabel(
                self.scroll,
                text="Todavía no hay retiros registrados.",
                text_color=COLORS["muted_text"],
            ).pack(anchor="w", pady=10)
            return

        for retiro in retiros:
            card = ctk.CTkFrame(
                self.scroll, corner_radius=8, fg_color=COLORS["bg_card"]
            )
            card.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(
                card,
                text=(
                    f"Retiro #{retiro['id']} | "
                    f"{retiro['socio_nombre']} (legajo {retiro['socio_legajo']}) | "
                    f"{retiro['fecha']} | Total: {retiro['total']} ejemplares"
                ),
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).pack(anchor="w", padx=10, pady=(8, 4))

            detalle_texto = " | ".join(
                f"{item['libro_nombre']} (x{item['ejemplares']})"
                for item in retiro["items"]
            )
            ctk.CTkLabel(
                card,
                text=f"Detalle: {detalle_texto}",
                text_color=COLORS["muted_text"],
                font=ctk.CTkFont(size=12),
                anchor="w",
            ).pack(anchor="w", padx=10, pady=(0, 8))

    def _aviso(self, texto, tipo="info"):
        colores = {
            "ok": COLORS["status_ok"],
            "err": COLORS["status_err"],
            "warn": COLORS["status_warn"],
            "info": COLORS["muted_text"],
        }
        self.lbl_aviso.configure(
            text=texto, text_color=colores.get(tipo, COLORS["muted_text"])
        )

    def refresh(self):
        self.load_history()
