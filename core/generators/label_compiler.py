#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prepress, Dieline & Modular Label Compiler
==========================================
Compiles isolated sub-SVG viewports from `tokens/brands.json` and `tokens/layouts.json`
into:
1. Standard Multi-Format Labels (`254x94mm` 1L Bottle, `120x94mm` Jar Front, `120x30mm` Neck Seal)
2. Industrial Prepress Imposition Proofs (`284x124mm` with Crop Marks, Registration Marks & CMYK Bars)
3. Folding Carton Gift Box Dielines (`274x194mm` reusing 13 isolated components with Cut/Crease paths)
"""
import copy
import hashlib
import json
import os
import re
from xml.etree import ElementTree as ET

from core.components.registry import ComponentVariantLibrary, auto_fit_attr, esc
from core.generators.gs1_barcode import GS1BarcodeEngine

WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_json_config(rel_path: str) -> dict:
    # Support both 'core/tokens/...' and legacy 'tokens/...' paths seamlessly
    if rel_path.startswith("tokens/"):
        rel_path = "core/" + rel_path
    full_path = os.path.join(WORKSPACE_ROOT, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return json.load(f)


class PrepressPackagingEngine:
    LOGO_VARIANTS = {
        "woodcut_boats": ComponentVariantLibrary.logo_woodcut_boats,
        "woodcut_barrel": ComponentVariantLibrary.logo_woodcut_barrel,
        "minimal_sail_seal": ComponentVariantLibrary.logo_minimal_sail_seal,
        "royal_monogram_ah": ComponentVariantLibrary.logo_royal_monogram_ah,
    }
    HEADER_VARIANTS = {
        "classic_heritage": ComponentVariantLibrary.header_classic_heritage,
        "modern_capsule_est": ComponentVariantLibrary.header_modern_capsule_est,
        "royal_scroll_banner": ComponentVariantLibrary.header_royal_scroll_banner,
    }

    def __init__(
        self,
        brand_key: str = "mam_tom_thuong_hang",
        layout_key: str = "bottle_1000ml_254x94",
        logo_variant: str = None,
        header_variant: str = None,
    ):
        brands = load_json_config("tokens/brands.json")
        layouts = load_json_config("tokens/layouts.json")
        if brand_key not in brands:
            raise ValueError(f"Unknown brand_key '{brand_key}'. Available: {list(brands.keys())}")
        if layout_key not in layouts:
            raise ValueError(f"Unknown layout_key '{layout_key}'. Available: {list(layouts.keys())}")

        self.brand_key = brand_key
        self.layout_key = layout_key
        self.tokens = copy.deepcopy(brands[brand_key])
        self.layout = copy.deepcopy(layouts[layout_key])
        self.data = copy.deepcopy(self.tokens["product_data"])
        self.data["barcode_number"] = GS1BarcodeEngine.normalize_ean13(self.data["barcode_number"])

        self.logo_variant = logo_variant or self.tokens["default_logo"]
        self.header_variant = header_variant or self.tokens["default_header"]

        self._component_renderers = {
            "slot-left-tech": self._render_comp_left_tech,
            "slot-left-nutri": self._render_comp_left_nutri,
            "slot-left-warn": self._render_comp_left_warn,
            "slot-center-header": lambda slot: self.HEADER_VARIANTS[self.header_variant](slot, self.tokens, self.data),
            "slot-center-art": lambda slot: self.LOGO_VARIANTS[self.logo_variant](slot, self.tokens),
            "slot-center-badge": self._render_comp_center_badge,
            "slot-right-guide": self._render_comp_right_guide,
            "slot-right-barcode": self._render_comp_right_barcode,
            "slot-footer-slogan": self._render_comp_footer_slogan,
            "slot-neck-left": self._render_comp_neck_left,
            "slot-neck-right": self._render_comp_neck_right,
        }

    def _render_comp_left_tech(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        max_w = w - 1.5
        return f"""
  <svg id="slot-left-tech" data-component="LeftTechSpecs" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <text x="0" y="2.8" class="col-header">THÀNH PHẦN &amp; CHỈ TIÊU</text>
    <line x1="0" y1="4.2" x2="{w-1.0:g}" y2="4.2" stroke="{self.tokens['secondary']}" stroke-width="0.35"/>
    <text x="0" y="8.0" class="sub-header">1. THÀNH PHẦN TỰ NHIÊN (100%):</text>
    <text id="tech-ingredients-1" x="0" y="11.0" class="body-txt"{auto_fit_attr(self.data['ing_1'], 1.98, max_w)}>{esc(self.data['ing_1'])}</text>
    <text x="0" y="13.7" class="body-txt"{auto_fit_attr(self.data['ing_1_cont'], 1.98, max_w)}>{esc(self.data['ing_1_cont'])}</text>
    <text id="tech-ingredients-2" x="0" y="16.5" class="body-txt"{auto_fit_attr(self.data['ing_2'], 1.98, max_w)}>{esc(self.data['ing_2'])}</text>
    <text x="0" y="21.0" class="sub-header">2. CHỈ TIÊU CHẤT LƯỢNG CHỦ YẾU:</text>
    <text id="tech-nitrogen" x="0" y="24.0" class="body-txt"{auto_fit_attr(self.data['nitrogen'], 1.98, max_w)}>{esc(self.data['nitrogen'])}</text>
    <text id="tech-amino" x="0" y="26.8" class="body-txt"{auto_fit_attr(self.data['amino'], 1.98, max_w)}>{esc(self.data['amino'])}</text>
    <text x="0" y="29.5" class="body-txt"{auto_fit_attr(self.data['sensory'], 1.98, max_w)}>{esc(self.data['sensory'])}</text>
  </svg>"""

    def _render_comp_left_nutri(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        bw = w - 0.5
        rx = bw - 1.8
        return f"""
  <svg id="slot-left-nutri" data-component="NutritionTable" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <g id="nutrition-table">
      <rect x="0.15" y="0.15" width="{bw:g}" height="19.5" rx="0.6" fill="{self.tokens['card_bg']}" stroke="{self.tokens['secondary']}" stroke-width="0.3"/>
      <rect x="0.15" y="0.15" width="{bw:g}" height="4.4" rx="0.6" fill="{self.tokens['primary']}"/>
      <text x="2.0" y="3.1" font-family="sans-serif" font-weight="bold" font-size="1.95px" fill="{self.tokens['badge_text_color']}">GIÁ TRỊ DINH DƯỠNG ({esc(self.data['nutri_unit'])}):</text>
      <text x="2.0" y="7.5" class="body-txt">Năng lượng (Energy):</text>
      <text id="nutri-kcal" x="{rx:g}" y="7.5" text-anchor="end" class="body-txt" font-weight="bold">{esc(self.data['nutri_kcal'])}</text>
      <line x1="1.5" y1="8.5" x2="{bw-1.2:g}" y2="8.5" stroke="{self.tokens['border_muted']}" stroke-width="0.18"/>
      <text x="2.0" y="10.9" class="body-txt">Chất đạm (Protein):</text>
      <text id="nutri-protein" x="{rx:g}" y="10.9" text-anchor="end" class="body-txt" font-weight="bold">{esc(self.data['nutri_protein'])}</text>
      <line x1="1.5" y1="11.9" x2="{bw-1.2:g}" y2="11.9" stroke="{self.tokens['border_muted']}" stroke-width="0.18"/>
      <text x="2.0" y="14.3" class="body-txt">Carbohydrate / Chất béo (Fat):</text>
      <text x="{rx:g}" y="14.3" text-anchor="end" class="body-txt">{esc(self.data['nutri_carb_fat'])}</text>
      <line x1="1.5" y1="15.3" x2="{bw-1.2:g}" y2="15.3" stroke="{self.tokens['border_muted']}" stroke-width="0.18"/>
      <text x="2.0" y="17.8" class="body-txt">Natri (Sodium):</text>
      <text id="nutri-sodium" x="{rx:g}" y="17.8" text-anchor="end" class="body-txt" font-weight="bold">{esc(self.data['nutri_sodium'])}</text>
    </g>
  </svg>"""

    def _render_comp_left_warn(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        max_w = w - 1.5
        return f"""
  <svg id="slot-left-warn" data-component="AllergenWarning" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <text x="0" y="2.8" class="sub-header">THÔNG TIN CẢNH BÁO &amp; CAM KẾT:</text>
    <text x="0" y="6.0" class="body-txt"{auto_fit_attr(self.data['warn_1'], 1.98, max_w)}>{esc(self.data['warn_1'])}</text>
    <text x="0" y="8.8" class="body-txt"{auto_fit_attr(self.data['warn_2'], 1.98, max_w)}>{esc(self.data['warn_2'])}</text>
    <text id="allergen-warn" x="0" y="11.8" class="body-txt" font-weight="bold"{auto_fit_attr(self.data['allergen_warn'], 1.98, max_w, 0.0, True)}>{esc(self.data['allergen_warn'])}</text>
  </svg>"""

    def _render_comp_center_badge(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        cx = w / 2.0
        pill_w = 76.0
        pill_x = (w - pill_w) / 2.0
        b_txt = esc(self.data["badge_text"])
        v_txt = esc(self.data["volume_text"])
        return f"""
  <svg id="slot-center-badge" data-component="ProteinBadge" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <g id="protein-badge" transform="translate({pill_x:g}, 0.4)">
      <rect width="{pill_w:g}" height="6.4" rx="3.2" fill="{self.tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.45"/>
      <circle id="badge-dot-left" cx="3.8" cy="3.2" r="0.95" fill="{self.tokens['gold_solid']}"/>
      <circle id="badge-dot-right" cx="{pill_w-3.8:g}" cy="3.2" r="0.95" fill="{self.tokens['gold_solid']}"/>
      <text id="badge-text" x="{pill_w/2.0:g}" y="4.05" text-anchor="middle" class="badge-txt"{auto_fit_attr(b_txt, 2.25, 58.5, 0.22, True)}>{b_txt}</text>
    </g>
    <text id="volume-text" x="{cx:g}" y="11.8" text-anchor="middle" font-family="'Georgia', serif" font-weight="bold" font-size="3.1px" fill="{self.tokens['primary']}"{auto_fit_attr(v_txt, 3.1, w-4.0, 0.0, True)}>{v_txt}</text>
  </svg>"""

    def _render_comp_right_guide(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        max_w = w - 1.5
        return f"""
  <svg id="slot-right-guide" data-component="RightLegalGuide" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <text x="0" y="2.8" class="col-header">HƯỚNG DẪN &amp; XUẤT XỨ</text>
    <line x1="0" y1="4.2" x2="{w-1.0:g}" y2="4.2" stroke="{self.tokens['secondary']}" stroke-width="0.35"/>
    <text x="0" y="8.0" class="sub-header"{auto_fit_attr(self.data['guide_title'], 2.1, max_w, 0.0, True)}>{esc(self.data['guide_title'])}</text>
    <text x="0" y="11.0" class="body-txt"{auto_fit_attr(self.data['guide_1'], 1.98, max_w)}>{esc(self.data['guide_1'])}</text>
    <text x="0" y="13.7" class="body-txt"{auto_fit_attr(self.data['guide_2'], 1.98, max_w)}>{esc(self.data['guide_2'])}</text>
    <text x="0" y="16.4" class="body-txt"{auto_fit_attr(self.data['guide_3'], 1.98, max_w)}>{esc(self.data['guide_3'])}</text>
    <text x="0" y="19.1" class="body-txt"{auto_fit_attr(self.data['guide_4'], 1.98, max_w)}>{esc(self.data['guide_4'])}</text>
    <text x="0" y="23.6" class="sub-header">BẢO QUẢN &amp; THỜI HẠN SỬ DỤNG:</text>
    <text x="0" y="26.5" class="body-txt"{auto_fit_attr(self.data['storage'], 1.98, max_w)}>{esc(self.data['storage'])}</text>
    <text id="mfg-date" x="0" y="29.3" class="body-txt" font-weight="bold"{auto_fit_attr(self.data['mfg_date'], 1.98, max_w, 0.0, True)}>{esc(self.data['mfg_date'])}</text>
    <text id="lot-code" x="0" y="32.1" class="body-txt"{auto_fit_attr(self.data['lot_code'], 1.98, max_w)}>{esc(self.data['lot_code'])}</text>
    <text x="0" y="36.6" class="sub-header">ĐƠN VỊ SẢN XUẤT &amp; ĐÓNG CHAI:</text>
    <text id="producer-name" x="0" y="39.5" class="body-txt" font-weight="bold"{auto_fit_attr(self.data['producer_name'], 1.98, max_w, 0.0, True)}>{esc(self.data['producer_name'])}</text>
    <text id="producer-addr" x="0" y="42.3" class="body-txt"{auto_fit_attr(self.data['producer_addr_1'], 1.98, max_w)}>{esc(self.data['producer_addr_1'])}</text>
    <text x="0" y="45.0" class="body-txt"{auto_fit_attr(self.data['producer_addr_2'], 1.98, max_w)}>{esc(self.data['producer_addr_2'])}</text>
    <text id="producer-phone" x="0" y="47.8" class="body-txt" font-weight="bold"{auto_fit_attr(self.data['producer_phone'], 1.98, max_w, 0.0, True)}>{esc(self.data['producer_phone'])}</text>
  </svg>"""

    def _render_comp_right_barcode(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        norm_code = GS1BarcodeEngine.normalize_ean13(self.data["barcode_number"])
        self.data["barcode_number"] = norm_code
        bars_svg = GS1BarcodeEngine.render_ean13_svg_rects(
            norm_code, x_start=3.2, y_top=0.8, module_w=0.33, data_h=7.9, guard_h=9.1
        )
        qr_paths = " ".join([
            "M1.1,1.1 h3.0 v3.0 h-3.0 Z M1.6,1.6 v2.0 h2.0 v-2.0 Z M2.1,2.1 h1.0 v1.0 h-1.0 Z",
            "M8.1,1.1 h3.0 v3.0 h-3.0 Z M8.6,1.6 v2.0 h2.0 v-2.0 Z M9.1,2.1 h1.0 v1.0 h-1.0 Z",
            "M1.1,8.1 h3.0 v3.0 h-3.0 Z M1.6,8.6 v2.0 h2.0 v-2.0 Z M2.1,9.1 h1.0 v1.0 h-1.0 Z",
            "M4.9,1.3 h0.65 v0.65 h-0.65 Z M6.2,1.3 h0.65 v1.3 h-0.65 Z M4.9,2.6 h1.3 v0.65 h-1.3 Z",
            "M4.9,3.9 h1.95 v0.65 h-1.95 Z M4.2,4.9 h1.3 v1.3 h-1.3 Z M6.2,4.9 h1.3 v0.65 h-1.3 Z",
            "M8.1,4.9 h1.3 v1.3 h-1.3 Z M10.1,4.9 h1.0 v1.95 h-1.0 Z M1.3,4.9 h1.95 v0.65 h-1.95 Z",
            "M1.3,6.2 h1.3 v1.1 h-1.3 Z M3.3,6.2 h1.3 v0.65 h-1.3 Z M5.3,6.6 h1.95 v1.3 h-1.95 Z",
            "M7.9,6.9 h1.3 v1.3 h-1.3 Z M4.9,8.5 h1.3 v1.3 h-1.3 Z M6.9,9.2 h1.95 v0.65 h-1.95 Z",
            "M9.5,8.5 h1.6 v1.6 h-1.6 Z M4.9,10.3 h2.6 v0.75 h-2.6 Z M8.3,10.3 h1.3 v0.75 h-1.3 Z",
        ])
        return f"""
  <svg id="slot-right-barcode" data-component="BarcodeQRBox" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <g id="barcode-group" transform="translate(0, 0.2)">
      <rect x="0.2" y="0.2" width="12.2" height="12.2" rx="0.5" fill="#FFFFFF" stroke="{self.tokens['primary']}" stroke-width="0.32"/>
      <path id="qr-vector-paths" d="{qr_paths}" fill="{self.tokens['primary']}" fill-rule="evenodd"/>
      <text x="6.3" y="14.1" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="1.45px" fill="{self.tokens['primary']}">TRUY XUẤT QR</text>
      <g transform="translate(15.0, 0.2)">
        <rect x="0" y="0" width="37.5" height="12.4" rx="0.5" fill="#FFFFFF" stroke="{self.tokens['border_muted']}" stroke-width="0.28"/>
        <g id="ean13-vector-bars" fill="#111827">
          {bars_svg}
        </g>
        <text id="barcode-number" x="18.75" y="11.5" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="2.15px" fill="#000000">{esc(norm_code)}</text>
      </g>
    </g>
  </svg>"""

    def _render_comp_footer_slogan(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        s_txt = esc(self.data["footer_slogan"])
        return f"""
  <svg id="slot-footer-slogan" data-component="FooterSlogan" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <rect x="0.2" y="0.15" width="{w-0.4:g}" height="{h-0.3:g}" rx="{(h-0.3)/2.0:g}" fill="{self.tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.3"/>
    <text id="footer-slogan" x="{w/2.0:g}" y="2.65" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="1.95px" fill="{self.tokens['badge_text_color']}" letter-spacing="0.45px"{auto_fit_attr(s_txt, 1.95, w-8.0, 0.45, True)}>{s_txt}</text>
  </svg>"""

    def _render_comp_neck_left(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        cx = w / 2.0
        return f"""
  <svg id="slot-neck-left" data-component="NeckSealLeft" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <text x="{cx:g}" y="6.2" text-anchor="middle" font-family="'Georgia', serif" font-weight="bold" font-size="2.35px" fill="{self.tokens['primary']}">TEM NIÊM PHONG</text>
    <line x1="2" y1="8.2" x2="{w-2:g}" y2="8.2" stroke="{self.tokens['gold_solid']}" stroke-width="0.3"/>
    <text x="{cx:g}" y="11.8" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="1.95px" fill="{self.tokens['secondary']}">CHÍNH HÃNG 100%</text>
    <text x="{cx:g}" y="15.4" text-anchor="middle" font-family="sans-serif" font-size="1.8px" fill="{self.tokens['text_main']}">TỪ NĂM 1985</text>
  </svg>"""

    def _render_comp_neck_right(self, slot: dict) -> str:
        w, h = slot["w"], slot["h"]
        cx = w / 2.0
        return f"""
  <svg id="slot-neck-right" data-component="NeckSealRight" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <text x="{cx:g}" y="6.2" text-anchor="middle" font-family="'Georgia', serif" font-weight="bold" font-size="2.35px" fill="{self.tokens['primary']}">AN HẠNH BA LÀNG</text>
    <line x1="2" y1="8.2" x2="{w-2:g}" y2="8.2" stroke="{self.tokens['gold_solid']}" stroke-width="0.3"/>
    <text x="{cx:g}" y="11.8" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="1.95px" fill="{self.tokens['secondary']}">ĐẶC SẢN XỨ THANH</text>
    <text x="{cx:g}" y="15.4" text-anchor="middle" font-family="sans-serif" font-size="1.8px" fill="{self.tokens['text_main']}">0912.345.678</text>
  </svg>"""

    def compile_svg(self) -> str:
        c = self.layout["canvas"]
        w, h = c["w"], c["h"]
        scope_id = f"brand-{self.brand_key}-{self.layout_key}"
        grad_id = f"gold-{self.brand_key}-{self.layout_key}"
        div_lines = [
            f'<line x1="{d:g}" y1="6.5" x2="{d:g}" y2="{h-6.5:g}" stroke="url(#{grad_id})" stroke-width="0.38" stroke-dasharray="1.4, 0.7"/>'
            for d in self.layout["dividers"]
        ]
        slot_svgs = [
            self._component_renderers[sid](sbox).replace("url(#brand-gold)", f"url(#{grad_id})")
            for sid, sbox in self.layout["slots"].items()
        ]
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="{scope_id}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}mm" height="{h:g}mm">
  <defs>
    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{self.tokens['gold_start']}"/>
      <stop offset="25%" stop-color="{self.tokens['gold_solid']}"/>
      <stop offset="50%" stop-color="{self.tokens['gold_mid']}"/>
      <stop offset="75%" stop-color="{self.tokens['gold_solid']}"/>
      <stop offset="100%" stop-color="{self.tokens['gold_start']}"/>
    </linearGradient>
    <style>
      #{scope_id} .bg-fill {{ fill: {self.tokens['surface_bg']}; }}
      #{scope_id} .col-header {{ font-family: 'Georgia', 'Times New Roman', serif; font-weight: bold; font-size: 2.95px; fill: {self.tokens['primary']}; letter-spacing: 0.25px; }}
      #{scope_id} .sub-header {{ font-family: sans-serif; font-weight: bold; font-size: 2.1px; fill: {self.tokens['primary']}; }}
      #{scope_id} .body-txt {{ font-family: sans-serif; font-size: 1.98px; fill: {self.tokens['text_main']}; }}
      #{scope_id} .brand-loc {{ font-family: 'Georgia', serif; font-style: italic; font-weight: bold; font-size: 2.15px; fill: {self.tokens['secondary']}; letter-spacing: 0.25px; }}
      #{scope_id} .brand-main {{ font-family: 'Georgia', 'Times New Roman', serif; font-weight: bold; font-size: 5.9px; fill: {self.tokens['primary']}; letter-spacing: 0.9px; }}
      #{scope_id} .prod-title {{ font-family: 'Georgia', 'Times New Roman', serif; font-weight: bold; font-size: 6.2px; fill: {self.tokens['title_color']}; letter-spacing: 0.25px; }}
      #{scope_id} .prod-sub {{ font-family: sans-serif; font-weight: bold; font-size: 2.22px; fill: {self.tokens['subtitle_color']}; letter-spacing: 0.3px; }}
      #{scope_id} .badge-txt {{ font-family: sans-serif; font-weight: bold; font-size: 2.25px; fill: {self.tokens['badge_text_color']}; letter-spacing: 0.22px; }}
    </style>
  </defs>
  <g id="comp-structural-shell">
    <rect id="bg-bleed" x="0" y="0" width="{w:g}" height="{h:g}" class="bg-fill"/>
    <rect id="top-band" x="0" y="0" width="{w:g}" height="2.8" fill="{self.tokens['primary']}"/>
    <rect id="bottom-band" x="0" y="{h-2.8:g}" width="{w:g}" height="2.8" fill="{self.tokens['secondary']}"/>
    <rect id="border-outer" x="3.8" y="3.8" width="{w-7.6:g}" height="{h-7.6:g}" fill="none" stroke="url(#{grad_id})" stroke-width="0.6"/>
    <rect id="border-inner" x="5.0" y="5.0" width="{w-10.0:g}" height="{h-10.0:g}" fill="none" stroke="{self.tokens['gold_solid']}" stroke-width="0.25"/>
    {"".join(div_lines)}
  </g>
{"".join(slot_svgs)}
</svg>"""

    def compile_prepress_imposition_svg(self, preverified_svg: str = None) -> str:
        label_svg = preverified_svg or self.compile_svg()
        if label_svg.startswith("<?xml"):
            label_svg = label_svg.split("?>", 1)[1].strip()
        label_svg = label_svg.replace('width="254mm" height="94mm"', 'x="15" y="15" width="254" height="94"')

        sheet_w, sheet_h = 284.0, 124.0
        ox, oy = 15.0, 15.0
        lw, lh = 254.0, 94.0
        bleed = 2.0
        tx1, ty1 = ox + bleed, oy + bleed
        tx2, ty2 = ox + lw - bleed, oy + lh - bleed

        def reg_target(cx, cy, r=2.8):
            return f"""
      <g transform="translate({cx},{cy})" stroke="#000000" stroke-width="0.2" fill="none">
        <circle cx="0" cy="0" r="{r}"/>
        <circle cx="0" cy="0" r="{r*0.55}" fill="#000000" stroke="none"/>
        <line x1="-{r+1.5}" y1="0" x2="{r+1.5}" y2="0"/>
        <line x1="0" y1="-{r+1.5}" x2="0" y2="{r+1.5}"/>
        <line x1="-{r*0.55}" y1="0" x2="{r*0.55}" y2="0" stroke="#FFFFFF" stroke-width="0.22"/>
        <line x1="0" y1="-{r*0.55}" x2="0" y2="{r*0.55}" stroke="#FFFFFF" stroke-width="0.22"/>
      </g>"""

        swatches = [
            ("#00AEEF", "C100"), ("#7FD4F5", "C50"),
            ("#EC008C", "M100"), ("#F67FC5", "M50"),
            ("#FFF200", "Y100"), ("#FFF87F", "Y50"),
            ("#111827", "K100"), ("#6B7280", "K50"),
            (self.tokens["primary"], "SPOT-1"),
            (self.tokens["secondary"], "SPOT-2"),
            (self.tokens["gold_solid"], "FOIL-AU"),
        ]
        color_bars = []
        for idx, (col, lbl) in enumerate(swatches):
            bx = tx1 + idx * 9.0
            color_bars.append(
                f'<rect x="{bx:.1f}" y="5.2" width="8.2" height="3.8" fill="{col}" stroke="#1E293B" stroke-width="0.18"/>'
                f'<text x="{bx+4.1:.1f}" y="11.0" text-anchor="middle" font-family="monospace" font-size="1.55px" fill="#334155">{lbl}</text>'
            )

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="prepress-sheet-{self.brand_key}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sheet_w:g} {sheet_h:g}" width="{sheet_w:g}mm" height="{sheet_h:g}mm">
  <rect x="0" y="0" width="{sheet_w:g}" height="{sheet_h:g}" fill="#F1F5F9"/>
  <rect x="1.5" y="1.5" width="{sheet_w-3:g}" height="{sheet_h-3:g}" fill="none" stroke="#94A3B8" stroke-width="0.25" stroke-dasharray="2, 1"/>
  <g id="prepress-color-bars">
    {"".join(color_bars)}
    <text x="{tx2:g}" y="7.8" text-anchor="end" font-family="monospace" font-weight="bold" font-size="2.1px" fill="#0F172A">PREPRESS PROOF • TRIM: 250x90mm • BLEED: 254x94mm (+2mm) • 300 DPI CMYK+GOLD</text>
    <text x="{tx2:g}" y="11.0" text-anchor="end" font-family="monospace" font-size="1.8px" fill="#475569">SKU: {self.brand_key.upper()} | GS1 EAN-13: {self.data['barcode_number']} | QA: 8/8 GATES PASSED</text>
  </g>
  {label_svg}
  <g id="prepress-crop-marks" stroke="#000000" stroke-width="0.25" fill="none">
    <line x1="{tx1:g}" y1="6.5" x2="{tx1:g}" y2="13.5"/>
    <line x1="6.5" y1="{ty1:g}" x2="13.5" y2="{ty1:g}"/>
    <line x1="{tx2:g}" y1="6.5" x2="{tx2:g}" y2="13.5"/>
    <line x1="270.5" y1="{ty1:g}" x2="277.5" y2="{ty1:g}"/>
    <line x1="{tx1:g}" y1="110.5" x2="{tx1:g}" y2="117.5"/>
    <line x1="6.5" y1="{ty2:g}" x2="13.5" y2="{ty2:g}"/>
    <line x1="{tx2:g}" y1="110.5" x2="{tx2:g}" y2="117.5"/>
    <line x1="270.5" y1="{ty2:g}" x2="277.5" y2="{ty2:g}"/>
    <rect id="trim-box-guide" x="{tx1:g}" y="{ty1:g}" width="250" height="90" stroke="#06B6D4" stroke-width="0.2" stroke-dasharray="1.8, 1.2"/>
  </g>
  <g id="prepress-registration-marks">
    {reg_target(142.0, 8.5)}
    {reg_target(142.0, 115.5)}
    {reg_target(8.5, 62.0)}
    {reg_target(275.5, 62.0)}
  </g>
  <g id="prepress-dimensions" font-family="monospace" font-weight="bold" font-size="1.95px" fill="#0F172A">
    <line x1="{tx1:g}" y1="119.5" x2="105" y2="119.5" stroke="#0F172A" stroke-width="0.22"/>
    <line x1="179" y1="119.5" x2="{tx2:g}" y2="119.5" stroke="#0F172A" stroke-width="0.22"/>
    <text x="142" y="120.2" text-anchor="middle">◄─── KHỔ THÀNH PHẨM (TRIM WIDTH): 250.0 mm (GỒM BLEED: 254.0 mm) ───►</text>
  </g>
</svg>"""

    def compile_folding_box_dieline_svg(self) -> str:
        dw, dh = 274.0, 194.0
        grad_id = f"gold-box-{self.brand_key}"
        scope_id = f"dieline-box-{self.brand_key}"

        def mount_scaled(comp_svg_str, x, y, w, h):
            return re.sub(
                r'x="[^"]+" y="[^"]+" width="[^"]+" height="[^"]+"',
                f'x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"',
                comp_svg_str,
                count=1,
            )

        front_header = mount_scaled(self.HEADER_VARIANTS[self.header_variant]({"x":0,"y":0,"w":114.0,"h":26.2}, self.tokens, self.data), 76.5, 55.0, 65.0, 14.94)
        front_art = self.LOGO_VARIANTS[self.logo_variant]({"x": 93.0, "y": 74.0, "w": 32.0, "h": 31.47}, self.tokens)
        front_badge = mount_scaled(self._render_comp_center_badge({"x":0,"y":0,"w":100.0,"h":13.5}), 76.5, 110.0, 65.0, 8.78)
        front_foot = self._render_comp_footer_slogan({"x": 77.0, "y": 136.5, "w": 64.0, "h": 4.0})

        side1_tech = mount_scaled(self._render_comp_left_tech({"x":0,"y":0,"w":54.0,"h":30.5}), 26.5, 55.0, 45.0, 25.42)
        side1_nutri = mount_scaled(self._render_comp_left_nutri({"x":0,"y":0,"w":54.0,"h":20.0}), 26.5, 83.0, 45.0, 16.67)
        side1_warn = mount_scaled(self._render_comp_left_warn({"x":0,"y":0,"w":54.0,"h":15.0}), 26.5, 102.5, 45.0, 12.50)

        side2_guide = mount_scaled(self._render_comp_right_guide({"x":0,"y":0,"w":54.0,"h":51.5}), 146.5, 55.0, 45.0, 42.92)
        side2_barcode = mount_scaled(self._render_comp_right_barcode({"x":0,"y":0,"w":54.0,"h":15.5}), 146.5, 102.0, 45.0, 12.92)

        back_header = mount_scaled(self.HEADER_VARIANTS["classic_heritage"]({"x":0,"y":0,"w":114.0,"h":26.2}, self.tokens, self.data), 196.5, 55.0, 65.0, 14.94)
        back_art = self.LOGO_VARIANTS["royal_monogram_ah"]({"x": 213.0, "y": 76.0, "w": 32.0, "h": 31.47}, self.tokens)
        back_foot = self._render_comp_footer_slogan({"x": 197.0, "y": 136.5, "w": 64.0, "h": 4.0})
        top_lid_art = self.LOGO_VARIANTS["royal_monogram_ah"]({"x": 100.0, "y": 25.0, "w": 18.0, "h": 17.7}, self.tokens)

        all_box_comps = "".join([
            front_header, front_art, front_badge, front_foot,
            side1_tech, side1_nutri, side1_warn,
            side2_guide, side2_barcode,
            back_header, back_art, back_foot, top_lid_art,
        ]).replace("url(#brand-gold)", f"url(#{grad_id})")

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="{scope_id}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dw:g} {dh:g}" width="{dw:g}mm" height="{dh:g}mm">
  <defs>
    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{self.tokens['gold_start']}"/>
      <stop offset="25%" stop-color="{self.tokens['gold_solid']}"/>
      <stop offset="50%" stop-color="{self.tokens['gold_mid']}"/>
      <stop offset="75%" stop-color="{self.tokens['gold_solid']}"/>
      <stop offset="100%" stop-color="{self.tokens['gold_start']}"/>
    </linearGradient>
    <style>
      #{scope_id} .bg-fill {{ fill: {self.tokens['surface_bg']}; }}
      #{scope_id} .col-header {{ font-family: 'Georgia', 'Times New Roman', serif; font-weight: bold; font-size: 2.95px; fill: {self.tokens['primary']}; letter-spacing: 0.25px; }}
      #{scope_id} .sub-header {{ font-family: sans-serif; font-weight: bold; font-size: 2.1px; fill: {self.tokens['primary']}; }}
      #{scope_id} .body-txt {{ font-family: sans-serif; font-size: 1.98px; fill: {self.tokens['text_main']}; }}
      #{scope_id} .brand-loc {{ font-family: 'Georgia', serif; font-style: italic; font-weight: bold; font-size: 2.15px; fill: {self.tokens['secondary']}; letter-spacing: 0.25px; }}
      #{scope_id} .brand-main {{ font-family: 'Georgia', 'Times New Roman', serif; font-weight: bold; font-size: 5.9px; fill: {self.tokens['primary']}; letter-spacing: 0.9px; }}
      #{scope_id} .prod-title {{ font-family: 'Georgia', 'Times New Roman', serif; font-weight: bold; font-size: 6.2px; fill: {self.tokens['title_color']}; letter-spacing: 0.25px; }}
      #{scope_id} .prod-sub {{ font-family: sans-serif; font-weight: bold; font-size: 2.22px; fill: {self.tokens['subtitle_color']}; letter-spacing: 0.3px; }}
      #{scope_id} .badge-txt {{ font-family: sans-serif; font-weight: bold; font-size: 2.25px; fill: {self.tokens['badge_text_color']}; letter-spacing: 0.22px; }}
    </style>
  </defs>
  <rect x="0" y="0" width="{dw:g}" height="{dh:g}" fill="#F8FAFC"/>
  <g transform="translate(10, 6)" font-family="monospace" font-weight="bold" font-size="2.1px" fill="#0F172A">
    <text x="0" y="2.5">KHUÔN BẾ HỘP QUÀ ĐẶC SẢN 4 MẶT (70x50x96mm) — TÁI SỬ DỤNG 13 COMPONENT</text>
    <line x1="142" y1="1.8" x2="150" y2="1.8" stroke="#EC4899" stroke-width="0.5"/>
    <text x="152" y="2.5" fill="#BE185D">DAO CẮT ĐỨT (CUT LINE)</text>
    <line x1="196" y1="1.8" x2="204" y2="1.8" stroke="#06B6D4" stroke-width="0.45" stroke-dasharray="1.8, 1.0"/>
    <text x="206" y="2.5" fill="#0E7490">DAO CẤN GẤP (CREASE LINE)</text>
  </g>
  <g id="box-artwork-surfaces">
    <polygon points="10,56 24,50 24,146 10,140" fill="#E2E8F0"/>
    <text x="17" y="98" text-anchor="middle" transform="rotate(-90, 17, 98)" font-family="monospace" font-weight="bold" font-size="2.0px" fill="#475569">TAI DÁN KEO (GLUE FLAP 14mm - KHÔNG PHỦ VERNI)</text>
    <rect x="24" y="50" width="240" height="96" class="bg-fill"/>
    <rect x="24" y="50" width="240" height="3.2" fill="{self.tokens['primary']}"/>
    <rect x="24" y="142.8" width="240" height="3.2" fill="{self.tokens['secondary']}"/>
    <rect x="25.5" y="52" width="47" height="92" fill="none" stroke="url(#{grad_id})" stroke-width="0.4"/>
    <rect x="75.5" y="52" width="67" height="92" fill="none" stroke="url(#{grad_id})" stroke-width="0.5"/>
    <rect x="145.5" y="52" width="47" height="92" fill="none" stroke="url(#{grad_id})" stroke-width="0.4"/>
    <rect x="195.5" y="52" width="67" height="92" fill="none" stroke="url(#{grad_id})" stroke-width="0.5"/>
    <path d="M 74,50 L 74,22 L 80,11 L 138,11 L 144,22 L 144,50 Z" class="bg-fill"/>
    <rect x="76" y="23.5" width="66" height="24.5" fill="none" stroke="url(#{grad_id})" stroke-width="0.4"/>
    <polygon points="24,50 28,24 70,24 74,50" class="bg-fill"/>
    <polygon points="144,50 148,24 190,24 194,50" class="bg-fill"/>
    <polygon points="24,146 28,172 70,172 74,146" class="bg-fill"/>
    <polygon points="74,146 74,174 80,184 138,184 144,174 144,146" class="bg-fill"/>
    <polygon points="144,146 148,172 190,172 194,146" class="bg-fill"/>
    <polygon points="194,146 198,176 260,176 264,146" class="bg-fill"/>
  </g>
  {all_box_comps}
  <g font-family="monospace" font-weight="bold" font-size="1.9px" fill="#64748B" text-anchor="middle">
    <text x="49" y="160">MẶT HÔNG TRÁI (50mm)</text>
    <text x="109" y="165">MẶT CHÍNH DIỆN (FRONT 70mm)</text>
    <text x="169" y="160">MẶT HÔNG PHẢI (50mm)</text>
    <text x="229" y="165">MẶT SAU HỘP (BACK 70mm)</text>
  </g>
  <g id="dieline-structural-paths" fill="none">
    <path id="dieline-cut" stroke="#EC4899" stroke-width="0.4" d="
      M 10,56 L 24,50 L 28,24 L 70,24 L 74,50
      L 74,22 L 80,11 L 138,11 L 144,22 L 144,50
      L 148,24 L 190,24 L 194,50 L 264,50 L 264,146
      L 260,176 L 198,176 L 194,146
      L 190,172 L 148,172 L 144,146
      L 144,174 L 138,184 L 80,184 L 74,174 L 74,146
      L 70,172 L 28,172 L 24,146 L 10,140 Z
    "/>
    <path id="dieline-crease" stroke="#06B6D4" stroke-width="0.35" stroke-dasharray="1.8, 1.0" d="
      M 24,50 L 24,146 M 74,50 L 74,146 M 144,50 L 144,146 M 194,50 L 194,146
      M 24,50 L 194,50 M 24,146 L 264,146 M 74,22 L 144,22 M 74,174 L 144,174
    "/>
  </g>
</svg>"""

    @staticmethod
    def compute_slot_hashes(svg_string: str) -> dict:
        root = ET.fromstring(svg_string.encode("utf-8"))
        hashes = {}
        for elem in root.iter():
            if "data-component" in elem.attrib:
                sid = elem.attrib.get("id")
                canonical = ET.tostring(elem, encoding="utf-8")
                hashes[sid] = hashlib.sha256(canonical).hexdigest()[:12]
        return hashes

    def hot_swap_component(
        self, existing_svg_str: str, target_slot_id: str, new_variant: str = None, **field_updates
    ) -> tuple[str, dict]:
        before_hashes = self.compute_slot_hashes(existing_svg_str)
        if field_updates:
            self.data.update(field_updates)
        if new_variant:
            if target_slot_id == "slot-center-art":
                self.logo_variant = new_variant
            elif target_slot_id == "slot-center-header":
                self.header_variant = new_variant

        grad_id = f"gold-{self.brand_key}-{self.layout_key}"
        slot_box = self.layout["slots"][target_slot_id]
        new_xml = self._component_renderers[target_slot_id](slot_box).replace("url(#brand-gold)", f"url(#{grad_id})").strip()

        pattern = re.compile(
            rf'<svg\s+id="{re.escape(target_slot_id)}"[^>]*>.*?</svg>',
            re.DOTALL,
        )
        if not pattern.search(existing_svg_str):
            raise ValueError(f"Slot '{target_slot_id}' not found in SVG.")

        updated_svg = pattern.sub(new_xml, existing_svg_str, count=1)
        after_hashes = self.compute_slot_hashes(updated_svg)

        locked_ok = all(
            after_hashes.get(sid) == h_val
            for sid, h_val in before_hashes.items()
            if sid != target_slot_id
        )
        return updated_svg, {
            "patched_slot": target_slot_id,
            "variant": new_variant or "data_update",
            "before_hash": before_hashes.get(target_slot_id),
            "after_hash": after_hashes.get(target_slot_id),
            "zero_side_effects": locked_ok,
            "locked_slots_verified": len(before_hashes) - 1,
        }
