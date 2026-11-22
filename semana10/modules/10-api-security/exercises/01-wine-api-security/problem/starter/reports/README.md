# S10.7 — Informe de carga

Prueba de carga de la Wine Quality API protegida, realizada con Locust el 22 de noviembre de 2026.

## Cómo se ha medido

| Dato | Valor |
| --- | --- |
| Comando de la API | `uv run fastapi dev` (1 proceso) |
| Comando de Locust | `uv run --group load locust -f locustfile.py --headless -u 20 -r 5 -t 1m --host http://127.0.0.1:8000 --csv reports/s10` |
| Cliente usado | `front` |
| `rate_limit_per_minute` del cliente | 60 |
| Máquina | Windows — CPU: pendiente de completar |

Archivos generados por Locust: `s10_stats.csv`, `s10_failures.csv`, `s10_stats_history.csv` y `s10_exceptions.csv`.

## Resultados

| Endpoint | Peticiones | RPS | p50 (ms) | p95 (ms) | Fallos | % 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /v1/predictions` | 668 | 12,05 | 21 | 49 | 615 | 92,07 % |
| `/v1/predictions [422]` | 76 | 1,37 | 21 | 53 | 69 | — |
| `GET /health` | 89 | 1,60 | 14 | 42 | 0 | — |
| Aggregated | 833 | 15,02 | 20 | 49 | 684 | — |

El porcentaje de respuestas 429 en `POST /v1/predictions` se calcula como:

**% 429 = (615 / 668) × 100 = 92,07 %**

De las 76 peticiones enviadas con datos inválidos, 7 recibieron correctamente el código 422, mientras que las otras 69 recibieron un 429 por haber superado el límite de peticiones.

En total se realizaron 744 solicitudes al endpoint de predicciones, de las cuales 60 no fueron bloqueadas por el rate limiting y 684 recibieron un 429.

## Análisis (5–10 líneas)

La prueba se realizó con 20 usuarios simulados y una cuota de 60 peticiones por minuto para el cliente `front`.
Locust realizó 744 solicitudes de predicción, de las cuales 60 no fueron bloqueadas y 684 devolvieron un error 429.
El 92,07 % de las 668 predicciones válidas fue rechazado, un resultado coherente con el límite configurado.
La API procesó un total de 15,02 peticiones por segundo (RPS), mientras que las predicciones válidas registraron 12,05 RPS.
El endpoint `/health` presentó una latencia p50 de 14 ms y p95 de 42 ms, inferiores a los 21 ms y 49 ms de `/v1/predictions`.
Esta comparación debe interpretarse teniendo en cuenta que muchas peticiones de predicción devolvieron un 429 sin ejecutar el modelo.
Si utilizáramos dos workers, cada uno tendría su propio contador en memoria, por lo que el límite dejaría de aplicarse de forma global y podría permitirse aproximadamente el doble de peticiones.
Para medir la capacidad real del servicio, utilizaría un cliente de prueba con una cuota mucho más elevada, evitando que el rate limiting interfiera en los resultados.