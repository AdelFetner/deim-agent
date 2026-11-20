# Contribución a PR-Agent: i18n de los textos fijos

Documento de arranque para un equipo de subagentes. Datos verificados al 2026-11-04.

## 1. Objetivo

Contribuir a `The-PR-Agent/pr-agent` (MIT) una función de i18n: que los textos fijos de los comentarios (etiquetas, encabezados, pies) salgan en el idioma de `response_language`, no solo el texto del modelo. El producto no debe ser centrado en inglés.

Entregable: un issue de propuesta y, si lo aceptan, uno o más PRs enfocados.

## 2. Orden de trabajo (no saltear)

1. **Fase 0, investigación.** Antes de diseñar nada, ver cómo resuelven i18n otros proyectos open source de agentes y herramientas parecidas. Seguir patrones comunes solo si son buenos y estándar de la industria (ver §5).
2. **Fase 1, diseño.** Propuesta escrita y issue en el repo upstream. Esperar respuesta de los mantenedores antes de escribir código grande.
3. **Fase 2, implementación.** PR chico y enfocado (ver §6).

## 3. Hallazgos

### Estado de PR-Agent

- `response_language` (por defecto `en-US`) solo agrega una instrucción al prompt. Traduce el texto que genera el modelo. La documentación del proyecto lo aclara: las etiquetas fijas siguen en inglés.
- Hay tres títulos configurables: `pr_reviewer.review_heading`, `pr_code_suggestions.suggestions_heading`, `pr_questions.ask_heading`.
- No existe catálogo de textos, ni `gettext`, ni función de traducción. Los textos están escritos dentro del código.
- Las etiquetas de GitLab y GitHub (`Review effort 2/5`, `Possible security concern`) las genera el código y no se pueden traducir.

### Antecedentes en el repo

Búsqueda por palabras clave en la API pública de GitHub; puede haber algo no encontrado. **No hay ningún issue ni PR que pida traducir los textos fijos.**

| Referencia | Qué dice |
|---|---|
| Issue #822 (2024) | "¿Cambiar el idioma?" Respuesta: usar `extra_instructions`. |
| Issue #1503 → PR #1579 (feb 2025) | Nace `response_language`, "para traducir el texto dinámico". |
| PR #1745, #1871, #4645 (nov 2026) | Arreglos del mecanismo (instrucciones duplicadas, alcance por comando). |
| Issue #2038 → PR #2797, #2820 (ago 2026) | Títulos configurables con una marca oculta de identidad. Es el precedente de diseño más cercano. |
| Issue #1751 | Documentación traducida. No trata los textos. |

### Lo que enseña el PR #2797

- Tuvo 15 archivos (código, 5 proveedores, 4 archivos de tests, docs). Su autor lo limitó a `/review` y dejó `/improve` y `/ask` para PRs aparte.
- Un mantenedor había advertido que el título servía de identificador del comentario persistente. Se resolvió separando la presentación de una marca oculta (`<!-- pr-agent:review:full -->`).
- **Lección para i18n:** traducir solo lo visible y nunca tocar las marcas ocultas.

### Estado del upstream

- Rama `main`: `10f6429f22` (2026-11-04). Última versión publicada: `v0.49.0` (2026-10-25).
- **Nuestro demo usa `v0.48.0`.** El código de `main` ya difiere (números de línea distintos). El clon viejo en `/tmp/pra` tampoco coincide con ninguno: no usarlo. Clonar `main` de nuevo.

## 4. Inventario de textos fijos

Los textos del comentario de `/review`, con su ubicación en `main` (`10f6429f22`; las líneas se mueven, buscar por texto):

| Texto | Archivo |
|---|---|
| "Here are some key observations to aid the review process:" | `algo/utils.py` (`convert_to_markdown_v2`) |
| "Estimated effort to review", "No relevant tests", "PR contains tests" | `algo/utils.py` |
| "Security concerns", "No security concerns identified" | `algo/utils.py` |
| "Recommended focus areas for review", "No major issues detected" | `algo/utils.py` |
| "Possible Issue" (título por defecto de un hallazgo) | `algo/utils.py`, `tools/pr_reviewer.py` |
| "⚙️ Agent run details", "Model:", "Tokens:", "Time cost:", "AI calls:", "Estimated API cost:" | `algo/run_output.py` |
| "✅ Resolved findings" | `algo/review_finding_state.py` |
| "(Review updated until commit …)", "Persistent review updated to latest commit" | `tools/pr_reviewer.py`, `git_providers/git_provider.py` |
| "Preparing review..." (progreso) | `tools/pr_reviewer.py` |

Fuera del primer alcance: `/describe` ("PR Type", "File Walkthrough"), `/improve` ("Suggestion:", "importance"), `/ask`, etiquetas de GitLab y GitHub.

**Traducción de referencia (español rioplatense):** `~/pr-agent-demo/i18n/sitecustomize.py` tiene el diccionario completo del comentario de `/review`. Sirve de base para el primer catálogo.

## 5. Fase 0: investigación de patrones (primer paso del equipo)

Responder con evidencia (enlaces al código o documentación de cada proyecto), no de memoria.

**Cómo hacerlo**
- Revisar cómo manejan i18n de los textos que ellos mismos generan: proyectos open source de agentes de código y de revisión de código, y herramientas parecidas (bots de MR, linters con salida configurable, CLIs de agentes).
- Candidatos para mirar, **sin verificar**: Aider, OpenHands, Continue, Cline, Gemini CLI, Kodus, reviewdog, danger-js. Confirmar cuáles tienen i18n real y descartar los que no.
- Buscar el mismo problema en herramientas que publican comentarios en plataformas Git (ahí los textos fijos conviven con texto generado por IA).

**Estándares y bibliotecas a evaluar**
- `gettext` (biblioteca estándar de Python y archivos `.po`), Babel.
- ICU MessageFormat (plurales y variables).
- Project Fluent.
- Catálogos JSON con claves (estilo i18next).
- Códigos de locale: BCP 47 (`es`, `es-AR`) y cadena de respaldo (`es-AR` → `es` → `en`).

**Criterios** (en orden): estándar de la industria · cero dependencias nuevas (AGENTS.md exige confirmar antes de agregar una) · fácil de contribuir para quien traduce · plurales y variables · respaldo seguro a inglés · bajo costo de mantenimiento.

**Entregable:** `research.md` con una tabla por proyecto (patrón, formato, dónde se traduce, cómo se elige el idioma, qué hacen con texto generado por IA) y una recomendación con alternativas descartadas.

## 6. Diseño y alcance sugeridos (a validar con la Fase 0)

- Catálogo por idioma y una función `t(clave, **vars)`. Idioma tomado de `response_language`. Inglés por defecto y como respaldo: sin cambios para quien no lo use.
- Primer PR: infraestructura + comentario de `/review` + un idioma de ejemplo (`es`). Después `/improve`, `/describe` y `/ask` en PRs aparte.
- Decisiones abiertas: dónde vive el catálogo, resolución de `es-AR` a `es`, plurales, claves estables, qué pasa si falta una clave.

## 7. Invariantes (no romper)

- No traducir ni modificar los comentarios HTML ocultos (`<!-- ... -->`): identifican el comentario y guardan el estado de los hallazgos.
- No cambiar los textos que el código reutiliza como identificadores (coincidencias de texto, regex sobre comentarios previos). Verificarlo antes de externalizar cada texto.
- Cualquier cambio en un proveedor se aplica también a sus pares (GitHub, GitLab, Bitbucket, Azure DevOps, Gitea) o se nombran en el PR.
- Una configuración puede llegar como lista TOML, texto o valor de entorno (Dynaconf lo interpreta). Leerla en todas las formas.
- Ajustes nuevos: agregar a `pr_agent/settings/configuration.toml` con un comentario de una línea (menos de 160 caracteres). Regenerar `docs/docs/usage-guide/configuration_reference.md` con `python scripts/generate_config_reference.py` (no editarlo a mano) y actualizar el conteo de claves en `tests/unittest/test_config_reference.py`.
- Revisar `pr_agent/config_security.py`: decide qué claves puede cambiar un repositorio.

## 8. Reglas del repo (`AGENTS.md` y `CONTRIBUTING.md` upstream)

- Python 3.12 o superior, dependencias con `uv sync`. Líneas de hasta 120 caracteres. No reformatear archivos enteros.
- Tests: `PYTHONPATH=. uv run pytest tests/unittest -q`. Tests nuevos en `tests/unittest/`, parametrizados cuando ya se hace en ese archivo.
- Lint: `uv run ruff check --fix <archivos>` y `uvx pre-commit run --files <archivos>`.
- Commits convencionales (`feat(i18n): ...`). Ramas `feature/<nombre>`. PR enfocado en un solo tema, con capturas del resultado visible.
- Si se toca `docs/`: front matter en cada página y compilar con `npm ci && npm run build`.
- Preguntar antes de agregar dependencias, renombrar archivos o tocar workflows.
- Un PR que cambia un comportamiento actualiza el comentario de `configuration.toml` y la página de documentación que lo describe.

## 9. Cómo probar de punta a punta

Un demo local ya está armado: `~/pr-agent-demo` (GitLab CE + PR-Agent en Docker). Ver `RUNBOOK.md`.

- Levantarlo: `./scripts/bootstrap.sh`. Repo de prueba: `root/payments-demo` en http://localhost:8929.
- Disparar un review: comentar `/review` en un MR.
- Para probar una rama propia, montar o construir la imagen con el código modificado en lugar de la publicada.
- Ya está configurado `response_language=es-AR` con voseo (`extra_instructions`).
- La clave del modelo está en `~/pr-agent-demo/.env`. No copiarla a ningún archivo, log ni PR.
- La máquina tiene poca memoria: no correr más de un stack de Docker a la vez.

## 10. Equipo de subagentes sugerido

| Rol | Tarea | Depende de |
|---|---|---|
| Investigador A | Fase 0: proyectos de agentes y revisión de código | — |
| Investigador B | Fase 0: estándares y bibliotecas (gettext, ICU, Fluent, JSON) | — |
| Arquitecto | Fase 1: diseño y borrador del issue, con base en A y B | A, B |
| Implementador | Fase 2: catálogo, `t()`, `/review`, ajuste y docs | Arquitecto |
| Tester | Fase 2: tests de invariantes (marcas ocultas, respaldo a inglés, proveedores) | Arquitecto |
| Revisor | Revisa el diff contra §7 y §8 antes de proponerlo | Implementador, Tester |

Una sola persona integra y abre el issue y el PR. La Fase 1 no empieza hasta cerrar la Fase 0.

## 11. Hecho cuando

- Existe `research.md` con evidencia y recomendación.
- El issue de propuesta está redactado (aún no abierto sin aprobación del dueño de la cuenta de GitHub).
- El PR pasa `ruff`, `pre-commit` y la suite unitaria, y no cambia ninguna salida cuando `response_language` es `en-US`.
- Con `response_language=es-AR` el comentario de `/review` sale sin inglés visible, verificado en el demo.

## 12. Riesgos

- **Aceptación:** los mantenedores pueden preferir otro diseño o rechazar la función. Por eso el issue va primero.
- **Alcance:** PRs grandes se piden partidos (ver #2797).
- **Deriva:** `main` cambia a diario; rebasar antes de abrir el PR.
- **Calidad de la traducción:** el español rioplatense es de referencia; las traducciones propias requieren revisión de hablantes.
