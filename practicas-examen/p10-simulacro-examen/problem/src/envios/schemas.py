"""Contratos de entrada y salida del modelo (B1 y B2). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_KM_NACIONAL = 1500


class EnvioEntrada(BaseModel):
    """Datos de un envio."""

    # TODO B1: contrato de entrada (tabla del enunciado):
    #   - rechazar campos desconocidos;
    #   - los 6 campos con su tipo y sus rangos;
    #   - `transportista` normalizado (espacios y mayusculas) antes de validarlo;
    #   - regla entre campos: un envio NO internacional no puede superar
    #     MAX_KM_NACIONAL km. Mensaje: "Un envio nacional no puede superar 1500 km".
    model_config = ConfigDict(extra="forbid")

    distancia_km: float = Field(gt=0, le=5000)
    peso_kg: float = Field(gt=0, le=70)
    dias_prometidos: int = Field(ge=1, le=15)
    transportista: Literal["rapido", "estandar", "economico"]
    es_internacional: bool
    envios_en_cola: int = Field(ge=0, le=1000)

    @field_validator("transportista", mode="before")
    @classmethod
    def normalizar_transp(cls, value):
        return value.strip().lower()

    @model_validator(mode="after")
    def no_superar_km(self):
        if self.es_internacional == False and self.distancia_km > MAX_KM_NACIONAL:
            raise ValueError("Un envio nacional no puede superar 1500 km")
        return self


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    # TODO B2: probabilidad_retraso (0 a 1), nivel ("a_tiempo", "riesgo" o
    #   "retraso_probable") y version_modelo (texto).
    probabilidad_retraso: float = Field(ge=0, le=1)
    nivel: Literal["a_tiempo", "riesgo", "retraso_probable"]
    version_modelo: str
