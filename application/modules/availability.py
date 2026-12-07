from flask import abort, request, session

from . import INTERNAL_BLUEPRINT_ENDPOINTS
from .models import Module


_ADMIN_LOGIN_ENDPOINTS = {"admin.admin", "admin.login"}


def enforce_internal_module_access():
    endpoint = request.endpoint
    blueprint_name = request.blueprint
    if (
        endpoint is None
        or blueprint_name not in INTERNAL_BLUEPRINT_ENDPOINTS
        or endpoint.endswith(".static")
    ):
        return None

    module = Module.query.filter_by(
        type="internal",
        blueprint=blueprint_name
    ).one_or_none()
    if module is None or not module.active:
        abort(404)

    if (
        module.for_admin_only
        and not session.get("admin")
        and endpoint not in _ADMIN_LOGIN_ENDPOINTS
    ):
        abort(403)
    return None
