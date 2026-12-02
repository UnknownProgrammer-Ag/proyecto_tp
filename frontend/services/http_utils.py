import requests


def error_detail(response: requests.Response, default: str) -> str:
    try:
        data = response.json()
    except ValueError:
        return default

    if not isinstance(data, dict):
        return default

    detail = data.get("detail", default)
    return detail if isinstance(detail, str) else default
