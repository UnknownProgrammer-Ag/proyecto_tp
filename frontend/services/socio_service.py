import requests
from typing import Dict, List, Optional, Tuple

from frontend.config import SOCIOS_URL
from frontend.services.http_utils import error_detail


class SocioService:
    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{SOCIOS_URL}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, error_detail(res, "Error cargando socios")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def search_by_legajo(legajo: str) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            res = requests.get(
                f"{SOCIOS_URL}/search", params={"legajo": legajo}, timeout=5
            )
            if res.status_code == 200:
                return res.json(), None
            if res.status_code == 404:
                return None, error_detail(
                    res, f"No existe un socio con legajo {legajo}"
                )
            if res.status_code == 422:
                return None, "El legajo debe tener entre 4 y 8 digitos"
            return None, error_detail(res, "Error buscando el socio")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def create(
        legajo: str, nombre: str, email: str = "", phone: str = ""
    ) -> Tuple[Optional[Dict], Optional[str]]:
        payload = {
            "legajo": legajo,
            "nombre": nombre,
            "email": email or None,
            "phone": phone or None,
        }
        try:
            res = requests.post(f"{SOCIOS_URL}/", json=payload, timeout=5)
            if res.status_code == 201:
                return res.json(), None
            if res.status_code == 422:
                return None, "Revisa el legajo (4 a 8 digitos) y el nombre"
            return None, error_detail(res, "Error creando el socio")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def set_suspendido(
        socio_id: int, suspendido: bool
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            res = requests.patch(
                f"{SOCIOS_URL}/{socio_id}/suspender",
                json={"suspendido": suspendido},
                timeout=5,
            )
            if res.status_code == 200:
                return res.json(), None
            return None, error_detail(res, "No se pudo cambiar el estado del socio")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def delete(socio_id: int) -> Tuple[bool, Optional[str]]:
        try:
            res = requests.delete(f"{SOCIOS_URL}/{socio_id}", timeout=5)
            if res.status_code == 200:
                return True, None
            return False, error_detail(res, "No se pudo eliminar el socio")
        except requests.exceptions.RequestException as e:
            return False, f"Sin conexion con el servidor: {e}"
