#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
An Hạnh Ba Làng — Local-First Web Studio Server (`studio_server.py`)
====================================================================
Pure standard-library Python HTTP server (`ThreadingHTTPServer`) exposing:
  • Static serving for `/studio/` and `/releases/` (resolving `releases/latest`)
  • `GET  /api/state`       : Brands, layouts, component variants & release registry
  • `POST /api/preview`     : Live in-memory SVG compilation + 9-Gate QA (no disk mutation)
  • `POST /api/save-sku`    : Validates 9/9 QA Gates before persisting SKU updates to `brands.json`
  • `POST /api/release`     : Runs `build_versioned_release()` and returns `manifest.json`
  • `GET  /api/pdf`         : Streams live or released Native Vector PDF/X for a SKU
  • `GET  /api/export-zip`  : Bundles all SVGs, spot separations & Vector PDF/X into a print-ready ZIP
"""

import io
import json
import mimetypes
import sys
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

WORKSPACE_DIR = Path(__file__).resolve().parent
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

from core.generators.label_compiler import PrepressPackagingEngine, load_json_config
from core.generators.marketing_assets import MarketingAssetExporter
from core.generators.prepress_separations import PrepressSeparationExporter
from core.qa.inspector_9gate import Mandatory9GateInspector

RELEASES_DIR = WORKSPACE_DIR / "releases"
BRANDS_FILE = WORKSPACE_DIR / "core" / "tokens" / "brands.json"
REGISTRY_FILE = RELEASES_DIR / "VERSION_REGISTRY.json"


def build_ephemeral_engine(payload: dict) -> PrepressPackagingEngine:
    sku = payload.get("sku", "mam_tom_thuong_hang")
    layout = payload.get("layout", "bottle_1000ml_254x94")
    logo_var = payload.get("logo_variant") or None
    header_var = payload.get("header_variant") or None

    eng = PrepressPackagingEngine(
        brand_key=sku,
        layout_key=layout,
        logo_variant=logo_var,
        header_variant=header_var,
    )
    if isinstance(payload.get("colors"), dict):
        for k, v in payload["colors"].items():
            if k in eng.tokens and isinstance(v, str) and v.startswith("#") and len(v) == 7:
                eng.tokens[k] = v
    if isinstance(payload.get("product_data"), dict):
        for k, v in payload["product_data"].items():
            if k in eng.data and v is not None:
                eng.data[k] = str(v)
    return eng


def render_view_mode_svg(eng: PrepressPackagingEngine, view_mode: str) -> str:
    if view_mode == "label":
        return eng.compile_svg()
    if view_mode == "prepress":
        return eng.compile_prepress_imposition_svg()
    if view_mode == "dieline":
        return eng.compile_folding_box_dieline_svg()
    if view_mode in ("ecom_square", "social_story", "thankyou_card"):
        mkt = MarketingAssetExporter(eng)
        if view_mode == "ecom_square":
            return mkt.compile_ecom_square_svg()
        if view_mode == "social_story":
            return mkt.compile_social_story_svg()
        return mkt.compile_thankyou_card_svg()
    sep = PrepressSeparationExporter(eng)
    if view_mode == "foil":
        return sep.compile_spot_foil_gold_svg()
    if view_mode == "uv":
        return sep.compile_spot_uv_varnish_svg()
    if view_mode == "overprint":
        return sep.compile_overprint_composite_svg()
    raise ValueError(f"Unsupported view_mode: {view_mode}")


class StudioRequestHandler(BaseHTTPRequestHandler):
    server_version = "AnHanhStudio/7.0"

    def log_message(self, format, *args):
        # Clean concise server logging
        sys.stdout.write(f"[studio] {self.address_string()} - {format % args}\n")

    def _send_bytes(self, status: int, content_type: str, data: bytes, extra_headers: dict = None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, "application/json; charset=utf-8", body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path in ("/", "/studio", "/studio/"):
            return self._serve_static_file(WORKSPACE_DIR / "studio" / "index.html")

        if path == "/api/state":
            try:
                brands = load_json_config("core/tokens/brands.json")
                layouts = load_json_config("core/tokens/layouts.json")
                registry = (
                    json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))
                    if REGISTRY_FILE.exists()
                    else {"latest_version": None, "releases": []}
                )
                return self._send_json(200, {
                    "ok": True,
                    "brands": brands,
                    "layouts": layouts,
                    "logo_variants": list(PrepressPackagingEngine.LOGO_VARIANTS.keys()),
                    "header_variants": list(PrepressPackagingEngine.HEADER_VARIANTS.keys()),
                    "registry": registry,
                })
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/pdf":
            try:
                sku = qs.get("sku", ["mam_tom_thuong_hang"])[0]
                eng = PrepressPackagingEngine(brand_key=sku, layout_key="bottle_1000ml_254x94")
                pdf_bytes = PrepressSeparationExporter(eng).compile_prepress_vector_pdf()
                fname = f"{sku}__prepress_vector_284x124mm.pdf"
                return self._send_bytes(
                    200,
                    "application/pdf",
                    pdf_bytes,
                    {"Content-Disposition": f'attachment; filename="{fname}"'},
                )
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/export-zip":
            try:
                sku = qs.get("sku", ["mam_tom_thuong_hang"])[0]
                ver = qs.get("version", ["latest"])[0]
                rel_dir = (RELEASES_DIR / ver).resolve()
                if not rel_dir.exists() or not str(rel_dir).startswith(str(RELEASES_DIR.resolve())):
                    return self._send_json(404, {"ok": False, "error": f"Release '{ver}' not found"})

                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    for fp in sorted(rel_dir.rglob("*")):
                        if fp.is_file() and (sku in fp.name or fp.name in ("manifest.json", "qa_9gate_report.json")):
                            zf.write(fp, arcname=str(fp.relative_to(rel_dir)))
                zip_bytes = buf.getvalue()
                fname = f"{sku}__{rel_dir.name}__print_pack.zip"
                return self._send_bytes(
                    200,
                    "application/zip",
                    zip_bytes,
                    {"Content-Disposition": f'attachment; filename="{fname}"'},
                )
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path.startswith("/studio/") or path.startswith("/releases/"):
            rel_path = path.lstrip("/")
            target = (WORKSPACE_DIR / rel_path).resolve()
            allowed_roots = (
                str((WORKSPACE_DIR / "studio").resolve()),
                str(RELEASES_DIR.resolve()),
            )
            if not any(str(target).startswith(root) for root in allowed_roots) or not target.is_file():
                return self._send_json(404, {"ok": False, "error": "File not found"})
            return self._serve_static_file(target)

        return self._send_json(404, {"ok": False, "error": f"Unknown route: {path}"})

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            payload = self._read_json_body()
        except Exception as exc:
            return self._send_json(400, {"ok": False, "error": f"Invalid JSON body: {exc}"})

        if path == "/api/preview":
            try:
                eng = build_ephemeral_engine(payload)
                view_mode = payload.get("view_mode", "label")
                svg_str = render_view_mode_svg(eng, view_mode)
                qa_res = Mandatory9GateInspector.inspect_engine_instance(eng)
                return self._send_json(200, {"ok": True, "svg": svg_str, "qa": qa_res})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/save-sku":
            try:
                sku = payload.get("sku")
                brands = json.loads(BRANDS_FILE.read_text(encoding="utf-8"))
                if sku not in brands:
                    return self._send_json(404, {"ok": False, "error": f"Unknown SKU: {sku}"})

                eng = build_ephemeral_engine(payload)
                qa_res = Mandatory9GateInspector.inspect_engine_instance(eng)
                if not qa_res["all_passed"]:
                    return self._send_json(422, {
                        "ok": False,
                        "error": "Blocked by 9-Gate QA Inspector: fix failing gates before saving.",
                        "qa": qa_res,
                    })

                brands[sku]["default_logo"] = eng.logo_variant
                brands[sku]["default_header"] = eng.header_variant
                for k in ("primary", "secondary", "title_color", "subtitle_color", "gold_solid", "surface_bg", "text_main"):
                    if k in eng.tokens:
                        brands[sku][k] = eng.tokens[k]
                brands[sku]["product_data"] = eng.data
                BRANDS_FILE.write_text(json.dumps(brands, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                return self._send_json(200, {"ok": True, "saved_sku": sku, "qa": qa_res})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/release":
            try:
                from bl_cli import build_versioned_release

                version = str(payload.get("version", "")).strip()
                if not version or not version.startswith("v"):
                    return self._send_json(400, {"ok": False, "error": "Version must start with 'v' (e.g. v7.0.0)"})
                notes = str(payload.get("notes", "")).strip() or f"Web Studio release {version}"
                rel_root = build_versioned_release(version=version, notes=notes, include_separations=True)
                manifest = json.loads((rel_root / "manifest.json").read_text(encoding="utf-8"))
                return self._send_json(200, {"ok": True, "manifest": manifest})
            except Exception as exc:
                return self._send_json(422, {"ok": False, "error": str(exc)})

        return self._send_json(404, {"ok": False, "error": f"Unknown POST route: {path}"})

    def _serve_static_file(self, target: Path):
        ctype, _ = mimetypes.guess_type(str(target))
        if target.suffix == ".svg":
            ctype = "image/svg+xml; charset=utf-8"
        elif target.suffix == ".html":
            ctype = "text/html; charset=utf-8"
        elif target.suffix == ".json":
            ctype = "application/json; charset=utf-8"
        elif not ctype:
            ctype = "application/octet-stream"
        self._send_bytes(200, ctype, target.read_bytes())


def run_studio_server(host: str = "127.0.0.1", port: int = 8765):
    server = ThreadingHTTPServer((host, port), StudioRequestHandler)
    print("=" * 96)
    print(f"  AN HẠNH BA LÀNG — INTERACTIVE PACKAGING & PREPRESS WEB STUDIO")
    print(f"  Listening at : http://{host}:{port}/studio/")
    print(f"  Press Ctrl+C to stop.")
    print("=" * 96)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[studio] Server stopped.")
        server.server_close()


if __name__ == "__main__":
    run_studio_server()
