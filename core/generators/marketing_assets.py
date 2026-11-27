#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Product Marketing & E-Commerce Asset Generator (`marketing_assets.py`)
======================================================================
Generates token-driven, brand-consistent marketing visuals directly from
`PrepressPackagingEngine` (`brands.json`, `ComponentVariantLibrary`, `QRVectorEngine`):
  1. `ecom_square`   : 1080×1080px Shopee / TikTok Shop / Lazada Hero Product Card
  2. `social_story`  : 1080×1920px Vertical 9:16 Reels / TikTok / Story Poster
  3. `thankyou_card` : 152×109mm (A6 148×105mm + 2mm bleed) Print-Ready Thank-You & Recipe Insert Card
"""

from core.components.registry import ComponentVariantLibrary, auto_fit_attr, esc
from core.generators.label_compiler import PrepressPackagingEngine
from core.generators.qr_vector import QRVectorEngine


class MarketingAssetExporter:
    """Renders e-commerce, social, and parcel-insert marketing assets from a single SKU engine."""

    def __init__(self, engine: PrepressPackagingEngine):
        self.engine = engine
        self.brand_key = engine.brand_key
        self.tokens = engine.tokens
        self.data = engine.data
        self.qr_url = self.data.get("qr_url", f"https://anhanhbalang.vn/{self.brand_key}")

    def _render_emblem_inner(self) -> str:
        logo_fn = self.engine.LOGO_VARIANTS[self.engine.logo_variant]
        raw = logo_fn({"x": 0, "y": 0, "w": 30, "h": 29.5}, self.tokens)
        return raw.replace(
            'id="slot-center-art"',
            'id="mkt-emblem-art"',
            1,
        )

    def _defs_block(self) -> str:
        t = self.tokens
        return f"""
  <defs>
    <linearGradient id="brand-gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['gold_start']}"/>
      <stop offset="50%" stop-color="{t['gold_mid']}"/>
      <stop offset="100%" stop-color="{t['gold_solid']}"/>
    </linearGradient>
    <linearGradient id="mkt-bg-grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['surface_bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg']}"/>
    </linearGradient>
  </defs>"""

    def compile_ecom_square_svg(self) -> str:
        """1080×1080px Shopee / TikTok Shop / Lazada Hero Product Card."""
        t, d = self.tokens, self.data
        qr_path = QRVectorEngine.render_qr_svg_path(self.qr_url, x_off=10.0, y_off=10.0, box_mm=104.0)
        emblem = self._render_emblem_inner().replace(
            'x="0" y="0" width="30" height="29.5"',
            'x="355" y="295" width="370" height="364"',
            1,
        )
        origin = esc(d["brand_origin"])
        brand = esc(d["brand_name"])
        title = esc(d["product_title"])
        sub = esc(d["product_subtitle"])
        badge = esc(d["badge_text"])
        vol = esc(d["volume_text"])
        phone = esc(d["producer_phone"])

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="mkt-ecom-square-{self.brand_key}" data-marketing-format="ecom_square" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">
  {self._defs_block()}
  <rect x="0" y="0" width="1080" height="1080" fill="url(#mkt-bg-grad)"/>
  <rect x="0" y="0" width="1080" height="18" fill="{t['primary']}"/>
  <rect x="24" y="28" width="1032" height="1024" rx="18" fill="none" stroke="url(#brand-gold)" stroke-width="5"/>
  <rect x="38" y="42" width="1004" height="996" rx="12" fill="none" stroke="{t['border_muted']}" stroke-width="1.5"/>

  <!-- Top Heritage Header -->
  <rect x="220" y="58" width="640" height="40" rx="20" fill="{t['primary']}"/>
  <text x="540" y="85" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="19" fill="{t['badge_text_color']}" letter-spacing="1.4"{auto_fit_attr(origin, 19, 590, 1.4, True)}>{origin}</text>

  <text x="540" y="160" text-anchor="middle" font-family="'Georgia', 'Times New Roman', serif" font-weight="bold" font-size="56" fill="{t['primary']}" letter-spacing="3"{auto_fit_attr(brand, 56, 920, 3, True)}>{brand}</text>
  <text x="540" y="222" text-anchor="middle" font-family="'Georgia', 'Times New Roman', serif" font-weight="bold" font-size="44" fill="{t['title_color']}"{auto_fit_attr(title, 44, 940, 0.5, True)}>{title}</text>
  <text x="540" y="262" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="20" fill="{t['subtitle_color']}" letter-spacing="1.2"{auto_fit_attr(sub, 20, 920, 1.2, True)}>{sub}</text>

  <!-- Central Woodcut / Heritage Emblem -->
  {emblem}

  <!-- USP Highlight Pill -->
  <rect x="115" y="682" width="850" height="58" rx="29" fill="{t['primary']}" stroke="url(#brand-gold)" stroke-width="3.5"/>
  <text x="540" y="719" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="25" fill="{t['badge_text_color']}" letter-spacing="0.8"{auto_fit_attr(badge, 25, 790, 0.8, True)}>{badge}</text>

  <!-- 3 Trust Badges -->
  <g font-family="sans-serif" font-weight="bold" font-size="20" fill="{t['text_main']}" text-anchor="middle">
    <rect x="75" y="768" width="290" height="68" rx="12" fill="#FFFFFF" stroke="{t['gold_solid']}" stroke-width="2"/>
    <text x="220" y="798" fill="{t['primary']}">100% TỰ NHIÊN</text>
    <text x="220" y="823" font-size="16" fill="{t['secondary']}">Ủ truyền thống Ba Làng</text>

    <rect x="395" y="768" width="290" height="68" rx="12" fill="#FFFFFF" stroke="{t['gold_solid']}" stroke-width="2"/>
    <text x="540" y="798" fill="{t['primary']}">3 KHÔNG PHỤ GIA</text>
    <text x="540" y="823" font-size="16" fill="{t['secondary']}">Không chất bảo quản</text>

    <rect x="715" y="768" width="290" height="68" rx="12" fill="#FFFFFF" stroke="{t['gold_solid']}" stroke-width="2"/>
    <text x="860" y="798" fill="{t['primary']}">ĐẠM CHUẨN TỰ NHIÊN</text>
    <text x="860" y="823" font-size="16" fill="{t['secondary']}">Kiểm nghiệm &amp; TCB đầy đủ</text>
  </g>

  <!-- Bottom Conversion & QR Footer -->
  <rect x="38" y="868" width="1004" height="170" rx="10" fill="{t['primary']}"/>
  <text x="76" y="920" font-family="sans-serif" font-weight="bold" font-size="25" fill="{t['badge_text_color']}"{auto_fit_attr(vol, 25, 760, 0, True)}>{vol}</text>
  <text x="76" y="962" font-family="sans-serif" font-size="21" fill="#FFFFFF">{esc(d['producer_name'])}</text>
  <text x="76" y="998" font-family="sans-serif" font-weight="bold" font-size="21" fill="{t['gold_mid']}"{auto_fit_attr(phone, 21, 740, 0, True)}>{phone}</text>

  <g transform="translate(888, 891)">
    <rect x="0" y="0" width="124" height="124" rx="10" fill="#FFFFFF" stroke="url(#brand-gold)" stroke-width="3"/>
    <path d="{qr_path}" fill="{t['primary']}" fill-rule="nonzero"/>
  </g>
</svg>"""

    def compile_social_story_svg(self) -> str:
        """1080×1920px Vertical 9:16 TikTok / Reels / Story Promotional Poster."""
        t, d = self.tokens, self.data
        qr_path = QRVectorEngine.render_qr_svg_path(self.qr_url, x_off=12.0, y_off=12.0, box_mm=136.0)
        emblem = self._render_emblem_inner().replace(
            'x="0" y="0" width="30" height="29.5"',
            'x="315" y="420" width="450" height="442"',
            1,
        )
        origin = esc(d["brand_origin"])
        brand = esc(d["brand_name"])
        title = esc(d["product_title"])
        sub = esc(d["product_subtitle"])
        badge = esc(d["badge_text"])
        g_title = esc(d["guide_title"])
        g1, g2, g3, g4 = esc(d["guide_1"]), esc(d["guide_2"]), esc(d["guide_3"]), esc(d["guide_4"])

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="mkt-social-story-{self.brand_key}" data-marketing-format="social_story" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">
  {self._defs_block()}
  <rect x="0" y="0" width="1080" height="1920" fill="url(#mkt-bg-grad)"/>
  <rect x="0" y="0" width="1080" height="24" fill="{t['primary']}"/>
  <rect x="0" y="1896" width="1080" height="24" fill="{t['secondary']}"/>
  <rect x="30" y="42" width="1020" height="1836" rx="24" fill="none" stroke="url(#brand-gold)" stroke-width="5"/>

  <!-- Heritage Header -->
  <rect x="170" y="88" width="740" height="46" rx="23" fill="{t['primary']}"/>
  <text x="540" y="118" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="21" fill="{t['badge_text_color']}" letter-spacing="1.4"{auto_fit_attr(origin, 21, 690, 1.4, True)}>{origin}</text>
  <text x="540" y="210" text-anchor="middle" font-family="'Georgia', 'Times New Roman', serif" font-weight="bold" font-size="68" fill="{t['primary']}" letter-spacing="3.5"{auto_fit_attr(brand, 68, 940, 3.5, True)}>{brand}</text>
  <text x="540" y="295" text-anchor="middle" font-family="'Georgia', 'Times New Roman', serif" font-weight="bold" font-size="52" fill="{t['title_color']}"{auto_fit_attr(title, 52, 940, 0.5, True)}>{title}</text>
  <text x="540" y="346" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="23" fill="{t['subtitle_color']}" letter-spacing="1.1"{auto_fit_attr(sub, 23, 940, 1.1, True)}>{sub}</text>

  <!-- Center Emblem -->
  {emblem}

  <!-- USP Pill -->
  <rect x="90" y="905" width="900" height="68" rx="34" fill="{t['primary']}" stroke="url(#brand-gold)" stroke-width="4"/>
  <text x="540" y="948" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="27" fill="{t['badge_text_color']}"{auto_fit_attr(badge, 27, 840, 0, True)}>{badge}</text>

  <!-- Nutrition Highlights -->
  <g font-family="sans-serif" text-anchor="middle">
    <rect x="70" y="1012" width="295" height="126" rx="14" fill="#FFFFFF" stroke="{t['border_muted']}" stroke-width="2"/>
    <text x="217" y="1054" font-size="21" font-weight="bold" fill="{t['secondary']}">NĂNG LƯỢNG ({esc(d['nutri_unit'])})</text>
    <text x="217" y="1108" font-size="36" font-weight="bold" fill="{t['primary']}">{esc(d['nutri_kcal'])}</text>

    <rect x="392" y="1012" width="295" height="126" rx="14" fill="#FFFFFF" stroke="{t['border_muted']}" stroke-width="2"/>
    <text x="540" y="1054" font-size="21" font-weight="bold" fill="{t['secondary']}">HÀM LƯỢNG ĐẠM</text>
    <text x="540" y="1108" font-size="36" font-weight="bold" fill="{t['primary']}">{esc(d['nutri_protein'])}</text>

    <rect x="715" y="1012" width="295" height="126" rx="14" fill="#FFFFFF" stroke="{t['border_muted']}" stroke-width="2"/>
    <text x="862" y="1054" font-size="21" font-weight="bold" fill="{t['secondary']}">NATRI TỰ NHIÊN</text>
    <text x="862" y="1108" font-size="36" font-weight="bold" fill="{t['primary']}">{esc(d['nutri_sodium'])}</text>
  </g>

  <!-- Recipe / Usage Card -->
  <rect x="70" y="1174" width="940" height="350" rx="18" fill="#FFFFFF" stroke="{t['gold_solid']}" stroke-width="2.5"/>
  <rect x="70" y="1174" width="940" height="62" rx="18" fill="{t['primary']}"/>
  <text x="540" y="1214" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="25" fill="{t['badge_text_color']}"{auto_fit_attr(g_title, 25, 880, 0, True)}>{g_title}</text>
  <g font-family="sans-serif" font-size="24" fill="{t['text_main']}">
    <text x="108" y="1286"{auto_fit_attr(g1, 24, 864)}>{g1}</text>
    <text x="108" y="1338"{auto_fit_attr(g2, 24, 864)}>{g2}</text>
    <text x="108" y="1390"{auto_fit_attr(g3, 24, 864)}>{g3}</text>
    <text x="108" y="1442"{auto_fit_attr(g4, 24, 864)}>{g4}</text>
    <text x="108" y="1496" font-weight="bold" fill="{t['secondary']}"{auto_fit_attr(esc(d['storage']), 24, 864)}>{esc(d['storage'])}</text>
  </g>

  <!-- Bottom Scan QR CTA -->
  <rect x="70" y="1564" width="940" height="250" rx="18" fill="{t['primary']}" stroke="url(#brand-gold)" stroke-width="3.5"/>
  <text x="115" y="1632" font-family="'Georgia', serif" font-weight="bold" font-size="36" fill="{t['gold_mid']}">QUÉT MÃ QR TRUY XUẤT NGUỒN GỐC</text>
  <text x="115" y="1682" font-family="sans-serif" font-size="24" fill="#FFFFFF">Chính hãng Làng nghề Ba Làng • Nghi Sơn, Thanh Hóa</text>
  <text x="115" y="1730" font-family="sans-serif" font-weight="bold" font-size="24" fill="{t['badge_text_color']}">{esc(d['volume_text'])}</text>
  <text x="115" y="1776" font-family="sans-serif" font-weight="bold" font-size="24" fill="{t['gold_mid']}">{esc(d['producer_phone'])}</text>
  <g transform="translate(815, 1608)">
    <rect x="0" y="0" width="160" height="160" rx="12" fill="#FFFFFF" stroke="url(#brand-gold)" stroke-width="3"/>
    <path d="{qr_path}" fill="{t['primary']}" fill-rule="nonzero"/>
  </g>
</svg>"""

    def compile_thankyou_card_svg(self) -> str:
        """152×109mm (A6 148×105mm + 2mm bleed) Print-Ready Thank-You & Recipe Insert Card."""
        t, d = self.tokens, self.data
        qr_path = QRVectorEngine.render_qr_svg_path(self.qr_url, x_off=1.5, y_off=1.5, box_mm=19.0)
        emblem = self._render_emblem_inner().replace(
            'x="0" y="0" width="30" height="29.5"',
            'x="21.5" y="25.0" width="24" height="23.6"',
            1,
        )
        title = esc(d["product_title"])
        g_title = esc(d["guide_title"])
        g1, g2, g3, g4 = esc(d["guide_1"]), esc(d["guide_2"]), esc(d["guide_3"]), esc(d["guide_4"])

        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg id="mkt-thankyou-card-{self.brand_key}" data-marketing-format="thankyou_card" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 152 109" width="152mm" height="109mm">
  {self._defs_block()}
  <!-- 152x109mm Bleed Background (Trim = 148x105mm at x=2,y=2) -->
  <rect x="0" y="0" width="152" height="109" fill="{t['surface_bg']}"/>
  <rect x="0" y="0" width="152" height="2.6" fill="{t['primary']}"/>
  <rect x="0" y="106.4" width="152" height="2.6" fill="{t['secondary']}"/>
  <rect x="4.5" y="4.5" width="143" height="100" rx="2" fill="none" stroke="url(#brand-gold)" stroke-width="0.65"/>
  <rect x="5.7" y="5.7" width="140.6" height="97.6" rx="1.2" fill="none" stroke="{t['border_muted']}" stroke-width="0.25"/>

  <!-- Trim Guide Marks -->
  <rect id="trim-guide-a6" x="2" y="2" width="148" height="105" fill="none" stroke="#94A3B8" stroke-width="0.15" stroke-dasharray="1.5,1.2"/>

  <!-- Left Panel: Gratitude & QR -->
  <text x="33.5" y="12.2" text-anchor="middle" font-family="'Georgia', serif" font-weight="bold" font-size="4.4px" fill="{t['primary']}" letter-spacing="0.5">CẢM ƠN QUÝ KHÁCH</text>
  <text x="33.5" y="16.2" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="2.1px" fill="{t['secondary']}">ĐÃ TIN CHỌN ĐẶC SẢN AN HẠNH BA LÀNG</text>
  <line x1="11" y1="18.2" x2="56" y2="18.2" stroke="url(#brand-gold)" stroke-width="0.35"/>
  <text x="33.5" y="22.0" text-anchor="middle" font-family="'Georgia', serif" font-weight="bold" font-size="2.8px" fill="{t['title_color']}"{auto_fit_attr(title, 2.8, 48, 0, True)}>{title}</text>

  {emblem}

  <text x="33.5" y="53.5" text-anchor="middle" font-family="sans-serif" font-size="2.05px" fill="{t['text_main']}">Mỗi giọt mắm là tâm huyết gìn giữ từ 1985</text>
  <text x="33.5" y="56.8" text-anchor="middle" font-family="sans-serif" font-size="2.05px" fill="{t['text_main']}">tại làng nghề truyền thống Ba Làng, Thanh Hóa.</text>

  <g transform="translate(22.5, 60.5)">
    <rect x="0" y="0" width="22" height="22" rx="1" fill="#FFFFFF" stroke="{t['primary']}" stroke-width="0.35"/>
    <path d="{qr_path}" fill="{t['primary']}" fill-rule="nonzero"/>
  </g>
  <text x="33.5" y="86.5" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="2.0px" fill="{t['primary']}">QUÉT QR TRUY XUẤT &amp; ƯU ĐÃI ĐƠN SAU</text>
  <text x="33.5" y="90.2" text-anchor="middle" font-family="sans-serif" font-size="1.85px" fill="{t['secondary']}">{esc(self.qr_url)}</text>
  <text x="33.5" y="98.0" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="2.1px" fill="{t['primary']}"{auto_fit_attr(esc(d['producer_phone']), 2.1, 52, 0, True)}>{esc(d['producer_phone'])}</text>

  <!-- Vertical Divider -->
  <line x1="63" y1="8.5" x2="63" y2="100.5" stroke="url(#brand-gold)" stroke-width="0.4" stroke-dasharray="1.4,0.8"/>

  <!-- Right Panel: Signature Recipe & Storage -->
  <rect x="67" y="10" width="76" height="89" rx="2.5" fill="#FFFFFF" stroke="{t['border_muted']}" stroke-width="0.3"/>
  <rect x="67" y="10" width="76" height="8.5" rx="2.5" fill="{t['primary']}"/>
  <text x="105" y="15.4" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="2.7px" fill="{t['badge_text_color']}"{auto_fit_attr(g_title, 2.7, 70, 0, True)}>{g_title}</text>

  <g font-family="sans-serif" font-size="2.35px" fill="{t['text_main']}">
    <text x="71" y="25.5"{auto_fit_attr(g1, 2.35, 68)}>{g1}</text>
    <text x="71" y="31.5"{auto_fit_attr(g2, 2.35, 68)}>{g2}</text>
    <text x="71" y="37.5"{auto_fit_attr(g3, 2.35, 68)}>{g3}</text>
    <text x="71" y="43.5"{auto_fit_attr(g4, 2.35, 68)}>{g4}</text>
  </g>

  <line x1="71" y1="50" x2="139" y2="50" stroke="{t['border_muted']}" stroke-width="0.25"/>
  <text x="71" y="56.5" font-family="sans-serif" font-weight="bold" font-size="2.3px" fill="{t['primary']}">BẢO QUẢN &amp; CAM KẾT CHẤT LƯỢNG</text>
  <text x="71" y="62.0" font-family="sans-serif" font-size="2.15px" fill="{t['text_main']}"{auto_fit_attr(esc(d['storage']), 2.15, 68)}>{esc(d['storage'])}</text>
  <text x="71" y="67.5" font-family="sans-serif" font-size="2.15px" fill="{t['text_main']}"{auto_fit_attr(esc(d['warn_1']), 2.15, 68)}>{esc(d['warn_1'])}</text>
  <text x="71" y="72.0" font-family="sans-serif" font-size="2.15px" fill="{t['text_main']}"{auto_fit_attr(esc(d['warn_2']), 2.15, 68)}>{esc(d['warn_2'])}</text>

  <rect x="71" y="79.5" width="68" height="14.5" rx="2" fill="{t['card_bg']}" stroke="{t['gold_solid']}" stroke-width="0.3"/>
  <text x="105" y="85.2" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="2.2px" fill="{t['primary']}"{auto_fit_attr(esc(d['badge_text']), 2.2, 63, 0, True)}>{esc(d['badge_text'])}</text>
  <text x="105" y="90.6" text-anchor="middle" font-family="sans-serif" font-size="1.95px" fill="{t['secondary']}"{auto_fit_attr(esc(d['footer_slogan']), 1.95, 63)}>{esc(d['footer_slogan'])}</text>
</svg>"""
