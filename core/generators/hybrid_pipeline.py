#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hybrid AI-Art Vectorization & Semantic SVG DOM Pipeline
=======================================================
Supports VTracer (when installed) and an OpenCV multi-color contour quantization fallback
to convert AI-generated woodcut/medallion illustrations into clean SVG paths and embed
them into `<g id="illustration-slot">`.
"""
import os
from xml.etree import ElementTree as ET

try:
    import vtracer
    HAS_VTRACER = True
except ImportError:
    HAS_VTRACER = False


class HybridPackagingPipeline:
    def __init__(self, template_svg_path: str):
        self.tree = ET.parse(template_svg_path)
        self.root = self.tree.getroot()

    @staticmethod
    def trace_ai_art_to_svg(input_png: str, output_svg: str) -> str:
        if HAS_VTRACER:
            vtracer.convert_image_to_svg_py(
                input_png,
                output_svg,
                colormode="color",
                hierarchical="stacked",
                mode="spline",
                filter_speckle=8,
                color_precision=6,
                layer_difference=24,
            )
            return output_svg

        import cv2
        import numpy as np

        img = cv2.imread(input_png)
        if img is None:
            raise FileNotFoundError(f"Cannot read input image: {input_png}")
        h, w, _ = img.shape
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pixels = rgb.reshape((-1, 3)).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        _, labels, centers = cv2.kmeans(pixels, 5, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
        centers = np.uint8(centers)
        quantized = labels.reshape((h, w))

        svg_lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">']
        for idx, color in enumerate(centers):
            if int(color[0]) > 240 and int(color[1]) > 240 and int(color[2]) > 240:
                continue
            mask = np.uint8(quantized == idx) * 255
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            hex_col = f"#{color[0]:02X}{color[1]:02X}{color[2]:02X}"
            path_data = []
            for cnt in contours:
                if cv2.contourArea(cnt) < 16:
                    continue
                eps = 0.003 * cv2.arcLength(cnt, True)
                approx = cv2.approxPolyDP(cnt, eps, True)
                pts = [f"{p[0][0]},{p[0][1]}" for p in approx]
                if len(pts) >= 3:
                    path_data.append("M " + " L ".join(pts) + " Z")
            if path_data:
                svg_lines.append(f'  <path d="{" ".join(path_data)}" fill="{hex_col}"/>')
        svg_lines.append("</svg>")
        os.makedirs(os.path.dirname(os.path.abspath(output_svg)), exist_ok=True)
        with open(output_svg, "w", encoding="utf-8") as f:
            f.write("\n".join(svg_lines))
        return output_svg

    def update_field(self, element_id: str, new_text: str) -> bool:
        for el in self.root.iter():
            if el.attrib.get("id") == element_id:
                el.text = new_text
                return True
        return False

    def save(self, output_path: str):
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        self.tree.write(output_path, encoding="utf-8", xml_declaration=True)
