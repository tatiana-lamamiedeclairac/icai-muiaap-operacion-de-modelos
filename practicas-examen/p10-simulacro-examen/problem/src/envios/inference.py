"""Inferencia: de un EnvioEntrada validado a un PrediccionSalida validado (B4)."""
from envios.data.features import preparar_fila
from envios.model.cargador import ModeloCargado, cargar_modelo
from envios.schemas import EnvioEntrada, PrediccionSalida

UMBRAL_RIESGO = 0.35
UMBRAL_RETRASO = 0.65


def clasificar_nivel(probabilidad: float) -> str:
    """Devuelve "a_tiempo" si p < 0.35, "riesgo" si p < 0.65 y "retraso_probable" en el resto."""
    # TODO B4a
    if probabilidad < 0.35:
        return "a_tiempo"

    if probabilidad < 0.65:
        return "riesgo"

    else:
        return "retraso_probable"


def predecir(entrada: EnvioEntrada, modelo: ModeloCargado | None = None) -> PrediccionSalida:
    """Probabilidad de retraso y nivel. Si no se pasa `modelo`, se carga el de disco."""
    # TODO B4b: usa preparar_fila(...) con los datos de la entrada y la
    #   probabilidad de la clase 1 (retraso). Redondea a 4 decimales.
    if not modelo:
        modelo = cargar_modelo()

    datos = entrada.model_dump()

    fila = preparar_fila(datos)

    prediccion = modelo.modelo.predict_proba(fila)[0][1]

    pred = round(prediccion, 4)

    niv = clasificar_nivel(pred)

    return PrediccionSalida(
        probabilidad_retraso= pred,
        nivel= niv,
        version_modelo= modelo.version
    )