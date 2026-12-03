"""Serve Vite assets, including gzip representations prepared during the build."""

import re
from pathlib import Path

from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

_VERSIONED_FILENAME = re.compile(r"[^/\\]+-[A-Za-z0-9_-]{8}\.[A-Za-z0-9]+")
_TEXT_TYPES = {".js": "application/javascript", ".css": "text/css"}


def _prefers_gzip(headers: Headers) -> bool:
    quality = {}
    for entry in ",".join(headers.getlist("accept-encoding")).lower().split(","):
        coding, _, parameter = entry.strip().partition(";")
        coding = coding.strip()
        if coding not in {"gzip", "identity", "*"}:
            continue
        key, _, value = parameter.partition("=")
        try:
            weight = float(value) if parameter else 1.0
        except ValueError:
            weight = 0.0
        quality[coding] = weight if (not parameter or key.strip() == "q") and 0 <= weight <= 1 else 0.0
    gzip = quality.get("gzip", quality.get("*", 0.0))
    return gzip > 0 and gzip >= quality.get("identity", 0.0)


class FrontendAssets(StaticFiles):
    async def get_response(self, path: str, scope: Scope) -> Response:
        asset = Path(path)
        suffix = asset.suffix
        headers = Headers(scope=scope)
        response = None
        if suffix in _TEXT_TYPES and "range" not in headers and _prefers_gzip(headers):
            try:
                response = await super().get_response(path + ".gz", scope)
            except HTTPException as exc:
                # Older builds and small files may only have the original.
                if exc.status_code != 404:
                    raise
            else:
                response.headers["Content-Encoding"] = "gzip"
                if response.status_code != 304:
                    response.headers["Content-Type"] = _TEXT_TYPES[suffix] + "; charset=utf-8"

        if response is None:
            response = await super().get_response(path, scope)
        if suffix in _TEXT_TYPES:
            response.headers.add_vary_header("Accept-Encoding")
        if _VERSIONED_FILENAME.fullmatch(asset.name) and response.status_code in {200, 206, 304}:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response
