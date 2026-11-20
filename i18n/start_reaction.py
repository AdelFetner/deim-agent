"""Pone la reacción 👀 en la MR cuando PR-Agent arranca el review automático.

PR-Agent solo reacciona a comentarios (/review manual), no a la MR. Este módulo lo importa
sitecustomize.py al arrancar Python y envuelve gitlab_webhook._perform_commands_gitlab: cuando corre
"pr_commands" (MR abierta, reabierta o pasada de draft a ready) hace POST /award_emoji con el nombre
"eyes" sobre la MR. Los pushes (push_commands) no reaccionan. Si la reacción falla, solo se loguea.

Si una actualización de PR-Agent renombra _perform_commands_gitlab, avisa por stderr y el review
sigue funcionando sin reacción.
"""
import asyncio
import importlib.abc
import importlib.util
import sys

TARGET_MODULE = "pr_agent.servers.gitlab_webhook"
EMOJI = "eyes"


def _award_eyes(base_url, token, project_id, iid):
    import requests  # dependencia de python-gitlab, ya instalada en la imagen

    url = f"{base_url.rstrip('/')}/api/v4/projects/{project_id}/merge_requests/{iid}/award_emoji"
    return requests.post(url, headers={"PRIVATE-TOKEN": token}, data={"name": EMOJI}, timeout=10)


async def _react(module, data):
    from pr_agent.config_loader import get_settings
    from pr_agent.log import get_logger

    try:
        if get_settings().config.disable_auto_feedback:
            return
        if module.is_draft(data) and not get_settings().get("gitlab.feedback_on_draft_pr", False):
            return
        attrs = data.get("object_attributes", {})
        project_id = attrs.get("target_project_id") or data.get("project", {}).get("id")
        iid = attrs.get("iid")
        if not project_id or not iid:
            get_logger().warning(f"start_reaction: sin project_id/iid en el payload ({project_id=}, {iid=})")
            return
        resp = await asyncio.to_thread(
            _award_eyes,
            get_settings().get("gitlab.url"),
            get_settings().get("gitlab.personal_access_token"),
            project_id,
            iid,
        )
        if resp.status_code not in (200, 201):
            # 404 con "has already been taken" = ya estaba puesta (reopen): no es un error real
            get_logger().warning(f"start_reaction: GitLab respondió {resp.status_code}: {resp.text[:200]}")
    except Exception as e:  # la reacción nunca debe frenar el review
        get_logger().warning(f"start_reaction: no se pudo poner la reacción: {e}")


def _patch(module):
    original = getattr(module, "_perform_commands_gitlab", None)
    if original is None:
        print("start_reaction: gitlab_webhook._perform_commands_gitlab no encontrado; "
              "la MR queda sin reacción 👀", file=sys.stderr)
        return

    async def _perform_commands_gitlab(commands_conf, agent, api_url, log_context, data):
        if commands_conf == "pr_commands":
            await _react(module, data)
        return await original(commands_conf, agent, api_url, log_context, data)

    module._perform_commands_gitlab = _perform_commands_gitlab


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
