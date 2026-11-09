#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hot-Swappable Component & Variant Library
=========================================
Contains all isolated SVG component renderers (`<svg data-component="..." overflow="hidden">`)
and visual auto-fit helpers so any component can be modified or swapped with zero side-effects.
"""
import html
import math


def esc(val: str) -> str:
    s = str(val).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return html.escape(s, quote=False)


def estimate_visual_width_mm(
    text: str, font_size_px: float, letter_spacing_px: float = 0.0, is_bold: bool = False
) -> float:
    clean = str(text).replace("&amp;", "&")
    width = 0.0
    for ch in clean:
        if ch in "MWĐƯƠ@#%&":
            f = 0.82
        elif ch.isupper():
            f = 0.68
        elif ch in "il1.,:;|!I' ":
            f = 0.32
        elif ch in "•—–-()/":
            f = 0.50
        else:
            f = 0.54
        if is_bold:
            f *= 1.06
        width += f * font_size_px + letter_spacing_px
    return width


def auto_fit_attr(
    text: str,
    font_size_px: float,
    max_width_mm: float,
    letter_spacing_px: float = 0.0,
    is_bold: bool = False,
) -> str:
    est_w = estimate_visual_width_mm(text, font_size_px, letter_spacing_px, is_bold)
    if est_w > max_width_mm:
        return f' textLength="{max_width_mm:.1f}" lengthAdjust="spacingAndGlyphs"'
    return ""


class ComponentVariantLibrary:
    @staticmethod
    def logo_woodcut_boats(slot: dict, tokens: dict) -> str:
        w, h = slot["w"], slot["h"]
        ring_ticks = [
            f"M{12.35*math.cos(i*2*math.pi/48):.2f},{12.35*math.sin(i*2*math.pi/48):.2f} "
            f"L{13.15*math.cos(i*2*math.pi/48):.2f},{13.15*math.sin(i*2*math.pi/48):.2f}"
            for i in range(48)
        ]
        rays = []
        for i in range(15):
            deg = -168 + i * 12
            rad, rad_l, rad_r = math.radians(deg), math.radians(deg - 3.2), math.radians(deg + 3.2)
            rays.append(
                f"M{5.0*math.cos(rad_l):.2f},{0.6+5.0*math.sin(rad_l):.2f} "
                f"L{11.4*math.cos(rad):.2f},{0.6+11.4*math.sin(rad):.2f} "
                f"L{5.0*math.cos(rad_r):.2f},{0.6+5.0*math.sin(rad_r):.2f} Z"
            )
        return f"""
  <svg id="slot-center-art" data-component="MedallionArt" data-variant="woodcut_boats" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="-15 -14.75 30 29.5" overflow="hidden">
    <g id="illustration-slot">
      <defs><clipPath id="clip-boats-{tokens['id']}"><circle cx="0" cy="0" r="11.8"/></clipPath></defs>
      <circle cx="0" cy="0" r="14.1" fill="{tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.55"/>
      <circle cx="0" cy="0" r="13.35" fill="none" stroke="{tokens['surface_bg']}" stroke-width="0.22"/>
      <path d="{" ".join(ring_ticks)}" stroke="{tokens['gold_solid']}" stroke-width="0.32"/>
      <circle cx="0" cy="0" r="12.2" fill="{tokens['surface_bg']}" stroke="{tokens['secondary']}" stroke-width="0.45"/>
      <g clip-path="url(#clip-boats-{tokens['id']})">
        <rect x="-13" y="-13" width="26" height="26" fill="#FDF8EC"/>
        <path d="{" ".join(rays)}" fill="#EAB308" opacity="0.55"/>
        <circle cx="0" cy="0.8" r="4.7" fill="#D97706" stroke="{tokens['primary']}" stroke-width="0.35"/>
        <circle cx="0" cy="0.8" r="3.9" fill="#F59E0B"/>
        <line x1="-12" y1="0.8" x2="12" y2="0.8" stroke="{tokens['primary']}" stroke-width="0.35"/>
        <g transform="translate(-4.6, 1.4)">
          <path d="M -1.8,-0.6 C -2.4,-3.2 -2.2,-5.8 -0.8,-7.6 L 2.2,-5.4 C 2.6,-3.4 2.5,-1.8 2.1,-0.6 Z" fill="{tokens['gold_solid']}" stroke="{tokens['primary']}" stroke-width="0.32"/>
          <path d="M -1.9,-1.8 L 2.3,-1.6 M -2.1,-3.1 L 2.4,-2.8 M -2.0,-4.4 L 2.3,-4.0" stroke="{tokens['primary']}" stroke-width="0.22"/>
          <line x1="-0.5" y1="-7.8" x2="-0.5" y2="0.2" stroke="{tokens['primary']}" stroke-width="0.38"/>
          <path d="M -4.8,-0.3 L 3.4,-0.3 L 2.4,1.3 L -3.8,1.3 Z" fill="{tokens['secondary']}" stroke="{tokens['primary']}" stroke-width="0.34"/>
        </g>
        <path d="M 0.5,5.0 C 3.5,3.4 8.2,3.0 12.2,3.6 L 12.2,8.5 L 0.5,8.5 Z" fill="{tokens['gold_solid']}" stroke="{tokens['primary']}" stroke-width="0.32"/>
        <g transform="translate(7.4, 2.2)">
          <path d="M -1.5,0.2 C -2.4,1.0 -2.5,2.8 -1.7,4.2 L 1.7,4.2 C 2.5,2.8 2.4,1.0 1.5,0.2 Z" fill="{tokens['secondary']}" stroke="{tokens['primary']}" stroke-width="0.34"/>
          <rect x="-1.6" y="-0.45" width="3.2" height="0.65" rx="0.25" fill="{tokens['gold_solid']}" stroke="{tokens['primary']}" stroke-width="0.28"/>
        </g>
        <path d="M -12.5,5.4 Q -9.5,3.2 -6.5,5.4 T -0.5,5.4 T 5.5,5.4 T 12.5,5.4 L 12.5,12.5 L -12.5,12.5 Z" fill="{tokens['secondary']}" stroke="{tokens['primary']}" stroke-width="0.34"/>
        <path d="M -12.5,7.3 Q -8.8,4.8 -5.2,7.3 T 2.2,7.3 T 9.6,7.3 L 12.5,12.5 L -12.5,12.5 Z" fill="{tokens['gold_solid']}" stroke="{tokens['primary']}" stroke-width="0.34"/>
        <path d="M -12.5,9.0 Q -8.2,6.3 -4.0,9.0 T 4.2,9.0 T 12.5,9.0 L 12.5,12.8 L -12.5,12.8 Z" fill="{tokens['primary']}" stroke="{tokens['gold_solid']}" stroke-width="0.32"/>
      </g>
      <circle cx="0" cy="0" r="11.8" fill="none" stroke="url(#brand-gold)" stroke-width="0.45"/>
    </g>
  </svg>"""

    @staticmethod
    def logo_woodcut_barrel(slot: dict, tokens: dict) -> str:
        w, h = slot["w"], slot["h"]
        ring_ticks = [
            f"M{12.35*math.cos(i*2*math.pi/48):.2f},{12.35*math.sin(i*2*math.pi/48):.2f} "
            f"L{13.15*math.cos(i*2*math.pi/48):.2f},{13.15*math.sin(i*2*math.pi/48):.2f}"
            for i in range(48)
        ]
        return f"""
  <svg id="slot-center-art" data-component="MedallionArt" data-variant="woodcut_barrel" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="-15 -14.75 30 29.5" overflow="hidden">
    <g id="illustration-slot">
      <defs><clipPath id="clip-barrel-{tokens['id']}"><circle cx="0" cy="0" r="11.8"/></clipPath></defs>
      <circle cx="0" cy="0" r="14.1" fill="{tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.55"/>
      <circle cx="0" cy="0" r="13.3" fill="{tokens['secondary']}" stroke="{tokens['gold_mid']}" stroke-width="0.25"/>
      <path d="{" ".join(ring_ticks)}" stroke="{tokens['gold_mid']}" stroke-width="0.32"/>
      <circle cx="0" cy="0" r="12.2" fill="{tokens['surface_bg']}" stroke="{tokens['gold_solid']}" stroke-width="0.45"/>
      <g clip-path="url(#clip-barrel-{tokens['id']})">
        <rect x="-13" y="-13" width="26" height="26" fill="#FFFBEB"/>
        <g transform="translate(0, -8.6)">
          <path d="M 0,-2.6 C 0.9,-0.8 2.1,0.6 2.1,2.0 A 2.1,2.1 0 1,1 -2.1,2.0 C -2.1,0.6 -0.9,-0.8 0,-2.6 Z" fill="#D97706" stroke="#7C2D12" stroke-width="0.35"/>
          <path d="M 0,-1.7 C 0.6,-0.4 1.4,0.7 1.4,1.9 A 1.4,1.4 0 1,1 -1.4,1.9 C -1.4,0.7 -0.6,-0.4 0,-1.7 Z" fill="#F59E0B"/>
        </g>
        <g transform="translate(0, 0.8)">
          <path d="M -4.2,-5.2 C -4.9,-1.8 -4.9,1.8 -4.0,5.2 L 4.0,5.2 C 4.9,1.8 4.9,-1.8 4.2,-5.2 Z" fill="#9A3412" stroke="#431407" stroke-width="0.38"/>
          <ellipse cx="0" cy="-5.2" rx="4.2" ry="0.95" fill="#7C2D12" stroke="#431407" stroke-width="0.35"/>
          <path d="M -2.7,-4.5 C -3.1,-1.5 -3.1,1.5 -2.6,4.8 M 0,-4.3 L 0,5.0 M 2.7,-4.5 C 3.1,-1.5 3.1,1.5 2.6,4.8" fill="none" stroke="#431407" stroke-width="0.28"/>
          <path d="M -4.6,-2.7 Q 0,-1.9 4.6,-2.7 L 4.7,-1.6 Q 0,-0.8 -4.7,-1.6 Z" fill="#D97706" stroke="#431407" stroke-width="0.32"/>
          <path d="M -4.5,1.8 Q 0,2.6 4.5,1.8 L 4.3,2.9 Q 0,3.7 -4.3,2.9 Z" fill="#D97706" stroke="#431407" stroke-width="0.32"/>
        </g>
        <g transform="translate(-7.2, -0.4)">
          <path d="M 2.4,-5.4 C 0.2,-4.6 -1.6,-2.4 -2.0,0.4 C -2.3,2.6 -1.4,4.6 -0.2,6.0 L -1.5,7.4 L 0.2,6.8 L 1.2,7.8 L 0.9,5.8 C 0.1,4.2 -0.4,2.2 -0.1,0.2 C 0.3,-2.0 1.4,-3.8 2.4,-5.4 Z" fill="#0F2942"/>
          <circle cx="1.2" cy="-4.1" r="0.4" fill="#FEF3C7"/>
        </g>
        <g transform="translate(7.2, -0.4) scale(-1, 1)">
          <path d="M 2.4,-5.4 C 0.2,-4.6 -1.6,-2.4 -2.0,0.4 C -2.3,2.6 -1.4,4.6 -0.2,6.0 L -1.5,7.4 L 0.2,6.8 L 1.2,7.8 L 0.9,5.8 C 0.1,4.2 -0.4,2.2 -0.1,0.2 C 0.3,-2.0 1.4,-3.8 2.4,-5.4 Z" fill="#0F2942"/>
          <circle cx="1.2" cy="-4.1" r="0.4" fill="#FEF3C7"/>
        </g>
        <path d="M -12.5,6.0 Q -8.8,3.6 -5.0,6.0 T 2.5,6.0 T 10.0,6.0 L 12.5,12.5 L -12.5,12.5 Z" fill="#D97706" stroke="#0F2942" stroke-width="0.32"/>
        <path d="M -12.5,7.4 Q -8.2,4.8 -4.0,7.4 T 4.2,7.4 T 12.5,7.4 L 12.5,12.8 L -12.5,12.8 Z" fill="#0F2942" stroke="#FDE047" stroke-width="0.32"/>
      </g>
      <circle cx="0" cy="0" r="11.8" fill="none" stroke="url(#brand-gold)" stroke-width="0.45"/>
    </g>
  </svg>"""

    @staticmethod
    def logo_minimal_sail_seal(slot: dict, tokens: dict) -> str:
        w, h = slot["w"], slot["h"]
        return f"""
  <svg id="slot-center-art" data-component="MedallionArt" data-variant="minimal_sail_seal" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="-15 -14.75 30 29.5" overflow="hidden">
    <g id="illustration-slot">
      <circle cx="0" cy="0" r="13.8" fill="{tokens['surface_bg']}" stroke="{tokens['primary']}" stroke-width="0.4"/>
      <circle cx="0" cy="0" r="12.6" fill="{tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.55"/>
      <circle cx="0" cy="0" r="11.2" fill="none" stroke="{tokens['gold_solid']}" stroke-width="0.22"/>
      <circle cx="0" cy="-1.2" r="6.6" fill="none" stroke="{tokens['gold_solid']}" stroke-width="0.32" opacity="0.45"/>
      <path d="M -0.6,-8.0 L -0.6,2.6 L -6.0,2.6 C -5.6,-2.2 -3.6,-5.8 -0.6,-8.0 Z" fill="url(#brand-gold)"/>
      <path d="M 0.6,-6.2 L 0.6,2.6 L 4.6,2.6 C 4.2,-1.2 2.8,-4.2 0.6,-6.2 Z" fill="{tokens['surface_bg']}" opacity="0.92"/>
      <path d="M 5.1,-0.6 L 7.5,-0.6 L 7.8,0.0 C 8.4,0.7 8.4,1.9 7.7,2.6 L 4.9,2.6 C 4.2,1.9 4.2,0.7 4.8,0.0 Z" fill="url(#brand-gold)"/>
      <path d="M -7.4,3.6 L 7.4,3.6 L 5.6,5.3 L -5.6,5.3 Z" fill="url(#brand-gold)"/>
      <path d="M -8.0,7.0 Q -4.0,5.6 0,7.0 T 8.0,7.0" fill="none" stroke="{tokens['gold_mid']}" stroke-width="0.55" stroke-linecap="round"/>
      <path d="M -5.4,8.7 Q -2.7,7.6 0,8.7 T 5.4,8.7" fill="none" stroke="{tokens['surface_bg']}" stroke-width="0.4" stroke-linecap="round" opacity="0.85"/>
    </g>
  </svg>"""

    @staticmethod
    def logo_royal_monogram_ah(slot: dict, tokens: dict) -> str:
        w, h = slot["w"], slot["h"]
        oct_pts = " ".join([
            f"{13.6*math.cos(math.radians(22.5 + i*45)):.2f},{13.6*math.sin(math.radians(22.5 + i*45)):.2f}"
            for i in range(8)
        ])
        return f"""
  <svg id="slot-center-art" data-component="MedallionArt" data-variant="royal_monogram_ah" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="-15 -14.75 30 29.5" overflow="hidden">
    <g id="illustration-slot">
      <polygon points="{oct_pts}" fill="{tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.6"/>
      <circle cx="0" cy="0" r="11.5" fill="none" stroke="url(#brand-gold)" stroke-width="0.35"/>
      <circle cx="0" cy="0" r="10.4" fill="none" stroke="{tokens['surface_bg']}" stroke-width="0.2" stroke-dasharray="1.0, 0.6"/>
      <path d="M 0,-9.6 L 1.6,-7.4 L 0,-6.2 L -1.6,-7.4 Z" fill="url(#brand-gold)"/>
      <path d="M -8.5,0 L -7.0,-1.1 L -5.8,0 L -7.0,1.1 Z M 8.5,0 L 7.0,-1.1 L 5.8,0 L 7.0,1.1 Z" fill="url(#brand-gold)"/>
      <text x="0" y="2.8" text-anchor="middle" font-family="'Georgia', 'Times New Roman', serif" font-weight="bold" font-size="10.5px" fill="url(#brand-gold)" letter-spacing="-0.4px">AH</text>
      <line x1="-5.5" y1="5.2" x2="5.5" y2="5.2" stroke="{tokens['gold_mid']}" stroke-width="0.3"/>
      <text x="0" y="7.8" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="1.85px" fill="{tokens['badge_text_color']}" letter-spacing="0.7px">BA LÀNG</text>
    </g>
  </svg>"""

    @staticmethod
    def header_classic_heritage(slot: dict, tokens: dict, data: dict) -> str:
        w, h = slot["w"], slot["h"]
        cx = w / 2.0
        max_w = w - 6.0
        origin_str = esc(data["brand_origin"])
        brand_str = esc(data["brand_name"])
        title_str = esc(data["product_title"])
        sub_str = esc(data["product_subtitle"])
        return f"""
  <svg id="slot-center-header" data-component="BrandHeader" data-variant="classic_heritage" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <text id="brand-origin" x="{cx:g}" y="3.8" text-anchor="middle" class="brand-loc"{auto_fit_attr(origin_str, 2.2, max_w, 0.3, True)}>{origin_str}</text>
    <text id="brand-name" x="{cx:g}" y="10.6" text-anchor="middle" class="brand-main"{auto_fit_attr(brand_str, 5.9, max_w, 0.9, True)}>{brand_str}</text>
    <path d="M{cx-34:g},12.8 L{cx-4:g},12.8 M{cx+4:g},12.8 L{cx+34:g},12.8" fill="none" stroke="url(#brand-gold)" stroke-width="0.45"/>
    <polygon points="{cx:g},11.6 {cx+2.2:g},12.8 {cx:g},14.0 {cx-2.2:g},12.8" fill="url(#brand-gold)"/>
    <text id="product-title" x="{cx:g}" y="20.2" text-anchor="middle" class="prod-title"{auto_fit_attr(title_str, 6.2, max_w, 0.25, True)}>{title_str}</text>
    <text id="product-subtitle" x="{cx:g}" y="24.6" text-anchor="middle" class="prod-sub"{auto_fit_attr(sub_str, 2.22, max_w, 0.3, True)}>{sub_str}</text>
  </svg>"""

    @staticmethod
    def header_modern_capsule_est(slot: dict, tokens: dict, data: dict) -> str:
        w, h = slot["w"], slot["h"]
        cx = w / 2.0
        max_w = w - 6.0
        origin_str = esc(data["brand_origin"])
        brand_str = esc(data["brand_name"])
        title_str = esc(data["product_title"])
        sub_str = esc(data["product_subtitle"])
        return f"""
  <svg id="slot-center-header" data-component="BrandHeader" data-variant="modern_capsule_est" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <g transform="translate({cx:g}, 3.2)">
      <line x1="-34" y1="0" x2="-11" y2="0" stroke="{tokens['gold_solid']}" stroke-width="0.32"/>
      <line x1="11" y1="0" x2="34" y2="0" stroke="{tokens['gold_solid']}" stroke-width="0.32"/>
      <rect x="-9.0" y="-2.1" width="18" height="4.2" rx="2.1" fill="{tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.35"/>
      <text x="0" y="0.7" text-anchor="middle" font-family="'Georgia', serif" font-weight="bold" font-size="2.0px" fill="{tokens['badge_text_color']}" letter-spacing="0.45px">EST. 1985</text>
    </g>
    <text id="brand-name" x="{cx:g}" y="11.2" text-anchor="middle" font-family="'Georgia', 'Times New Roman', serif" font-weight="bold" font-size="5.9px" fill="{tokens['primary']}" letter-spacing="1.1px"{auto_fit_attr(brand_str, 5.9, max_w, 1.1, True)}>{brand_str}</text>
    <text id="brand-origin" x="{cx:g}" y="14.4" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="1.8px" fill="{tokens['secondary']}" letter-spacing="0.5px"{auto_fit_attr(origin_str, 1.8, max_w, 0.5, True)}>{origin_str}</text>
    <line x1="{cx-21:g}" y1="15.8" x2="{cx+21:g}" y2="15.8" stroke="{tokens['gold_solid']}" stroke-width="0.3"/>
    <text id="product-title" x="{cx:g}" y="21.0" text-anchor="middle" class="prod-title"{auto_fit_attr(title_str, 6.2, max_w, 0.25, True)}>{title_str}</text>
    <text id="product-subtitle" x="{cx:g}" y="24.8" text-anchor="middle" class="prod-sub"{auto_fit_attr(sub_str, 2.22, max_w, 0.3, True)}>{sub_str}</text>
  </svg>"""

    @staticmethod
    def header_royal_scroll_banner(slot: dict, tokens: dict, data: dict) -> str:
        w, h = slot["w"], slot["h"]
        cx = w / 2.0
        max_w = w - 6.0
        origin_str = esc(data["brand_origin"])
        brand_str = esc(data["brand_name"])
        title_str = esc(data["product_title"])
        sub_str = esc(data["product_subtitle"])
        return f"""
  <svg id="slot-center-header" data-component="BrandHeader" data-variant="royal_scroll_banner" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" overflow="hidden">
    <rect x="{cx-44:g}" y="0.8" width="88" height="4.4" rx="1.0" fill="{tokens['card_bg']}" stroke="{tokens['gold_solid']}" stroke-width="0.3"/>
    <text id="brand-origin" x="{cx:g}" y="3.7" text-anchor="middle" class="brand-loc"{auto_fit_attr(origin_str, 2.15, 82.0, 0.25, True)}>{origin_str}</text>
    <text id="brand-name" x="{cx:g}" y="11.4" text-anchor="middle" class="brand-main"{auto_fit_attr(brand_str, 5.9, max_w, 0.9, True)}>{brand_str}</text>
    <path d="M{cx-36:g},13.4 L{cx+36:g},13.4" stroke="url(#brand-gold)" stroke-width="0.45"/>
    <circle cx="{cx:g}" cy="13.4" r="1.0" fill="{tokens['primary']}" stroke="url(#brand-gold)" stroke-width="0.3"/>
    <text id="product-title" x="{cx:g}" y="20.4" text-anchor="middle" class="prod-title"{auto_fit_attr(title_str, 6.2, max_w, 0.25, True)}>{title_str}</text>
    <text id="product-subtitle" x="{cx:g}" y="24.8" text-anchor="middle" class="prod-sub"{auto_fit_attr(sub_str, 2.22, max_w, 0.3, True)}>{sub_str}</text>
  </svg>"""
