# Costos del reviewer

Solo el uso del modelo varía; la infraestructura es una VM chica fija (sin cotizar).

## Supuestos

- Precios de lista, USD por 1M tokens (entrada / salida):
  - **A** (GLM-5.3): 1,40 / 4,40.
  - **B** (DeepSeek V4.1 Flash): 0,15 / 0,60 (horario valle; el doble en pico).
- Tamaño del diff por llamada: **S** 3k tokens (el del demo), **M** 10k, **L** 30k (tope de PR-Agent: 32k).
- Salida por llamada: A 1k, B 4k (medido: A 0,6–1k, B 1,2–6,2k).
- Cada MR: apertura + 2 pushes. Apertura = 4 llamadas (describe, review, improve ×2). Push = 3 (review, improve ×2).
- 5 MRs por equipo por día, 22 días hábiles.
- Medido en el demo: review A USD 0,0079 y B 0,0015. M y L son estimaciones por escala de tokens.

## Costo por MR (USD)

| Modelo | S | M | L |
|---|---|---|---|
| A | 0,09 | 0,18 | 0,46 |
| B | 0,03 | 0,04 | 0,07 |

## Costo mensual (USD, tamaño M)

| Equipos | MRs/mes | A | B |
|---|---|---|---|
| 1 | 110 | 20 | 4 |
| 5 | 550 | 101 | 21 |
| 10 | 1.100 | 202 | 43 |
| 20 | 2.200 | 405 | 86 |
| 50 | 5.500 | 1.012 | 214 |

Rango S–L a 10 equipos: A 95–510, B 31–76.

## Palancas

- **Modelo:** B cuesta ≈ 0,2× A en M. Con 10 equipos, la diferencia es de unos USD 160/mes.
- **Solo review:** describe e improve siguen activos y son ~70 % de las llamadas. Dejar solo `/review` (cambio de configuración, no aplicado) bajaría el costo por MR a ≈ 0,06 (A) y 0,01 (B) en M.
- **Modelo propio:** sin costo por token, pero con costo de GPU (a cotizar).
- **Tope:** definir un límite mensual en el proveedor; la propuesta sugiere USD 50 para el piloto.
