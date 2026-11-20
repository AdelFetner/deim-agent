"""Traduce al español rioplatense los textos fijos de los comentarios de PR-Agent en GitLab.

PR-Agent no permite traducir sus etiquetas (solo el texto que genera el modelo). Este módulo se carga
solo al arrancar Python (PYTHONPATH=/i18n) y envuelve GitLabProvider.publish_comment / edit_comment:
traduce el texto visible justo antes de publicarlo. Los comentarios HTML (<!-- ... -->) no se tocan:
PR-Agent los usa para reconocer su propio comentario y guardar el estado de los hallazgos.

No copia código de PR-Agent: si una actualización cambia esos métodos, avisa por stderr y el
comentario sale en inglés (no se rompe nada).
"""
import importlib.abc
import importlib.util
import re
import sys

TARGET_MODULE = "pr_agent.git_providers.gitlab_provider"

# Frases fijas de PR-Agent (en inglés) -> español. Las más largas primero para no pisarse.
PHRASES = {
    "Here are some key observations to aid the review process:": "Estas son algunas observaciones clave para ayudar en la revisión:",
    "No security concerns identified": "No se identificaron problemas de seguridad",
    "Recommended focus areas for review": "Puntos recomendados para revisar",
    "Estimated effort to review": "Esfuerzo estimado de revisión",
    "No major issues detected": "No se detectaron problemas importantes",
    "Review updated until commit": "Revisión actualizada hasta el commit",
    "Ticket compliance check": "Verificación del ticket",
    "Key issues to review": "Puntos clave para revisar",
    "Security concerns": "Problemas de seguridad",
    "No relevant tests": "Sin tests relevantes",
    "PR contains tests": "El PR incluye tests",
    "Agent run details": "Detalles de la ejecución",
    "Resolved findings": "Hallazgos resueltos",
    "Preparing review...": "Preparando la revisión...",
    "Relevant ticket": "Ticket relacionado",
    "Possible Issue": "Posible problema",
    "Can be split": "Se puede dividir",
}
_PHRASES_RE = re.compile("|".join(re.escape(p) for p in sorted(PHRASES, key=len, reverse=True)))

# Pie "Agent run details": línea a línea, solo las que empiezan con el rótulo.
_LINE_RULES = [
    (re.compile(r"^- Models: ", re.M), "- Modelos: "),
    (re.compile(r"^- Model: ", re.M), "- Modelo: "),
    (re.compile(r"^- Time cost: ", re.M), "- Tiempo: "),
    (re.compile(r"^- AI calls: ", re.M), "- Llamadas al modelo: "),
    (re.compile(r"^- Estimated API cost: unavailable \(no calls could be priced\)", re.M), "- Costo estimado de API: no disponible"),
    (re.compile(r"^- Estimated API cost: ", re.M), "- Costo estimado de API: "),
    (re.compile(r"^- Tokens: .*$", re.M), None),  # se resuelve en _tokens_line
]
_PERSISTENT_RE = re.compile(r"\*\*\[Persistent review\]\((.*?)\)\*\* updated to latest commit ")
_COMMENT_SPLIT = re.compile(r"(<!--.*?-->)", re.S)


def _tokens_line(match):
    line = match.group(0)
    line = re.sub(r"(\d) in\b", r"\1 entrada", line)
    line = re.sub(r"(\d) out\b", r"\1 salida", line)
    return line


def _translate_chunk(text):
    text = _PHRASES_RE.sub(lambda m: PHRASES[m.group(0)], text)
    text = _PERSISTENT_RE.sub(r"**[Review persistente](\1)** actualizado al último commit ", text)
    for pattern, repl in _LINE_RULES:
        text = pattern.sub(_tokens_line, text) if repl is None else pattern.sub(repl, text)
    return text


def es(text):
    if not isinstance(text, str) or not text:
        return text
    parts = _COMMENT_SPLIT.split(text)
    for i in range(0, len(parts), 2):  # índices pares = fuera de <!-- ... -->
        parts[i] = _translate_chunk(parts[i])
    return "".join(parts)


def _patch(module):
    cls = getattr(module, "GitLabProvider", None)
    if cls is None or not hasattr(cls, "publish_comment") or not hasattr(cls, "edit_comment"):
        print("i18n/sitecustomize: GitLabProvider.publish_comment/edit_comment no encontrados; "
              "los comentarios quedan en inglés", file=sys.stderr)
        return
    orig_publish, orig_edit = cls.publish_comment, cls.edit_comment

    def publish_comment(self, mr_comment, *args, **kwargs):
        return orig_publish(self, es(mr_comment), *args, **kwargs)

    def edit_comment(self, comment, body):
        return orig_edit(self, comment, es(body))

    cls.publish_comment, cls.edit_comment = publish_comment, edit_comment


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name != TARGET_MODULE:
            return None
        sys.meta_path.remove(self)
        try:
            spec = importlib.util.find_spec(name)
        finally:
            sys.meta_path.insert(0, self)
        if spec is None or spec.loader is None:
            return spec
        original_exec = spec.loader.exec_module

        def exec_module(module):
            original_exec(module)
            _patch(module)

        spec.loader.exec_module = exec_module
        return spec


if TARGET_MODULE not in sys.modules:
    sys.meta_path.insert(0, _Finder())
else:
    _patch(sys.modules[TARGET_MODULE])

import start_reaction  # noqa: E402,F401  (reacción 👀 en la MR al arrancar; se engancha sola)
