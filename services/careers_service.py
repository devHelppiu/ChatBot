"""
Servicio de carga de carreras.
Carga las carreras desde un API externo o desde el archivo JSON local.
"""

import json
import logging
from pathlib import Path

import requests

from config import Config

logger = logging.getLogger(__name__)

_careers_cache: list[dict] | None = None


def load_careers() -> list[dict]:
    """
    Carga las carreras disponibles.
    Primero intenta desde el API externo; si falla o no está configurado,
    carga desde el archivo JSON local.
    """
    global _careers_cache

    if _careers_cache is not None:
        return _careers_cache

    # Intentar desde API externo
    if Config.CAREERS_API_URL:
        try:
            response = requests.get(Config.CAREERS_API_URL, timeout=10)
            response.raise_for_status()
            data = response.json()
            if isinstance(data, list):
                _careers_cache = data
            else:
                _careers_cache = data.get("carreras", data)
            logger.info(
                f"Carreras cargadas desde API: {len(_careers_cache)} carreras"
            )
            return _careers_cache
        except Exception as e:
            logger.warning(f"Error cargando desde API, usando JSON local: {e}")

    # Cargar desde archivo local
    json_path = Path(__file__).parent.parent / "data" / "carreras.json"
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # El JSON puede ser una lista directa o un objeto con clave "carreras"
        if isinstance(data, list):
            _careers_cache = data
        else:
            _careers_cache = data.get("carreras", data)
        logger.info(f"Carreras cargadas desde JSON local: {len(_careers_cache)} carreras")
        return _careers_cache
    except Exception as e:
        logger.error(f"Error cargando carreras desde JSON local: {e}")
        return []


def reload_careers() -> list[dict]:
    """Fuerza la recarga de carreras (limpia caché)."""
    global _careers_cache
    _careers_cache = None
    return load_careers()


def get_careers_summary() -> str:
    """
    Genera un resumen compacto de todas las carreras para el prompt de IA.
    Solo incluye los campos esenciales para la recomendación,
    evitando sobrecargar el contexto del modelo.
    """
    careers = load_careers()
    lines = []
    for i, c in enumerate(careers, 1):
        universidad = c.get('universidad', 'No especificada')
        area = c.get('area', 'General')
        nivel = c.get('nivel_estudio') or 'No especificado'
        url = c.get('url', '')
        duracion = c.get('duracion', 'N/A')
        campo = c.get('campo_laboral', '')
        line = (
            f"{i}. {c['nombre']} | {universidad} | "
            f"{area} | {nivel} | {duracion} | "
            f"{campo[:80]} | {url}"
        )
        lines.append(line)
    return "\n".join(lines)
