from fastapi import APIRouter, Depends  # noqa: F401 - pista para S10.3d

from wine_api.dependencies import RequestIdDep, SettingsDep  # noqa: F401
from wine_api.rate_limit import RateLimiterDep  # noqa: F401 - pista para S10.3d
from wine_api.schemas import ClientUsage, UsageResponse, ErrorResponse  # noqa: F401
from wine_api.security import require_scope


# TODO S10.3d: protege este router con el scope `admin` (a nivel de
# `APIRouter`, como en predicciones) y crea `GET /v1/admin/usage`:
# - devuelve `UsageResponse` (tipo de retorno, no `dict`) con un `ClientUsage`
#   por cliente configurado, ordenados por nombre: nombre, peticiones en la
#   ventana actual (`limiter.usage(...)`) y límite por minuto;
# - nunca incluyas la clave: ¿qué campo de `ClientConfig` NO debe salir?
# - añade `summary`, `response_description` y un docstring para /docs (los
#   tests de S9.3 lo exigen a toda operación).
# Comprobación: uv run pytest -q tests/test_s10_3_authorization.py
# TODO S10.6a: documenta también aquí los 401 y 403 con `ErrorResponse`.

router = APIRouter(
    prefix="/v1/admin",
    tags=["admin"],
    dependencies=[Depends(require_scope("admin"))],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "API key ausente o incorrecta.",
        },
        403: {
            "model": ErrorResponse,
            "description": "El cliente no tiene el scope admin.",
        },
    },
)


@router.get(
    "/usage",
    summary="Consultar el consumo de peticiones de los clientes",
    response_description="Consumo actual y límite de peticiones de cada cliente.",
)
def read_usage(
    settings: SettingsDep,
    limiter: RateLimiterDep,
    request_id: RequestIdDep,
) -> UsageResponse:
    """Devuelve el consumo de peticiones de cada cliente configurado.

    Solo los clientes con el scope admin pueden consultar esta información.
    Nunca se devuelven las API keys.
    """

    clients = [
        ClientUsage(
            client=name,
            requests_in_window=limiter.usage(name),
            limit=config.rate_limit_per_minute,
        )
        for name, config in sorted(settings.clients.items())
    ]

    return UsageResponse(
        clients=clients,
        request_id=request_id,
    )
