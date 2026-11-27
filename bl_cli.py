#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
An Hạnh Ba Làng — Unified Core & Versioned Release Orchestrator (`bl_cli.py`)
=============================================================================
Kiến trúc Phân tầng Chống Chồng Lấn (Strict Separation of Concerns):
  • `core/`       : Lõi hệ thống bất biến (Tokens, Components, Generators, 9-Gate QA, Prompts)
  • `releases/`   : Các bản xuất theo Semantic Version (`releases/v5.0.0/`, `releases/v6.0.0/`, `releases/latest/`)
  • `guidelines/` : Sổ tay hướng dẫn & quy tắc điều phối dành cho AI Agent và Kỹ sư Chế bản

Các lệnh CLI chính:
  python3 bl_cli.py status                                    # Xem cấu trúc Core, Skills & danh sách Releases
  python3 bl_cli.py qa                                        # Chạy kiểm định độc lập 9-Gate QA (Read-Only)
  python3 bl_cli.py release --version v6.0.0 --notes "..."    # Biên dịch bản phát hành mới có đánh version + SHA-256 Manifest
  python3 bl_cli.py list-releases                             # Liệt kê tất cả các bản phát hành trong `releases/`
  python3 bl_cli.py diff-releases --v1 v5.0.0 --v2 v6.0.0     # So sánh mã băm SHA-256 giữa 2 version
  python3 bl_cli.py swap --sku mam_tom_thuong_hang --slot logo --variant minimal_sail_seal --version v6.0.0
"""

import os
import sys
import json
import shutil
import hashlib
import argparse
from datetime import datetime, timezone
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(WORKSPACE_DIR))

from core.generators.label_compiler import load_json_config, PrepressPackagingEngine
from core.generators.gs1_barcode import GS1BarcodeEngine
from core.generators.marketing_assets import MarketingAssetExporter
from core.generators.prepress_separations import PrepressSeparationExporter
from core.qa.inspector_9gate import Mandatory9GateInspector

CORE_DIR = WORKSPACE_DIR / "core"
RELEASES_DIR = WORKSPACE_DIR / "releases"
GUIDELINES_DIR = WORKSPACE_DIR / "guidelines"
REGISTRY_FILE = RELEASES_DIR / "VERSION_REGISTRY.json"


SKILLS_ROUTING = [
    {
        "skill": "user:hybrid-packaging-studio",
        "core_module": "core/generators/hybrid_pipeline.py & core/prompts/art_prompts_library.md",
        "responsibility": "Vector hóa ảnh AI (VTracer/OpenCV) & cập nhật nhanh nội dung qua Semantic ID (không đổi cấu trúc khung)",
    },
    {
        "skill": "user:modular-brand-packaging-system",
        "core_module": "core/tokens/*.json, core/components/registry.py & core/generators/label_compiler.py",
        "responsibility": "Quản lý Design Tokens, Component cô lập (`<svg id='slot-*'>`) & Hot-Swap khóa SHA-256",
    },
    {
        "skill": "user:packaging-dieline-imposition-studio",
        "core_module": "core/generators/gs1_barcode.py & core/generators/prepress_separations.py",
        "responsibility": "Bình bản nhà in (284x124mm), Khuôn bế hộp quà (274x194mm), Tách khuôn Ép Kim/UV & Vector PDF/X",
    },
    {
        "skill": "user:packaging-qa-prepress-inspector",
        "core_module": "core/qa/inspector_9gate.py",
        "responsibility": "Kiểm định độc lập 9 Cổng (Read-Only Gatekeeper) — chặn phát hành nếu bất kỳ cổng nào dưới 100%",
    },
    {
        "skill": "user:vector-packaging-designer",
        "core_module": "core/templates/*.svg & releases/<version>/01_labels/*.svg",
        "responsibility": "Chuẩn hóa mỹ thuật khắc gỗ truyền thống, hệ màu in ấn, Bleed 2mm & Safe-zone 4.5mm",
    },
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_version_registry() -> dict:
    if REGISTRY_FILE.exists():
        return json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))
    return {"latest_version": None, "releases": []}


def save_version_registry(reg: dict):
    RELEASES_DIR.mkdir(parents=True, exist_ok=True)
    REGISTRY_FILE.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")


def run_qa_matrix() -> dict:
    brands = load_json_config("core/tokens/brands.json")
    layouts = load_json_config("core/tokens/layouts.json")
    results = []
    for sku_id in brands:
        for layout_id in layouts:
            eng = PrepressPackagingEngine(brand_key=sku_id, layout_key=layout_id)
            res = Mandatory9GateInspector.inspect_engine_instance(eng)
            results.append(res)

    passed_count = sum(1 for r in results if r["all_passed"])
    return {
        "engine_version": "6.1-structured",
        "gates_per_combination": 9,
        "overall_passed": passed_count == len(results),
        "passed_combinations": passed_count,
        "total_combinations": len(results),
        "matrix_results": results,
    }


def cmd_status(args):
    brands = load_json_config("core/tokens/brands.json")
    layouts = load_json_config("core/tokens/layouts.json")
    reg = load_version_registry()

    print("=" * 96)
    print("  AN HẠNH BA LÀNG — STRUCTURED CORE & VERSIONED RELEASE WORKSPACE STATUS")
    print("=" * 96)
    print(f"  Workspace Root   : {WORKSPACE_DIR}")
    print(f"  Immutable Core   : {CORE_DIR} (tokens, components, generators, qa, prompts, templates)")
    print(f"  Versioned Output : {RELEASES_DIR} (Latest Active Release: {reg.get('latest_version') or 'None'})")
    print(f"  Agent Guidelines : {WORKSPACE_DIR / 'AGENTS.md'} & {GUIDELINES_DIR}")
    print("-" * 96)

    print("\n[1] 5 SKILLS -> CORE SINGLE-RESPONSIBILITY MAPPING (NO OVERLAP):")
    for idx, item in enumerate(SKILLS_ROUTING, 1):
        print(f"  {idx}. {item['skill']}")
        print(f"     ├─ Core Module : {item['core_module']}")
        print(f"     └─ Nhiệm vụ    : {item['responsibility']}")

    print("\n[2] CORE TOKENS — REGISTERED SKUs (core/tokens/brands.json):")
    for sku_id, sku in brands.items():
        pdata = sku["product_data"]
        norm_ean = GS1BarcodeEngine.normalize_ean13(pdata["barcode_number"])
        print(
            f"  • {sku_id:<22} | {pdata['product_title']} ({pdata['product_subtitle']}) | EAN-13: {norm_ean}"
        )

    print("\n[3] CORE TOKENS — PARAMETRIC LAYOUTS (core/tokens/layouts.json):")
    for lid, lcfg in layouts.items():
        c = lcfg["canvas"]
        print(
            f"  • {lid:<22} | Canvas: {c['w']}x{c['h']}mm (Bleed: {c['bleed']}mm, Safe: {c['safe_margin']}mm) | {lcfg['name']}"
        )

    print("\n[4] VERSIONED RELEASES HISTORY (releases/VERSION_REGISTRY.json):")
    if not reg["releases"]:
        print("  (Chưa có bản phát hành nào. Chạy `python3 bl_cli.py release --version v6.0.0` để khởi tạo)")
    else:
        for r in reg["releases"]:
            marker = "★ LATEST" if r["version"] == reg["latest_version"] else "        "
            print(
                f"  {marker} [{r['version']}] {r['created_at']} | Files: {r['total_files']:2d} "
                f"| QA: {r['qa_summary']} | {r['notes']}"
            )
    print("=" * 96)


def cmd_qa(args):
    print("=" * 96)
    print("  RUNNING MANDATORY 9-GATE PRODUCT, SEPARATION PLATES & PREPRESS QA SUITE (READ-ONLY)")
    print("=" * 96)
    report = run_qa_matrix()

    for item in report["matrix_results"]:
        status_str = "PASS" if item["all_passed"] else "FAIL"
        g9 = item["gate9_details"]
        print(
            f"  [{status_str}] {item['sku']:<20} x {item['layout']:<20} "
            f"| {item['gates_passed']}/{item['gates_total']} Gates ({item['score']:5.1f}%) "
            f"| Contrast: {item['contrast_ratio']}:1 | UV Collisions: {g9['uv_keepout_collisions']}"
        )
        for g_name, g_ok in item["gates"].items():
            if not g_ok:
                print(f"         [!] FAILED: {g_name}")

    print("-" * 96)
    print(
        f"  OVERALL SUMMARY: {report['passed_combinations']}/{report['total_combinations']} "
        f"SKU×Layout combinations passed 100% (9/9 Gates)."
    )
    print("=" * 96)
    if not report["overall_passed"]:
        sys.exit(1)
    return report


def build_versioned_release(version: str, notes: str = "", include_separations: bool = True) -> Path:
    # Step 1: Mandatory 9-Gate QA Gatekeeper before building release
    qa_report = run_qa_matrix()
    if not qa_report["overall_passed"]:
        raise RuntimeError("Release blocked: Mandatory 9-Gate QA did not pass 100%.")

    rel_root = RELEASES_DIR / version
    d_labels = rel_root / "01_labels"
    d_prepress = rel_root / "02_prepress_proofs"
    d_dielines = rel_root / "03_box_dielines"
    d_seps = rel_root / "04_spot_separations"
    d_pdf = rel_root / "05_vector_pdf"
    d_qa = rel_root / "06_qa_reports"
    d_mkt = rel_root / "07_marketing_assets"

    for d in (d_labels, d_prepress, d_dielines, d_seps, d_pdf, d_qa, d_mkt):
        d.mkdir(parents=True, exist_ok=True)

    brands = load_json_config("core/tokens/brands.json")
    layouts = load_json_config("core/tokens/layouts.json")
    created_files = []

    for sku_id in brands:
        for layout_id in layouts:
            eng = PrepressPackagingEngine(brand_key=sku_id, layout_key=layout_id)
            svg_code = eng.compile_svg()
            f_label = d_labels / f"{sku_id}__{layout_id}.svg"
            f_label.write_text(svg_code, encoding="utf-8")
            created_files.append(f_label)

            if layout_id == "bottle_1000ml_254x94":
                # Prepress Imposition Sheet (284x124mm)
                f_prep = d_prepress / f"{sku_id}__prepress_284x124mm.svg"
                f_prep.write_text(eng.compile_prepress_imposition_svg(svg_code), encoding="utf-8")
                created_files.append(f_prep)

                # Folding Carton Gift Box Dieline (274x194mm)
                f_box = d_dielines / f"{sku_id}__gift_box_dieline_274x194mm.svg"
                f_box.write_text(eng.compile_folding_box_dieline_svg(), encoding="utf-8")
                created_files.append(f_box)

                if include_separations:
                    exporter = PrepressSeparationExporter(eng)
                    f_foil = d_seps / f"{sku_id}__spot_foil_gold_284x124mm.svg"
                    f_foil.write_text(exporter.compile_spot_foil_gold_svg(), encoding="utf-8")
                    created_files.append(f_foil)

                    f_uv = d_seps / f"{sku_id}__spot_uv_varnish_284x124mm.svg"
                    f_uv.write_text(exporter.compile_spot_uv_varnish_svg(), encoding="utf-8")
                    created_files.append(f_uv)

                    f_over = d_seps / f"{sku_id}__overprint_composite_284x124mm.svg"
                    f_over.write_text(exporter.compile_overprint_composite_svg(), encoding="utf-8")
                    created_files.append(f_over)

                    f_pdf = d_pdf / f"{sku_id}__prepress_vector_284x124mm.pdf"
                    f_pdf.write_bytes(exporter.compile_prepress_vector_pdf())
                    created_files.append(f_pdf)

                mkt = MarketingAssetExporter(eng)
                for suffix, svg_fn in (
                    ("ecom_square_1080", mkt.compile_ecom_square_svg),
                    ("social_story_1080x1920", mkt.compile_social_story_svg),
                    ("thankyou_card_152x109mm", mkt.compile_thankyou_card_svg),
                ):
                    f_m = d_mkt / f"{sku_id}__{suffix}.svg"
                    f_m.write_text(svg_fn(), encoding="utf-8")
                    created_files.append(f_m)

    # Hot-Swap Demo Showcase in 01_labels/
    base_eng = PrepressPackagingEngine("mam_tom_thuong_hang", "bottle_1000ml_254x94")
    base_svg = base_eng.compile_svg()
    swapped_svg, swap_meta = base_eng.hot_swap_component(
        base_svg, "slot-center-art", new_variant="minimal_sail_seal"
    )
    f_swap = d_labels / "mam_tom_thuong_hang__bottle_1000ml_254x94__minimal_sail_seal.svg"
    f_swap.write_text(swapped_svg, encoding="utf-8")
    created_files.append(f_swap)

    # Sync canonical templates in core/templates/
    templates_dir = CORE_DIR / "templates"
    templates_dir.mkdir(parents=True, exist_ok=True)
    (templates_dir / "mam_tom_254x94.svg").write_text(
        PrepressPackagingEngine("mam_tom_thuong_hang", "bottle_1000ml_254x94").compile_svg(), encoding="utf-8"
    )
    (templates_dir / "nuoc_mam_254x94.svg").write_text(
        PrepressPackagingEngine("nuoc_mam_nhi_cot", "bottle_1000ml_254x94").compile_svg(), encoding="utf-8"
    )
    (templates_dir / "mam_tep_254x94.svg").write_text(
        PrepressPackagingEngine("mam_tep_chung_thit", "bottle_1000ml_254x94").compile_svg(), encoding="utf-8"
    )

    # Save QA report for this version
    f_qa_report = d_qa / "qa_9gate_report.json"
    f_qa_report.write_text(json.dumps(qa_report, ensure_ascii=False, indent=2), encoding="utf-8")
    created_files.append(f_qa_report)

    # Build immutable SHA-256 manifest.json for this release
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    file_hashes = {}
    for fp in sorted(created_files):
        rel_p = str(fp.relative_to(rel_root))
        file_hashes[rel_p] = {
            "sha256": sha256_file(fp)[:16],
            "size_bytes": fp.stat().st_size,
        }

    manifest = {
        "version": version,
        "created_at": now_iso,
        "notes": notes or f"Automated release {version}",
        "qa_passed": qa_report["overall_passed"],
        "qa_summary": f"{qa_report['passed_combinations']}/{qa_report['total_combinations']} combinations (9/9 Gates = 100%)",
        "hot_swap_zero_drift": swap_meta["zero_side_effects"],
        "total_files": len(file_hashes),
        "artifacts": file_hashes,
    }
    (rel_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Update symlink `releases/latest` -> `version`
    latest_link = RELEASES_DIR / "latest"
    if latest_link.is_symlink() or latest_link.exists():
        if latest_link.is_dir() and not latest_link.is_symlink():
            shutil.rmtree(latest_link)
        else:
            latest_link.unlink()
    os.symlink(version, latest_link)

    # Update VERSION_REGISTRY.json
    reg = load_version_registry()
    reg["latest_version"] = version
    reg["releases"] = [r for r in reg["releases"] if r["version"] != version]
    reg["releases"].append({
        "version": version,
        "created_at": now_iso,
        "total_files": len(file_hashes),
        "qa_summary": manifest["qa_summary"],
        "notes": manifest["notes"],
        "manifest_path": f"releases/{version}/manifest.json",
    })
    save_version_registry(reg)
    return rel_root


def cmd_release(args):
    version = args.version
    notes = args.notes or f"Production release {version} (9-Gate QA verified)"
    print("=" * 96)
    print(f"  BUILDING VERSIONED RELEASE: {version}")
    print("=" * 96)
    rel_root = build_versioned_release(version=version, notes=notes, include_separations=not args.no_separations)
    print(f"  [OK] Release compiled & verified at : {rel_root}")
    print(f"  [OK] Active symlink updated         : {RELEASES_DIR / 'latest'} -> {version}")
    print(f"  [OK] Release Manifest (SHA-256)     : {rel_root / 'manifest.json'}")
    print("=" * 96)


def cmd_list_releases(args):
    reg = load_version_registry()
    print("=" * 96)
    print("  VERSIONED RELEASES REGISTRY (releases/VERSION_REGISTRY.json)")
    print("=" * 96)
    for r in reg.get("releases", []):
        marker = "★ LATEST" if r["version"] == reg.get("latest_version") else "        "
        print(
            f"  {marker} {r['version']:<10} | {r['created_at']} | {r['total_files']:2d} files "
            f"| {r['qa_summary']} | {r['notes']}"
        )
    print("=" * 96)


def cmd_diff_releases(args):
    m1_path = RELEASES_DIR / args.v1 / "manifest.json"
    m2_path = RELEASES_DIR / args.v2 / "manifest.json"
    if not m1_path.exists() or not m2_path.exists():
        print(f"  [!] Missing manifest for {args.v1} or {args.v2}")
        sys.exit(1)

    m1 = json.loads(m1_path.read_text(encoding="utf-8"))["artifacts"]
    m2 = json.loads(m2_path.read_text(encoding="utf-8"))["artifacts"]

    all_keys = sorted(set(m1.keys()) | set(m2.keys()))
    added, removed, modified, unchanged = [], [], [], []
    for k in all_keys:
        if k not in m1:
            added.append(k)
        elif k not in m2:
            removed.append(k)
        elif m1[k]["sha256"] != m2[k]["sha256"]:
            modified.append((k, m1[k]["sha256"], m2[k]["sha256"]))
        else:
            unchanged.append(k)

    print("=" * 96)
    print(f"  RELEASE DIFF REPORT: {args.v1}  vs  {args.v2}")
    print("=" * 96)
    print(f"  • Unchanged Files (Identical SHA-256) : {len(unchanged)}")
    print(f"  • Added Files in {args.v2:<18} : {len(added)}")
    for k in added:
        print(f"      [+] {k} (sha256: {m2[k]['sha256']})")
    print(f"  • Modified Files                      : {len(modified)}")
    for k, h1, h2 in modified:
        print(f"      [~] {k}: {h1} -> {h2}")
    print(f"  • Removed Files                       : {len(removed)}")
    for k in removed:
        print(f"      [-] {k}")
    print("=" * 96)


def cmd_swap(args):
    slot_map = {
        "logo": "slot-center-art",
        "header": "slot-center-header",
        "slot-center-art": "slot-center-art",
        "slot-center-header": "slot-center-header",
    }
    target_slot = slot_map.get(args.slot, args.slot)

    eng = PrepressPackagingEngine(brand_key=args.sku, layout_key=args.layout)
    base_svg = eng.compile_svg()
    swapped_svg, swap_meta = eng.hot_swap_component(
        base_svg, target_slot, new_variant=args.variant
    )

    reg = load_version_registry()
    target_ver = args.version or reg.get("latest_version") or "v6.0.0"
    out_dir = RELEASES_DIR / target_ver / "01_labels"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = Path(args.out) if args.out else (out_dir / f"{args.sku}__{args.layout}__{args.variant}.svg")
    out_path.write_text(swapped_svg, encoding="utf-8")

    qa_res = Mandatory9GateInspector.inspect_engine_instance(eng)

    print("=" * 96)
    print("  HOT-SWAP COMPONENT COMPLETED & VERIFIED (CORE -> VERSIONED RELEASE)")
    print("=" * 96)
    print(f"  • Target Release     : {target_ver}")
    print(f"  • SKU / Layout       : {args.sku} / {args.layout}")
    print(f"  • Swapped Slot       : {target_slot} -> {args.variant}")
    print(f"  • SHA-256 Before/Now : {swap_meta['before_hash']} -> {swap_meta['after_hash']}")
    print(f"  • Neighbor Lock      : {'100% UNCHANGED (0 byte drift)' if swap_meta['zero_side_effects'] else 'DRIFT DETECTED'} ({swap_meta['locked_slots_verified']} slots)")
    print(f"  • 9-Gate QA Score    : {qa_res['score']}% ({qa_res['gates_passed']}/{qa_res['gates_total']} Gates Passed)")
    print(f"  • Output SVG         : {out_path}")
    print("=" * 96)


def main():
    parser = argparse.ArgumentParser(
        description="An Hạnh Ba Làng — Core & Versioned Release Orchestrator (bl_cli.py)"
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("status", help="Hiển thị trạng thái Core, 5 Skills và lịch sử Versioned Releases")
    sub.add_parser("qa", help="Chạy bộ kiểm thử bắt buộc 9-Gate QA (Read-Only Gatekeeper)")

    p_rel = sub.add_parser("release", help="Biên dịch một bản phát hành mới theo Semantic Version vào releases/<version>/")
    p_rel.add_argument("--version", default="v6.0.0", help="Tên phiên bản (vd: v5.0.0, v6.0.0, v6.1.0)")
    p_rel.add_argument("--notes", default="", help="Ghi chú phát hành (Release notes)")
    p_rel.add_argument("--no-separations", action="store_true", help="Bỏ qua xuất bản tách màu Spot Foil/UV (dùng cho bản baseline v5.0.0)")

    sub.add_parser("list-releases", help="Liệt kê danh sách các phiên bản trong releases/")

    p_diff = sub.add_parser("diff-releases", help="So sánh mã băm SHA-256 giữa 2 phiên bản phát hành")
    p_diff.add_argument("--v1", required=True, help="Phiên bản thứ nhất (vd: v5.0.0)")
    p_diff.add_argument("--v2", required=True, help="Phiên bản thứ hai (vd: v6.0.0)")

    # Backward-compatible aliases
    p_build = sub.add_parser("build-all", help="Alias cho `release --version v6.0.0`")
    p_build.add_argument("--version", default="v6.0.0", help="Tên phiên bản")
    p_build.add_argument("--notes", default="Full 9-Gate Prepress & Separations Release", help="Ghi chú")
    p_build.add_argument("--no-separations", action="store_true")

    sub.add_parser("separations", help="Biên dịch cập nhật các bản tách khuôn Ép Kim/UV vào bản release hiện hành")

    p_swap = sub.add_parser("swap", help="Hot-swap độc lập một component (logo/header) với khóa SHA-256")
    p_swap.add_argument("--sku", required=True, help="Mã SKU (vd: mam_tom_thuong_hang)")
    p_swap.add_argument("--layout", default="bottle_1000ml_254x94", help="Mã Layout (vd: bottle_1000ml_254x94)")
    p_swap.add_argument("--slot", default="logo", help="Slot cần thay (logo, header, slot-center-art, slot-center-header)")
    p_swap.add_argument("--variant", required=True, help="Tên biến thể mới (vd: minimal_sail_seal, royal_monogram_ah)")
    p_swap.add_argument("--version", default=None, help="Phiên bản đích trong releases/ (mặc định: latest)")
    p_swap.add_argument("--out", default=None, help="Đường dẫn file SVG đầu ra (tùy chọn)")

    p_srv = sub.add_parser("serve", help="Khởi chạy Web Studio tương tác tại http://127.0.0.1:8765/studio/")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8765)

    args = parser.parse_args()
    if args.command == "status" or not args.command:
        cmd_status(args)
    elif args.command == "qa":
        cmd_qa(args)
    elif args.command in ("release", "build-all"):
        cmd_release(args)
    elif args.command == "list-releases":
        cmd_list_releases(args)
    elif args.command == "diff-releases":
        cmd_diff_releases(args)
    elif args.command == "separations":
        reg = load_version_registry()
        ver = reg.get("latest_version") or "v6.0.0"
        build_versioned_release(version=ver, notes="Updated Spot Foil/UV Separations", include_separations=True)
        print(f"  [OK] Updated Spot Foil Gold, Spot UV Varnish & Vector PDFs in releases/{ver}/")
    elif args.command == "swap":
        cmd_swap(args)
    elif args.command == "serve":
        from studio_server import run_studio_server
        run_studio_server(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
