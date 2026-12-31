"""Local folder shortcuts for the Windows notes widget. Never accept a client path."""
import ctypes
import json
import os
import re
from pathlib import Path

from django.conf import settings
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods

KEYS = ("app", "state", "images", "masks", "exports")


def _paths():
    state = Path(settings.BASE_DIR)
    app = state.parent
    extra = {}
    try:
        config = app / "local" / "folders.json"
        if config.stat().st_size <= 16384:
            obj = json.loads(config.read_text(encoding="utf-8-sig"))
            if isinstance(obj, dict):
                extra = obj
    except (OSError, ValueError, RecursionError):
        pass
    return {"app": str(app), "state": str(state), "images": str(settings.SHARE_ROOT),
            "masks": extra.get("masks"), "exports": extra.get("exports")}


def _local(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z]:[\\/][^:\x00-\x1f]+", value):
        return None
    folder = Path(value)
    if folder.parent == folder or ".." in folder.parts:
        return None
    if ctypes.windll.kernel32.GetDriveTypeW(folder.anchor) not in (2, 3):
        return None
    return folder


@never_cache
@require_http_methods(["GET", "POST"])
@csrf_protect
def folders(request, key=None):
    host = request.get_host()
    if (host not in ("localhost:3000", "127.0.0.1:3000")
            or request.META.get("REMOTE_ADDR") != "127.0.0.1"
            or request.headers.get("X-CVAT-Folders") != "1"
            or request.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin"
            or request.headers.get("Origin", request.scheme + "://" + host) != request.scheme + "://" + host
            or not request.user.is_authenticated or not request.user.is_active):
        return JsonResponse({"error": "denied"}, status=403)
    if request.GET or request.body:
        return JsonResponse({"error": "unexpected input"}, status=400)
    paths = _paths()
    if request.method == "GET" and key is None:
        return JsonResponse({"folders": {k: v if isinstance(v, str) and v.strip() else None
                                         for k, v in paths.items()}, "csrf": get_token(request)})
    if request.method != "POST" or key not in KEYS:
        return JsonResponse({"error": "invalid shortcut"}, status=400)
    try:
        folder = _local(paths[key])
        if folder is None or not folder.is_dir() or folder.resolve(strict=True) != folder:
            return JsonResponse({"error": "unavailable"}, status=404)
        os.startfile(str(folder), "open")
    except (OSError, ValueError, RuntimeError):
        return JsonResponse({"error": "unavailable"}, status=409)
    return JsonResponse({"opened": key})
