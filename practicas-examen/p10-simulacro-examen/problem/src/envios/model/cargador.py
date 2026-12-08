"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version"} (B3)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from envios.config import RUTA_MODELO
from envios.data.features import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str

@lru_cache
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO B3:
    #   - el modelo se carga una sola vez y se reutiliza;
    #   - si el fichero no existe: FileNotFoundError que diga como generarlo
    #     ("uv run entrenar");
    #   - si el payload no es un dict con CLAVES_PAYLOAD, o sus variables no son
    #     exactamente VARIABLES: ModeloIncompatible;
    #   - devuelve ModeloCargado(modelo=..., version=...).
    
    if not ruta.exists():
        raise FileNotFoundError("Genera el modelo con uv run entrenar")

    model = joblib.load(ruta)

    if not isinstance(model, dict):
        raise ModeloIncompatible("El modelo no es compatible")

    if model.keys() != CLAVES_PAYLOAD or model["variables"] != VARIABLES:
        raise ModeloIncompatible("El modelo no es compatible")

    return ModeloCargado(
        modelo = model["modelo"],
        version = model["version"]
    )
