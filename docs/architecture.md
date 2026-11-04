# Arquitectura y flujo

```mermaid
sequenceDiagram
    participant U as Dev
    participant G as GitLab
    participant A as Reviewer (PR-Agent)
    participant M as Modelo LLM
    U->>G: Abre MR (feature → master)
    G->>A: Webhook POST /webhook (evento MR + secreto)
    A->>A: Valida secreto, ignora eventos del propio bot
    A->>G: Lee el diff (token del bot)
    A->>M: Diff + contexto
    M-->>A: Review
    A->>G: Comenta en el MR como "DEIM AI Reviewer"
```

## Piezas

| Pieza | Función |
|---|---|
| Webhook (uno por proyecto) | Avisa a la URL del reviewer cuando hay un MR o comentario. Lleva un secreto compartido. |
| Usuario bot (Developer) | Credencial con la que el reviewer lee código y comenta. No puede mergear ni aprobar. |
| Reviewer (PR-Agent) | Recibe el aviso, pide el diff, consulta al modelo y publica. No guarda datos. |
| Modelo LLM | Intercambiable por configuración (un proveedor o uno propio). |

Sin webhook en un proyecto, el reviewer no se entera de nada.

## Flujo del dev

- **Automático:** al abrir un MR (no borrador) y en cada push, el reviewer comenta solo.
- **Manual:** comentario que empieza con `/review`. Un texto sin `/` se ignora.

## Alta de un proyecto

1. Agregar el nombre a `EXTRA_PROJECTS` en `scripts/bootstrap.sh`.
2. Ejecutar `./scripts/bootstrap.sh`. Crea el webhook y suma al bot como Developer (idempotente).
