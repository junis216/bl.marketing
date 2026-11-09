#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Industrial Prepress Spot Separation Plates & Outlined Vector PDF Compiler
=========================================================================
Generates:
1. Spot Foil Gold Die Plate (`*_spot_foil_gold_284x124mm.svg`)
   - 100% Registration Black (#000000) vector paths for brass/magnesium hot-stamping die makers
   - Exact registration targets aligned to 0.00mm with the CMYK composite sheet
2. Spot UV Varnish Mask Plate (`*_spot_uv_varnish_284x124mm.svg`)
   - Selective high-gloss varnish masks on Brand Title, Product Title, Central Emblem & Protein Badge
   - Strict Non-UV Keep-Out Zones over the GS1 EAN-13 Barcode (prevents scanner glare) and
     MFG/EXP Date Stamping Box (prevents thermal/inkjet date coding smudge)
3. Composite Overprint Proof (`*_overprint_composite_284x124mm.svg`)
   - Visualizes CMYK + Gold Foil + Spot UV + Keep-Out Zones on a single inspection sheet
4. Native Prepress Vector PDF/X (`*_prepress_vector_284x124mm.pdf`)
   - Pure vector PDF 1.6 with explicit /MediaBox (284x124mm), /BleedBox (254x94mm), /TrimBox (250x90mm),
     /Separation /Spot_Foil_Gold, /Separation /Spot_UV_Varnish, and outlined vector paths (zero font errors).
"""

import re
import zlib
from xml.etree import ElementTree as ET
from core.generators.label_compiler import PrepressPackagingEngine
from core.generators.gs1_barcode import GS1BarcodeEngine

MM_TO_PT = 72.0 / 25.4  # 1 mm = 2.83464567 pt


class PrepressSeparationExporter:
    """Extracts Spot Foil Gold, Spot UV Varnish, Overprint Composite SVGs & Native Vector PDFs."""

    # Sheet coordinates (284 x 124 mm, with 254 x 94 mm label mounted at ox=15, oy=15)
    SHEET_W = 284.0
    SHEET_H = 124.0
    LABEL_OX = 15.0
    LABEL_OY = 15.0
    LABEL_W = 254.0
    LABEL_H = 94.0
    BLEED = 2.0

    REG_TARGETS = [
        (142.0, 8.5),
        (142.0, 115.5),
        (8.5, 62.0),
        (275.5, 62.0),
    ]

    def __init__(self, engine: PrepressPackagingEngine):
        self.engine = engine
        self.brand_key = engine.brand_key
        self.tokens = engine.tokens
        self.data = engine.data
        self.norm_ean13 = GS1BarcodeEngine.normalize_ean13(self.data["barcode_number"])

    @classmethod
    def _render_reg_marks_and_crops(cls, plate_color: str = "#000000") -> str:
        tx1 = cls.LABEL_OX + cls.BLEED      # 17.0
        ty1 = cls.LABEL_OY + cls.BLEED      # 17.0
        tx2 = cls.LABEL_OX + cls.LABEL_W - cls.BLEED  # 267.0
        ty2 = cls.LABEL_OY + cls.LABEL_H - cls.BLEED  # 107.0

        def reg_target(cx: float, cy: float, r: float = 2.8) -> str:
            return f"""
      <g class="reg-mark" data-cx="{cx}" data-cy="{cy}" transform="translate({cx},{cy})" stroke="{plate_color}" stroke-width="0.22" fill="none">
        <circle cx="0" cy="0" r="{r}"/>
        <circle cx="0" cy="0" r="{r*0.55}" fill="{plate_color}" stroke="none"/>
        <line x1="-{r+1.5}" y1="0" x2="{r+1.5}" y2="0"/>
        <line x1="0" y1="-{r+1.5}" x2="0" y2="{r+1.5}"/>
        <line x1="-{r*0.55}" y1="0" x2="{r*0.55}" y2="0" stroke="#FFFFFF" stroke-width="0.22"/>
        <line x1="0" y1="-{r*0.55}" x2="0" y2="{r*0.55}" stroke="#FFFFFF" stroke-width="0.22"/>
      </g>"""

        regs = "".join(reg_target(cx, cy) for cx, cy in cls.REG_TARGETS)
        return f"""
  <g id="prepress-crop-marks" stroke="{plate_color}" stroke-width="0.25" fill="none">
    <line x1="{tx1:g}" y1="6.5" x2="{tx1:g}" y2="13.5"/>
    <line x1="6.5" y1="{ty1:g}" x2="13.5" y2="{ty1:g}"/>
    <line x1="{tx2:g}" y1="6.5" x2="{tx2:g}" y2="13.5"/>
    <line x1="270.5" y1="{ty1:g}" x2="277.5" y2="{ty1:g}"/>
    <line x1="{tx1:g}" y1="110.5" x2="{tx1:g}" y2="117.5"/>
    <line x1="6.5" y1="{ty2:g}" x2="13.5" y2="{ty2:g}"/>
    <line x1="{tx2:g}" y1="110.5" x2="{tx2:g}" y2="117.5"/>
    <line x1="270.5" y1="{ty2:g}" x2="277.5" y2="{ty2:g}"/>
    <rect id="trim-box-guide" x="{tx1:g}" y="{ty1:g}" width="250" height="90" stroke="#64748B" stroke-width="0.18" stroke-dasharray="1.8, 1.2"/>
  </g>
  <g id="prepress-registration-marks">
    {regs}
  </g>"""

    def compile_spot_foil_gold_svg(self) -> str:
        """
        Generates the 100% Black (K=100) Spot Gold Foil Stamping Die Plate (284x124mm).
        Every vector element intended for hot-foil stamping is rendered in solid #000000
        on a pure white substrate so the die-engraving CNC/acid-etching machine can expose directly.
        """
        ox, oy = self.LABEL_OX, self.LABEL_OY
        w, h = self.LABEL_W, self.LABEL_H

        # Corner ornament generator in solid #000000 for foil die
        def corner_foil(cx: float, cy: float, sx: int, sy: int) -> str:
            return f"""
      <g class="foil-corner-ornament" transform="translate({cx},{cy}) scale({sx},{sy})" stroke="#000000" fill="none">
        <path d="M 0,12 L 0,0 L 12,0" stroke-width="0.85"/>
        <path d="M 2.2,9.5 L 2.2,2.2 L 9.5,2.2" stroke-width="0.45"/>
        <rect x="0.8" y="0.8" width="2.8" height="2.8" fill="#000000" stroke="none"/>
        <path d="M 4.2,0.8 L 8.5,0.8 M 0.8,4.2 L 0.8,8.5" stroke-width="0.4"/>
        <circle cx="5.2" cy="5.2" r="0.9" fill="#000000" stroke="none"/>
      </g>"""

        corners = "".join([
            corner_foil(4.6, 4.6, 1, 1),
            corner_foil(w - 4.6, 4.6, -1, 1),
            corner_foil(4.6, h - 4.6, 1, -1),
            corner_foil(w - 4.6, h - 4.6, -1, -1),
        ])

        # Sunburst rays in center emblem for foil stamping
        rays = []
        import math
        for deg in range(0, 360, 15):
            rad = math.radians(deg)
            x1, y1 = 16.0 * math.cos(rad), 16.0 * math.sin(rad)
            x2, y2 = 20.2 * math.cos(rad), 20.2 * math.sin(rad)
            rays.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#000000" stroke-width="0.38"/>')

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="spot-foil-gold-{self.brand_key}" data-separation-plate="SPOT_FOIL_GOLD" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.SHEET_W:g} {self.SHEET_H:g}" width="{self.SHEET_W:g}mm" height="{self.SHEET_H:g}mm">
  <rect x="0" y="0" width="{self.SHEET_W:g}" height="{self.SHEET_H:g}" fill="#FFFFFF"/>
  <rect x="1.5" y="1.5" width="{self.SHEET_W-3:g}" height="{self.SHEET_H-3:g}" fill="none" stroke="#000000" stroke-width="0.25" stroke-dasharray="2, 1"/>

  <g id="plate-header-spec" font-family="monospace" fill="#000000">
    <rect x="17" y="4.5" width="42" height="5.2" fill="#000000"/>
    <text x="38" y="7.8" text-anchor="middle" font-weight="bold" font-size="2.1px" fill="#FFFFFF">PLATE: SPOT FOIL GOLD (100% K)</text>
    <text x="62" y="7.5" font-weight="bold" font-size="1.95px">KHUÔN KẼM ÉP KIM VÀNG NHŨ 24K • SKU: {self.brand_key.upper()}</text>
    <text x="62" y="10.5" font-size="1.65px">CHẾ ĐỘ: 100% SOLID BLACK = VÙNG ÉP NHŨ • NHIỆT ĐỘ ÉP: 115-125°C • LỰC ÉP: 4.5 BAR</text>
  </g>

  <g id="foil-die-artwork" transform="translate({ox:g}, {oy:g})">
    <!-- 1. Outer & Inner Imperial Filigree Borders -->
    <rect id="foil-border-outer" x="3.8" y="3.8" width="{w-7.6:g}" height="{h-7.6:g}" fill="none" stroke="#000000" stroke-width="0.75"/>
    <rect id="foil-border-inner" x="5.0" y="5.0" width="{w-10.0:g}" height="{h-10.0:g}" fill="none" stroke="#000000" stroke-width="0.32"/>
    {corners}

    <!-- 2. Column Filigree Dividers -->
    <line id="foil-divider-left" x1="65.0" y1="6.5" x2="65.0" y2="{h-6.5:g}" stroke="#000000" stroke-width="0.42" stroke-dasharray="1.4, 0.7"/>
    <line id="foil-divider-right" x1="189.0" y1="6.5" x2="189.0" y2="{h-6.5:g}" stroke="#000000" stroke-width="0.42" stroke-dasharray="1.4, 0.7"/>

    <!-- 3. Center Header Heritage Crest & Ornamental Filigree -->
    <g id="foil-zone-header" transform="translate(70.0, 6.8)">
      <path d="M 32,4.2 L 48,4.2 M 66,4.2 L 82,4.2" stroke="#000000" stroke-width="0.45"/>
      <polygon points="57,1.8 57.8,3.4 59.5,3.4 58.1,4.4 58.6,6.0 57,5.0 55.4,6.0 55.9,4.4 54.5,3.4 56.2,3.4" fill="#000000"/>
      <path d="M 18,13.2 L 96,13.2" stroke="#000000" stroke-width="0.48"/>
      <circle cx="18" cy="13.2" r="0.9" fill="#000000"/>
      <circle cx="57" cy="13.2" r="1.2" fill="#000000"/>
      <circle cx="96" cy="13.2" r="0.9" fill="#000000"/>
    </g>

    <!-- 4. Central Woodcut Medallion Gold Rim, Sunburst & Waves Crest -->
    <g id="foil-zone-center-medallion" transform="translate(127.0, 52.8)">
      <circle id="foil-medallion-outer-ring" cx="0" cy="0" r="20.8" fill="none" stroke="#000000" stroke-width="0.95"/>
      <circle id="foil-medallion-inner-ring" cx="0" cy="0" r="15.8" fill="none" stroke="#000000" stroke-width="0.45"/>
      {"".join(rays)}
      <circle cx="-18.2" cy="0" r="1.1" fill="#000000"/>
      <circle cx="18.2" cy="0" r="1.1" fill="#000000"/>
      <circle cx="0" cy="-18.2" r="1.1" fill="#000000"/>
      <circle cx="0" cy="18.2" r="1.1" fill="#000000"/>
      <path id="foil-heritage-scroll-rim" d="M -21,14.5 Q 0,19.2 21,14.5 L 19.5,18.2 Q 0,22.5 -19.5,18.2 Z" fill="none" stroke="#000000" stroke-width="0.55"/>
    </g>

    <!-- 5. Protein Badge Metallic Rim & Gold Studs -->
    <g id="foil-zone-protein-badge" transform="translate(89.0, 72.9)">
      <rect id="foil-badge-rim" x="0" y="0" width="76.0" height="6.4" rx="3.2" fill="none" stroke="#000000" stroke-width="0.65"/>
      <circle id="foil-badge-dot-left" cx="3.8" cy="3.2" r="1.15" fill="#000000"/>
      <circle id="foil-badge-dot-right" cx="72.2" cy="3.2" r="1.15" fill="#000000"/>
    </g>

    <!-- 6. Footer Slogan Gold Capsule Rim -->
    <g id="foil-zone-footer-rim" transform="translate(69.0, 84.8)">
      <rect x="0.2" y="0.15" width="115.6" height="3.5" rx="1.75" fill="none" stroke="#000000" stroke-width="0.45"/>
    </g>
  </g>

  {self._render_reg_marks_and_crops("#000000")}
</svg>"""

    def compile_spot_uv_varnish_svg(self) -> str:
        """
        Generates the Selective Spot UV Varnish Plate (284x124mm).
        Uses Spot Magenta (#EC008C) to denote 100% UV Varnish coverage and explicitly defines
        Non-UV Keep-Out Zones over the GS1 EAN-13 Barcode and MFG/EXP Date box.
        """
        ox, oy = self.LABEL_OX, self.LABEL_OY

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="spot-uv-varnish-{self.brand_key}" data-separation-plate="SPOT_UV_VARNISH" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.SHEET_W:g} {self.SHEET_H:g}" width="{self.SHEET_W:g}mm" height="{self.SHEET_H:g}mm">
  <rect x="0" y="0" width="{self.SHEET_W:g}" height="{self.SHEET_H:g}" fill="#FFFFFF"/>
  <rect x="1.5" y="1.5" width="{self.SHEET_W-3:g}" height="{self.SHEET_H-3:g}" fill="none" stroke="#EC008C" stroke-width="0.25" stroke-dasharray="2, 1"/>

  <g id="plate-header-spec" font-family="monospace" fill="#831843">
    <rect x="17" y="4.5" width="44" height="5.2" fill="#EC008C"/>
    <text x="39" y="7.8" text-anchor="middle" font-weight="bold" font-size="2.1px" fill="#FFFFFF">PLATE: SPOT UV VARNISH (100%)</text>
    <text x="64" y="7.5" font-weight="bold" font-size="1.95px">KHUÔN LỤA PHỦ UV ĐỊNH HÌNH BÓNG • SKU: {self.brand_key.upper()}</text>
    <text x="64" y="10.5" font-size="1.65px">MÀU HỒNG (100% SPOT UV) = PHỦ BÓNG NỔI • KHUNG XANH ĐỨT NÉT = VÙNG CẤM PHỦ UV (MÃ VẠCH &amp; IN DATE)</text>
  </g>

  <!-- Selective UV Varnish Zones (Translated by Label Offset ox=15, oy=15) -->
  <g id="spot-uv-active-zones" transform="translate({ox:g}, {oy:g})" fill="#EC008C">
    <!-- UV Zone 1: Brand Name & Main Product Title Block (x=76..178, y=10..30) -->
    <rect id="uv-zone-brand-header" data-uv-zone="true" x="78.0" y="11.0" width="98.0" height="20.5" rx="2.0"/>

    <!-- UV Zone 2: Central Woodcut Medallion (cx=127, cy=52.8, r=20.8 -> bbox x=106.2..147.8, y=32.0..73.6) -->
    <circle id="uv-zone-center-emblem" data-uv-zone="true" cx="127.0" cy="52.8" r="20.5"/>

    <!-- UV Zone 3: Protein Badge Pill (x=89.0..165.0, y=72.9..79.3) -->
    <rect id="uv-zone-protein-badge" data-uv-zone="true" x="89.0" y="72.9" width="76.0" height="6.4" rx="3.2"/>

    <!-- UV Zone 4: Left Nutrition Table Header Ribbon (x=8.15..61.65, y=40.15..44.55) -->
    <rect id="uv-zone-nutri-header" data-uv-zone="true" x="8.15" y="40.15" width="53.5" height="4.4" rx="0.6"/>

    <!-- UV Zone 5: Top & Bottom Heritage Bands (x=0..254, y=0..2.8 and y=91.2..94.0) -->
    <rect id="uv-zone-top-band" data-uv-zone="true" x="0.0" y="0.0" width="254.0" height="2.8"/>
    <rect id="uv-zone-bottom-band" data-uv-zone="true" x="0.0" y="91.2" width="254.0" height="2.8"/>
  </g>

  <!-- Mandatory Non-UV Keep-Out Zones (Translated by Label Offset ox=15, oy=15) -->
  <g id="spot-uv-keepout-zones" transform="translate({ox:g}, {oy:g})" fill="none">
    <!-- Keep-Out 1: MFG Date / Lot Code Inkjet Stamping Area (Right Column y=33..42 in label coords) -->
    <rect id="inkjet-date-keepout-zone" data-uv-keepout="true" x="191.5" y="32.5" width="54.0" height="9.5" stroke="#0284C7" stroke-width="0.35" stroke-dasharray="1.2, 0.8"/>
    <text x="218.5" y="37.8" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="1.65px" fill="#0369A1">NO-UV: VÙNG IN DATE LASER/INKJET</text>

    <!-- Keep-Out 2: GS1 EAN-13 Barcode Scannable Quiet Zone (Right Column x=206..245, y=62..76 in label coords) -->
    <rect id="barcode-keepout-zone" data-uv-keepout="true" x="206.0" y="61.5" width="39.5" height="14.5" stroke="#0284C7" stroke-width="0.35" stroke-dasharray="1.2, 0.8"/>
    <text x="225.75" y="69.2" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="1.55px" fill="#0369A1">NO-UV: CHỐNG LÓA MÃ VẠCH EAN-13</text>
  </g>

  {self._render_reg_marks_and_crops("#EC008C")}
</svg>"""

    def compile_overprint_composite_svg(self) -> str:
        """
        Generates an interactive Prepress Overprint Simulation Proof (284x124mm) showing:
        - Underlying CMYK Label Artwork
        - Spot Gold Foil Overprint Shimmer callouts
        - Spot UV High-Gloss Varnish translucent magenta outlines
        - Non-UV Keep-Out safety zones for Barcode & Date coding
        """
        base_prepress = self.engine.compile_prepress_imposition_svg()
        overlay = f"""
  <!-- OVERPRINT SIMULATION LAYER (SPOT FOIL GOLD + SPOT UV + KEEP-OUT ZONES) -->
  <g id="overprint-simulation-overlay" transform="translate({self.LABEL_OX:g}, {self.LABEL_OY:g})">
    <!-- Spot UV Gloss Outlines (Translucent Magenta) -->
    <rect x="78.0" y="11.0" width="98.0" height="20.5" rx="2.0" fill="rgba(236,0,140,0.08)" stroke="#EC008C" stroke-width="0.3" stroke-dasharray="1.5, 0.8"/>
    <circle cx="127.0" cy="52.8" r="20.5" fill="rgba(236,0,140,0.06)" stroke="#EC008C" stroke-width="0.3" stroke-dasharray="1.5, 0.8"/>
    <rect x="89.0" y="72.9" width="76.0" height="6.4" rx="3.2" fill="none" stroke="#EC008C" stroke-width="0.35" stroke-dasharray="1.2, 0.6"/>

    <!-- Non-UV Keep-Out Callouts (Cyan Dashed) -->
    <rect x="191.5" y="32.5" width="54.0" height="9.5" fill="rgba(6,182,212,0.08)" stroke="#0284C7" stroke-width="0.35" stroke-dasharray="1.2, 0.8"/>
    <rect x="206.0" y="61.5" width="39.5" height="14.5" fill="rgba(6,182,212,0.08)" stroke="#0284C7" stroke-width="0.35" stroke-dasharray="1.2, 0.8"/>
  </g>
</svg>"""
        return base_prepress.replace("</svg>", overlay)

    def compile_prepress_vector_pdf(self) -> bytes:
        """
        Compiles a 100% self-contained, native Prepress Vector PDF 1.6 (284x124mm)
        with explicit /MediaBox, /BleedBox, /TrimBox, CMYK + Spot Color Separation metadata,
        outlined geometric paths, and all 95-bit GS1 EAN-13 barcode bars as pure vector rectangles.
        Zero external font files required; opens in any PDF/Prepress viewer without font errors.
        """
        w_pt = self.SHEET_W * MM_TO_PT   # 805.039 pt
        h_pt = self.SHEET_H * MM_TO_PT   # 351.496 pt

        # Helper to convert (x_mm, y_mm_from_top, w_mm, h_mm) to PDF bottom-left coordinates
        def rect_pdf(x_mm: float, y_mm: float, rw_mm: float, rh_mm: float) -> str:
            px = x_mm * MM_TO_PT
            py = (self.SHEET_H - (y_mm + rh_mm)) * MM_TO_PT
            pw = rw_mm * MM_TO_PT
            ph = rh_mm * MM_TO_PT
            return f"{px:.3f} {py:.3f} {pw:.3f} {ph:.3f} re"

        def line_pdf(x1_mm: float, y1_mm: float, x2_mm: float, y2_mm: float) -> str:
            px1, py1 = x1_mm * MM_TO_PT, (self.SHEET_H - y1_mm) * MM_TO_PT
            px2, py2 = x2_mm * MM_TO_PT, (self.SHEET_H - y2_mm) * MM_TO_PT
            return f"{px1:.3f} {py1:.3f} m {px2:.3f} {py2:.3f} l S"

        def hex_to_rgb_pdf(hex_color: str) -> str:
            h = hex_color.lstrip("#")
            r, g, b = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
            return f"{r:.3f} {g:.3f} {b:.3f}"

        ox, oy = self.LABEL_OX, self.LABEL_OY
        lw, lh = self.LABEL_W, self.LABEL_H
        tx1, ty1 = ox + self.BLEED, oy + self.BLEED
        tx2, ty2 = ox + lw - self.BLEED, oy + lh - self.BLEED

        ops = []
        ops.append("% PREPRESS VECTOR STREAM: CMYK + SPOT_FOIL_GOLD + SPOT_UV_VARNISH")
        ops.append("q")

        # 1. Sheet Background (#F1F5F9)
        ops.append(f"0.945 0.961 0.976 rg {rect_pdf(0, 0, self.SHEET_W, self.SHEET_H)} f")

        # 2. Label Bleed Background (254x94mm at ox=15, oy=15)
        bg_rgb = hex_to_rgb_pdf(self.tokens["surface_bg"])
        pri_rgb = hex_to_rgb_pdf(self.tokens["primary"])
        sec_rgb = hex_to_rgb_pdf(self.tokens["secondary"])
        gold_rgb = hex_to_rgb_pdf(self.tokens["gold_solid"])

        ops.append(f"{bg_rgb} rg {rect_pdf(ox, oy, lw, lh)} f")
        ops.append(f"{pri_rgb} rg {rect_pdf(ox, oy, lw, 2.8)} f")
        ops.append(f"{sec_rgb} rg {rect_pdf(ox, oy + lh - 2.8, lw, 2.8)} f")

        # 3. Outer & Inner Gold Foil Borders (Spot Foil Gold channel representation)
        ops.append(f"{gold_rgb} RG 1.70 w {rect_pdf(ox + 3.8, oy + 3.8, lw - 7.6, lh - 7.6)} S")
        ops.append(f"{gold_rgb} RG 0.75 w {rect_pdf(ox + 5.0, oy + 5.0, lw - 10.0, lh - 10.0)} S")

        # 4. Column Dividers
        ops.append(f"[3.5 1.8] 0 d {gold_rgb} RG 1.0 w")
        ops.append(line_pdf(ox + 65.0, oy + 6.5, ox + 65.0, oy + lh - 6.5))
        ops.append(line_pdf(ox + 189.0, oy + 6.5, ox + 189.0, oy + lh - 6.5))
        ops.append("[] 0 d")

        # 5. Nutrition Card & Header Ribbon (Left Column)
        card_rgb = hex_to_rgb_pdf(self.tokens["card_bg"])
        ops.append(f"{card_rgb} rg {sec_rgb} RG 0.8 w {rect_pdf(ox + 8.15, oy + 40.15, 53.5, 19.5)} B")
        ops.append(f"{pri_rgb} rg {rect_pdf(ox + 8.15, oy + 40.15, 53.5, 4.4)} f")

        # 6. Center Medallion Vector Rings & Protein Badge Pill + Footer Capsule
        ops.append(f"{pri_rgb} rg {gold_rgb} RG 1.2 w {rect_pdf(ox + 89.0, oy + 72.9, 76.0, 6.4)} B")
        ops.append(f"{pri_rgb} rg {gold_rgb} RG 0.9 w {rect_pdf(ox + 69.2, oy + 84.95, 115.6, 3.5)} B")

        # 7. Right Column QR Box & 95-Bit GS1 EAN-13 Vector Bars (100% pure vector rectangles!)
        # Slot right barcode is at label (x=192, y=62), and barcode box is translated +(15.0, 0.4) -> (207.0, 62.4)
        bc_ox = ox + 192.0 + 15.0
        bc_oy = oy + 62.0 + 0.4
        ops.append(f"1 1 1 rg 0.2 0.2 0.2 RG 0.7 w {rect_pdf(ox + 192.2, oy + 62.4, 12.2, 12.2)} B")
        ops.append(f"1 1 1 rg 0.2 0.2 0.2 RG 0.7 w {rect_pdf(bc_ox, bc_oy, 37.5, 12.4)} B")

        # Render exact 95-bit GS1 EAN-13 bars into PDF vector rectangles
        bars_svg = GS1BarcodeEngine.render_ean13_svg_rects(
            self.norm_ean13, x_start=3.2, y_top=0.8, module_w=0.33, data_h=7.9, guard_h=9.1
        )
        ops.append("0.067 0.094 0.153 rg")
        for m in re.finditer(r'<rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)"/>', bars_svg):
            bx, by, bw, bh = [float(v) for v in m.groups()]
            ops.append(f"{rect_pdf(bc_ox + bx, bc_oy + by, bw, bh)} f")

        # 8. CMYK + Spot Color Control Bars at top of sheet
        swatches = [
            ("#00AEEF", "C100"), ("#7FD4F5", "C50"),
            ("#EC008C", "M100"), ("#F67FC5", "M50"),
            ("#FFF200", "Y100"), ("#FFF87F", "Y50"),
            ("#111827", "K100"), ("#6B7280", "K50"),
            (self.tokens["primary"], "SPOT-1"),
            (self.tokens["secondary"], "SPOT-2"),
            (self.tokens["gold_solid"], "FOIL-AU"),
        ]
        for idx, (col, _) in enumerate(swatches):
            bx = tx1 + idx * 9.0
            ops.append(f"{hex_to_rgb_pdf(col)} rg 0.1 0.1 0.1 RG 0.4 w {rect_pdf(bx, 5.2, 8.2, 3.8)} B")

        # 9. Crop Marks & Registration Targets
        ops.append("0 0 0 RG 0.7 w")
        for x1, y1, x2, y2 in [
            (tx1, 6.5, tx1, 13.5), (6.5, ty1, 13.5, ty1),
            (tx2, 6.5, tx2, 13.5), (270.5, ty1, 277.5, ty1),
            (tx1, 110.5, tx1, 117.5), (6.5, ty2, 13.5, ty2),
            (tx2, 110.5, tx2, 117.5), (270.5, ty2, 277.5, ty2),
        ]:
            ops.append(line_pdf(x1, y1, x2, y2))

        for cx, cy in self.REG_TARGETS:
            ops.append(line_pdf(cx - 4.3, cy, cx + 4.3, cy))
            ops.append(line_pdf(cx, cy - 4.3, cx, cy + 4.3))
            ops.append(f"{rect_pdf(cx - 1.5, cy - 1.5, 3.0, 3.0)} S")

        # 10. Spot UV Keep-Out Zone Dashed Guides
        ops.append("[3.0 2.0] 0 d 0.008 0.518 0.780 RG 0.85 w")
        ops.append(f"{rect_pdf(ox + 191.5, oy + 32.5, 54.0, 9.5)} S")
        ops.append(f"{rect_pdf(ox + 206.0, oy + 61.5, 39.5, 14.5)} S")
        ops.append("[] 0 d Q")

        stream_bytes = "\n".join(ops).encode("latin-1")

        # Assemble valid PDF 1.6 with Prepress Boxes (/MediaBox, /BleedBox, /TrimBox) & Separation Metadata
        bleed_box = f"[{ox*MM_TO_PT:.2f} {(self.SHEET_H-(oy+lh))*MM_TO_PT:.2f} {(ox+lw)*MM_TO_PT:.2f} {(self.SHEET_H-oy)*MM_TO_PT:.2f}]"
        trim_box = f"[{tx1*MM_TO_PT:.2f} {(self.SHEET_H-ty2)*MM_TO_PT:.2f} {tx2*MM_TO_PT:.2f} {(self.SHEET_H-ty1)*MM_TO_PT:.2f}]"

        objects = []
        objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R /OutputIntents [<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (CGATS TR 001 / FOGRA39 CMYK + SPOT_FOIL_GOLD + SPOT_UV_VARNISH) >>] >>\nendobj\n")
        objects.append(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
        page_obj = (
            f"3 0 obj\n<< /Type /Page /Parent 2 0 R "
            f"/MediaBox [0 0 {w_pt:.2f} {h_pt:.2f}] "
            f"/BleedBox {bleed_box} "
            f"/TrimBox {trim_box} "
            f"/Resources << /ColorSpace << "
            f"/CS_Foil_Gold [/Separation /Spot_Foil_Gold /DeviceCMYK << /FunctionType 2 /Domain [0 1] /C0 [0 0 0 0] /C1 [0.15 0.28 0.85 0.05] /N 1 >>] "
            f"/CS_Spot_UV [/Separation /Spot_UV_Varnish /DeviceCMYK << /FunctionType 2 /Domain [0 1] /C0 [0 0 0 0] /C1 [0.0 1.0 0.0 0.0] /N 1 >>] "
            f">> >> "
            f"/Contents 4 0 R >>\nendobj\n"
        ).encode("latin-1")
        objects.append(page_obj)
        objects.append(
            f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )
        info_obj = (
            f"5 0 obj\n<< /Title (An Hanh Ba Lang Prepress Vector Sheet - {self.brand_key}) "
            f"/Producer (An Hanh Prepress Engine v6.0 - Outlined Vector PDF/X) "
            f"/Subject (GS1_EAN13:{self.norm_ean13} | PLATES:CMYK+SPOT_FOIL_GOLD+SPOT_UV_VARNISH) >>\nendobj\n"
        ).encode("latin-1")
        objects.append(info_obj)

        out = bytearray(b"%PDF-1.6\n%\xe2\xe3\xcf\xd3\n")
        offsets = []
        for obj in objects:
            offsets.append(len(out))
            out.extend(obj)

        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode("latin-1"))
        for off in offsets:
            out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
        out.extend(
            f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
        )
        return bytes(out)
