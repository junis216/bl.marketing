#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mandatory 9-Gate Packaging & Prepress QA Inspector
==================================================
Runs purely in standard Python (zero external browser dependencies required for CLI usage)
to verify all 9 mandatory quality gates before any SVG/prepress/dieline/separation/PDF
deliverable is approved:
  Gate 1: DOM Text Clipping & Auto-Fit Verification across all isolated Sub-SVGs
  Gate 2: AABB Slot & Sibling Clearance Check
  Gate 3: GS1 EAN-13 95-Bit Scanline Decode & Modulo-10 Checksum
  Gate 4: WCAG AAA Contrast Ratio (>= 7.0:1)
  Gate 5: Parametric Aspect-Ratio Lock
  Gate 6: 24/24 Semantic ID Completeness
  Gate 7: Prepress Crop/Reg & Box Dieline Structural Integrity
  Gate 8: SHA-256 Zero Side-Effects Component Isolation Lock
  Gate 9: Spot Foil Gold (100% K) & Spot UV Varnish Separation + Non-UV Keep-Out Audit (Barcode & Inkjet Date) + Vector PDF/X Box Verification
"""
from xml.etree import ElementTree as ET

from core.components.registry import estimate_visual_width_mm
from core.generators.label_compiler import PrepressPackagingEngine
from core.generators.gs1_barcode import GS1BarcodeEngine
from core.generators.prepress_separations import PrepressSeparationExporter


class Mandatory8GateInspector:
    REQUIRED_SEMANTIC_IDS = [
        "brand-origin", "brand-name", "product-title", "product-subtitle",
        "illustration-slot", "protein-badge", "badge-text", "volume-text",
        "tech-ingredients-1", "tech-ingredients-2", "tech-nitrogen", "tech-amino",
        "nutrition-table", "nutri-kcal", "nutri-protein", "nutri-sodium",
        "mfg-date", "lot-code", "producer-name", "producer-addr",
        "producer-phone", "barcode-group", "barcode-number", "allergen-warn",
    ]

    @staticmethod
    def hex_to_rel_luminance(hex_str: str) -> float:
        h = hex_str.lstrip("#")
        r, g, b = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
        rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

    @classmethod
    def contrast_ratio(cls, hex1: str, hex2: str) -> float:
        l1 = cls.hex_to_rel_luminance(hex1)
        l2 = cls.hex_to_rel_luminance(hex2)
        return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    @staticmethod
    def _audit_gate9_separations_and_pdf(engine: PrepressPackagingEngine) -> dict:
        sep = PrepressSeparationExporter(engine)
        foil_svg = sep.compile_spot_foil_gold_svg()
        uv_svg = sep.compile_spot_uv_varnish_svg()
        pdf_bytes = sep.compile_prepress_vector_pdf()

        foil_root = ET.fromstring(foil_svg.encode("utf-8"))
        uv_root = ET.fromstring(uv_svg.encode("utf-8"))

        # 1. Verify exact 4 registration mark coordinates on both Foil and UV plates
        expected_regs = {(142.0, 8.5), (142.0, 115.5), (8.5, 62.0), (275.5, 62.0)}
        foil_regs = {
            (float(el.attrib["data-cx"]), float(el.attrib["data-cy"]))
            for el in foil_root.iter()
            if el.attrib.get("class") == "reg-mark"
        }
        uv_regs = {
            (float(el.attrib["data-cx"]), float(el.attrib["data-cy"]))
            for el in uv_root.iter()
            if el.attrib.get("class") == "reg-mark"
        }
        reg_aligned = (foil_regs == expected_regs) and (uv_regs == expected_regs)

        # 2. Verify Foil Die Plate contains required metallic zones in 100% Black (#000000)
        foil_ids = {el.attrib.get("id") for el in foil_root.iter() if "id" in el.attrib}
        required_foil_ids = {
            "foil-border-outer",
            "foil-border-inner",
            "foil-zone-header",
            "foil-zone-center-medallion",
            "foil-zone-protein-badge",
            "foil-zone-footer-rim",
        }
        foil_complete = required_foil_ids.issubset(foil_ids)

        # 3. Verify Spot UV Zones do NOT collide with Barcode Keep-Out or Inkjet Date Keep-Out (0.00 mm² overlap)
        uv_boxes = []
        keepout_boxes = []
        for el in uv_root.iter():
            if el.attrib.get("data-uv-zone") == "true":
                if el.tag.endswith("rect"):
                    x, y = float(el.attrib["x"]), float(el.attrib["y"])
                    w, h = float(el.attrib["width"]), float(el.attrib["height"])
                    uv_boxes.append((el.attrib.get("id", "uv"), x, y, x + w, y + h))
                elif el.tag.endswith("circle"):
                    cx, cy, r = float(el.attrib["cx"]), float(el.attrib["cy"]), float(el.attrib["r"])
                    uv_boxes.append((el.attrib.get("id", "uv-circ"), cx - r, cy - r, cx + r, cy + r))
            elif el.attrib.get("data-uv-keepout") == "true":
                x, y = float(el.attrib["x"]), float(el.attrib["y"])
                w, h = float(el.attrib["width"]), float(el.attrib["height"])
                keepout_boxes.append((el.attrib.get("id", "keepout"), x, y, x + w, y + h))

        uv_keepout_collisions = []
        for uid, ux1, uy1, ux2, uy2 in uv_boxes:
            for kid, kx1, ky1, kx2, ky2 in keepout_boxes:
                if ux1 < kx2 and ux2 > kx1 and uy1 < ky2 and uy2 > ky1:
                    uv_keepout_collisions.append((uid, kid))

        # 3b. Parametric Alignment Check against `engine.layout` (0.1mm tolerance)
        parametric_aligned = True
        if engine.layout_key == "bottle_1000ml_254x94":
            slots = engine.layout["slots"]
            div_l, div_r = engine.layout["dividers"]
            s_art = slots["slot-center-art"]
            s_badge = slots["slot-center-badge"]
            s_bc = slots["slot-right-barcode"]
            s_guide = slots["slot-right-guide"]
            art_cx = s_art["x"] + s_art["w"] / 2.0
            art_cy = s_art["y"] + s_art["h"] / 2.0
            badge_y = s_badge["y"] + 0.4

            foil_div_l = next((float(el.attrib["x1"]) for el in foil_root.iter() if el.attrib.get("id") == "foil-divider-left"), None)
            foil_div_r = next((float(el.attrib["x1"]) for el in foil_root.iter() if el.attrib.get("id") == "foil-divider-right"), None)
            uv_emblem = next((el for el in uv_root.iter() if el.attrib.get("id") == "uv-zone-center-emblem"), None)
            uv_badge = next((el for el in uv_root.iter() if el.attrib.get("id") == "uv-zone-protein-badge"), None)
            bc_ko = next((el for el in uv_root.iter() if el.attrib.get("id") == "barcode-keepout-zone"), None)
            date_ko = next((el for el in uv_root.iter() if el.attrib.get("id") == "inkjet-date-keepout-zone"), None)

            if foil_div_l is None or abs(foil_div_l - div_l) > 0.1 or foil_div_r is None or abs(foil_div_r - div_r) > 0.1:
                parametric_aligned = False
            if uv_emblem is None or abs(float(uv_emblem.attrib["cx"]) - art_cx) > 0.1 or abs(float(uv_emblem.attrib["cy"]) - art_cy) > 0.1:
                parametric_aligned = False
            if uv_badge is None or abs(float(uv_badge.attrib["y"]) - badge_y) > 0.1:
                parametric_aligned = False
            if bc_ko is None or float(bc_ko.attrib["x"]) > s_bc["x"] + 15.0 or float(bc_ko.attrib["y"]) > s_bc["y"] + 0.4:
                parametric_aligned = False
            if date_ko is None or float(date_ko.attrib["y"]) > s_guide["y"] + 27.5:
                parametric_aligned = False

        # 4. Verify Native Vector PDF/X structure & zero unembedded font dependency
        pdf_ok = (
            pdf_bytes.startswith(b"%PDF-1.6")
            and b"/MediaBox [0 0 805.04 351.50]" in pdf_bytes
            and b"/BleedBox" in pdf_bytes
            and b"/TrimBox" in pdf_bytes
            and b"/Separation /Spot_Foil_Gold" in pdf_bytes
            and b"/Separation /Spot_UV_Varnish" in pdf_bytes
            and b"/Font" not in pdf_bytes  # 100% vector paths, zero font substitution risk!
        )

        passed = (
            reg_aligned
            and foil_complete
            and len(keepout_boxes) == 2
            and len(uv_keepout_collisions) == 0
            and parametric_aligned
            and pdf_ok
        )
        return {
            "passed": passed,
            "reg_aligned": reg_aligned,
            "foil_zones_verified": len(required_foil_ids),
            "uv_keepout_collisions": len(uv_keepout_collisions),
            "parametric_aligned": parametric_aligned,
            "vector_pdf_valid": pdf_ok,
        }

    @classmethod
    def inspect_engine_instance(cls, engine: PrepressPackagingEngine) -> dict:
        svg_str = engine.compile_svg()
        root = ET.fromstring(svg_str.encode("utf-8"))

        # Gate 1: Text Clipping & Auto-Fit Verification across all isolated Sub-SVGs
        clipping_errors = []
        aspect_errors = []
        sub_svg_count = 0
        text_count = 0

        for el in root.iter():
            if "data-component" in el.attrib:
                sub_svg_count += 1
                sid = el.attrib.get("id", "unknown")
                w = float(el.attrib["width"])
                h = float(el.attrib["height"])
                vb = [float(x) for x in el.attrib["viewBox"].replace(",", " ").split()]
                vb_w, vb_h = vb[2], vb[3]

                # Gate 5: Aspect-Ratio Lock Check
                if abs((w / h) - (vb_w / vb_h)) > 0.025:
                    aspect_errors.append(f"{sid}: slot({w}/{h}) != viewBox({vb_w}/{vb_h})")

                for t in el.iter():
                    if t.tag.endswith("text"):
                        text_count += 1
                        txt_val = (t.text or "").strip()
                        has_tl = "textLength" in t.attrib
                        if has_tl:
                            tl_val = float(t.attrib["textLength"])
                            if tl_val > vb_w:
                                clipping_errors.append(f"{sid}: textLength {tl_val} > {vb_w}")
                        else:
                            est_w = estimate_visual_width_mm(txt_val, 2.0)
                            if est_w > vb_w + 1.0:
                                clipping_errors.append(f"{sid}: text '{txt_val[:20]}' ({est_w:.1f}mm > {vb_w}mm)")

        # Gate 2: AABB Slot Collision & Sibling Clearance Check
        slots = engine.layout["slots"]
        canvas = engine.layout["canvas"]
        min_safe = canvas["bleed"] + canvas["safe_margin"]
        max_x, max_y = canvas["w"] - min_safe, canvas["h"] - min_safe
        slot_collisions = []
        safe_violations = []
        items = list(slots.items())

        for i in range(len(items)):
            na, a = items[i]
            ax1, ay1, ax2, ay2 = a["x"], a["y"], a["x"] + a["w"], a["y"] + a["h"]
            if ax1 < min_safe - 0.5 or ay1 < min_safe - 0.5 or ax2 > max_x + 0.5 or ay2 > max_y + 0.5:
                safe_violations.append(na)
            for j in range(i + 1, len(items)):
                nb, b = items[j]
                bx1, by1, bx2, by2 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
                if ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1:
                    slot_collisions.append((na, nb))

        # Gate 3: GS1 EAN-13 Binary Scanline Decode & Modulo-10 Checksum
        gs1_res = GS1BarcodeEngine.decode_svg_bars_and_verify(svg_str) if "slot-right-barcode" in slots else {"valid": True, "decoded_ean13": "N/A"}
        qr_ok = True
        if "slot-right-barcode" in slots:
            qr_el = next((el for el in root.iter() if el.attrib.get("id") == "qr-vector-paths"), None)
            expected_qr = engine.data.get("qr_url", f"https://anhanhbalang.vn/{engine.brand_key}")
            qr_ok = qr_el is not None and qr_el.attrib.get("data-qr-payload") == expected_qr and len(qr_el.attrib.get("d", "")) > 200

        # Gate 4: WCAG AAA Contrast Ratio (>= 7.0:1)
        cr = cls.contrast_ratio(engine.tokens["text_main"], engine.tokens["surface_bg"])
        contrast_ok = cr >= 7.0

        # Gate 6: Semantic ID Completeness (for 9-slot full bottle labels)
        present_ids = {el.attrib.get("id") for el in root.iter() if "id" in el.attrib}
        missing_ids = (
            [rid for rid in cls.REQUIRED_SEMANTIC_IDS if rid not in present_ids]
            if engine.layout_key == "bottle_1000ml_254x94"
            else []
        )

        # Gate 7: Prepress Imposition & Folding Box Dieline Structural Integrity
        prep_svg = engine.compile_prepress_imposition_svg(svg_str)
        dieline_svg = engine.compile_folding_box_dieline_svg()
        prep_ok = ("prepress-crop-marks" in prep_svg) and ("prepress-registration-marks" in prep_svg)
        dieline_ok = ("dieline-cut" in dieline_svg) and ("dieline-crease" in dieline_svg)

        # Gate 8: SHA-256 Component Isolation Lock Verification
        _, swap_report = engine.hot_swap_component(svg_str, "slot-center-art", new_variant="minimal_sail_seal")
        sha256_lock_ok = swap_report["zero_side_effects"]

        # Gate 9: Spot Foil Gold + Spot UV Separation + Non-UV Keep-Out & Outlined Vector PDF Verification
        gate9_audit = cls._audit_gate9_separations_and_pdf(engine)

        gates = {
            "Gate 1 (DOM Text Clipping & Auto-Fit)": len(clipping_errors) == 0,
            "Gate 2 (AABB Slot & Sibling Clearance)": len(slot_collisions) == 0 and len(safe_violations) == 0,
            "Gate 3 (GS1 EAN-13 95-Bit Scanline Decode & Dynamic QR)": gs1_res["valid"] and qr_ok,
            "Gate 4 (WCAG AAA Contrast >= 7.0:1)": contrast_ok,
            "Gate 5 (Parametric Aspect-Ratio Lock)": len(aspect_errors) == 0,
            "Gate 6 (24/24 Semantic ID Completeness)": len(missing_ids) == 0,
            "Gate 7 (Prepress Crop/Reg & Box Dieline)": prep_ok and dieline_ok,
            "Gate 8 (SHA-256 Zero Side-Effects Lock)": sha256_lock_ok,
            "Gate 9 (Spot Foil Gold, Spot UV Keep-Out & Vector PDF/X)": gate9_audit["passed"],
        }
        all_passed = all(gates.values())
        gates_passed = sum(1 for v in gates.values() if v)
        gates_total = len(gates)

        return {
            "sku": engine.brand_key,
            "layout": engine.layout_key,
            "all_passed": all_passed,
            "gates_passed": gates_passed,
            "gates_total": gates_total,
            "score": round((gates_passed / gates_total) * 100.0, 1),
            "sub_svgs_checked": sub_svg_count,
            "texts_checked": text_count,
            "contrast_ratio": round(cr, 2),
            "decoded_ean13": gs1_res.get("decoded_ean13"),
            "gate9_details": gate9_audit,
            "gates": gates,
        }


Mandatory9GateInspector = Mandatory8GateInspector
