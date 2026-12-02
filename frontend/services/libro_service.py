import requests
from typing import Dict, List, Optional, Tuple

from frontend.config import LIBROS_URL
from frontend.services.http_utils import error_detail


class LibroService:
    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{LIBROS_URL}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, error_detail(res, "Error cargando libros")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def get_by_id(libro_id: int) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            res = requests.get(f"{LIBROS_URL}/{libro_id}", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, error_detail(res, "Error cargando el libro")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def search_by_nombre(texto: str) -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(
                f"{LIBROS_URL}/search", params={"nombre": texto}, timeout=5
            )
            if res.status_code == 200:
                return res.json(), None
            if res.status_code == 422:
                return None, "Escribi al menos 1 caracter para buscar"
            return None, error_detail(res, "Error buscando libros")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def create(nombre: str, ejemplares: int) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            res = requests.post(
                f"{LIBROS_URL}/",
                json={"nombre": nombre, "ejemplares": ejemplares},
                timeout=5,
            )
            if res.status_code == 201:
                return res.json(), None
            if res.status_code == 422:
                return None, "Los ejemplares no pueden ser negativos"
            return None, error_detail(res, "Error creando el libro")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def update(
        libro_id: int, nombre: str, ejemplares: int
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            res = requests.put(
                f"{LIBROS_URL}/{libro_id}",
                json={"nombre": nombre, "ejemplares": ejemplares},
                timeout=5,
            )
            if res.status_code == 200:
                return res.json(), None
            return None, error_detail(res, "No se pudo actualizar el libro")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def delete(libro_id: int) -> Tuple[bool, Optional[str]]:
        try:
            res = requests.delete(f"{LIBROS_URL}/{libro_id}", timeout=5)
            if res.status_code == 200:
                return True, None
            return False, error_detail(res, "No se pudo eliminar el libro")
        except requests.exceptions.RequestException as e:
            return False, f"Sin conexion con el servidor: {e}"
