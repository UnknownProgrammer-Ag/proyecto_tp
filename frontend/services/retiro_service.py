import requests
from typing import Dict, List, Optional, Tuple

from frontend.config import RETIROS_URL
from frontend.services.http_utils import error_detail


class RetiroService:
    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{RETIROS_URL}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, error_detail(res, "Error cargando retiros")
        except requests.exceptions.RequestException as e:
            return None, f"Sin conexion con el servidor: {e}"

    @staticmethod
    def create_retiro(socio_id: int, items: List[Dict]) -> Tuple[bool, Optional[str]]:
        try:
            res = requests.post(
                f"{RETIROS_URL}/",
                json={"socio_id": socio_id, "items": items},
                timeout=5,
            )
            if res.status_code == 201:
                return True, None
            return False, error_detail(res, "Error al registrar el retiro")
        except requests.exceptions.RequestException as e:
            return False, f"Sin conexion con el servidor: {e}"
