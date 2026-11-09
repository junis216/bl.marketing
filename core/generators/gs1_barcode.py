#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GS1 EAN-13 Binary Vector Encoder & Scanline Decoder
===================================================
Implements the international GS1 Modulo-10 check digit calculation,
95-module binary encoding (L/G/R parity tables), and reverse scanline decoding
from SVG <rect> elements to guarantee 100% POS scanner readability.
"""
from xml.etree import ElementTree as ET


class GS1BarcodeEngine:
    L_CODES = {
        "0": "0001101", "1": "0011001", "2": "0010011", "3": "0111101", "4": "0100011",
        "5": "0110001", "6": "0101111", "7": "0111011", "8": "0110111", "9": "0001011",
    }
    G_CODES = {
        "0": "0100111", "1": "0110011", "2": "0011011", "3": "0100001", "4": "0011101",
        "5": "0111001", "6": "0000101", "7": "0010001", "8": "0001001", "9": "0010111",
    }
    R_CODES = {
        "0": "1110010", "1": "1100110", "2": "1101100", "3": "1000010", "4": "1011100",
        "5": "1001110", "6": "1010000", "7": "1000100", "8": "1001000", "9": "1110100",
    }
    PARITY_TABLE = {
        "0": "LLLLLL", "1": "LLGLGG", "2": "LLGGLG", "3": "LLGGGL", "4": "LGLLGG",
        "5": "LGGLLG", "6": "LGGGLL", "7": "LGLGLG", "8": "LGLGGL", "9": "LGGLGL",
    }

    @classmethod
    def compute_check_digit(cls, digits_12: str) -> str:
        clean = "".join(ch for ch in digits_12 if ch.isdigit())
        if len(clean) < 12:
            raise ValueError(f"Requires at least 12 digits for EAN-13, got: {digits_12}")
        d12 = clean[:12]
        sum_odd = sum(int(d12[i]) for i in range(0, 12, 2))
        sum_even = sum(int(d12[i]) for i in range(1, 12, 2))
        check = (10 - ((sum_odd + 3 * sum_even) % 10)) % 10
        return str(check)

    @classmethod
    def normalize_ean13(cls, raw_code: str) -> str:
        clean = "".join(ch for ch in raw_code if ch.isdigit())
        d12 = clean[:12]
        chk = cls.compute_check_digit(d12)
        return f"{d12[0]} {d12[1:7]} {d12[7:12]}{chk}"

    @classmethod
    def encode_95_bits(cls, ean13_str: str) -> str:
        clean = "".join(ch for ch in ean13_str if ch.isdigit())
        if len(clean) != 13:
            clean = clean[:12] + cls.compute_check_digit(clean[:12])
        expected_chk = cls.compute_check_digit(clean[:12])
        if clean[12] != expected_chk:
            raise ValueError(f"Invalid EAN-13 check digit in {clean} (expected {expected_chk})")

        first_digit = clean[0]
        left_6 = clean[1:7]
        right_6 = clean[7:13]
        parity = cls.PARITY_TABLE[first_digit]

        bits = ["101"]
        for ch, p in zip(left_6, parity):
            bits.append(cls.L_CODES[ch] if p == "L" else cls.G_CODES[ch])
        bits.append("01010")
        for ch in right_6:
            bits.append(cls.R_CODES[ch])
        bits.append("101")

        bit_str = "".join(bits)
        assert len(bit_str) == 95
        return bit_str

    @classmethod
    def render_ean13_svg_rects(
        cls,
        ean13_str: str,
        x_start: float = 3.2,
        y_top: float = 0.8,
        module_w: float = 0.33,
        data_h: float = 7.9,
        guard_h: float = 9.1,
    ) -> str:
        bit_str = cls.encode_95_bits(ean13_str)
        guard_indices = set(range(0, 3)) | set(range(45, 50)) | set(range(92, 95))
        rects = []
        i = 0
        while i < 95:
            if bit_str[i] == "1":
                is_guard = i in guard_indices
                j = i
                while j < 95 and bit_str[j] == "1" and (j in guard_indices) == is_guard:
                    j += 1
                run_len = j - i
                rx = x_start + i * module_w
                rw = run_len * module_w
                rh = guard_h if is_guard else data_h
                rects.append(
                    f'<rect x="{rx:.3f}" y="{y_top:.2f}" width="{rw:.3f}" height="{rh:.2f}" '
                    f'data-bit-start="{i}" data-bit-len="{run_len}"/>'
                )
                i = j
            else:
                i += 1
        return "".join(rects)

    @classmethod
    def decode_svg_bars_and_verify(cls, svg_str: str) -> dict:
        root = ET.fromstring(svg_str.encode("utf-8") if isinstance(svg_str, str) else svg_str)
        bars_group = None
        num_el = None
        for el in root.iter():
            if el.attrib.get("id") == "ean13-vector-bars":
                bars_group = el
            elif el.attrib.get("id") == "barcode-number":
                num_el = el
        if bars_group is None or num_el is None:
            return {"valid": False, "error": "Missing ean13-vector-bars or barcode-number"}

        printed_str = "".join(ch for ch in (num_el.text or "") if ch.isdigit())
        bits = ["0"] * 95
        x_start = 3.2
        module_w = 0.33

        for r in bars_group.iter():
            if r.tag.endswith("rect"):
                rx = float(r.attrib["x"])
                rw = float(r.attrib["width"])
                idx_start = int(round((rx - x_start) / module_w))
                run_len = int(round(rw / module_w))
                for k in range(idx_start, min(95, idx_start + run_len)):
                    if k >= 0:
                        bits[k] = "1"

        bit_str = "".join(bits)
        if bit_str[:3] != "101" or bit_str[45:50] != "01010" or bit_str[92:95] != "101":
            return {"valid": False, "error": f"Guard bars invalid: {bit_str}"}

        inv_L = {v: k for k, v in cls.L_CODES.items()}
        inv_G = {v: k for k, v in cls.G_CODES.items()}
        inv_R = {v: k for k, v in cls.R_CODES.items()}
        inv_P = {v: k for k, v in cls.PARITY_TABLE.items()}

        left_digits, parity_seq = [], []
        for idx in range(6):
            chunk = bit_str[3 + idx * 7 : 3 + (idx + 1) * 7]
            if chunk in inv_L:
                left_digits.append(inv_L[chunk])
                parity_seq.append("L")
            elif chunk in inv_G:
                left_digits.append(inv_G[chunk])
                parity_seq.append("G")
            else:
                return {"valid": False, "error": f"Invalid left chunk {idx}: {chunk}"}

        first_digit = inv_P.get("".join(parity_seq))
        if first_digit is None:
            return {"valid": False, "error": f"Invalid parity sequence: {parity_seq}"}

        right_digits = []
        for idx in range(6):
            chunk = bit_str[50 + idx * 7 : 50 + (idx + 1) * 7]
            if chunk in inv_R:
                right_digits.append(inv_R[chunk])
            else:
                return {"valid": False, "error": f"Invalid right chunk {idx}: {chunk}"}

        decoded_13 = first_digit + "".join(left_digits) + "".join(right_digits)
        chk_expected = cls.compute_check_digit(decoded_13[:12])
        checksum_ok = decoded_13[12] == chk_expected
        matches_printed = decoded_13 == printed_str

        return {
            "valid": checksum_ok and matches_printed,
            "decoded_ean13": decoded_13,
            "printed_ean13": printed_str,
            "checksum_ok": checksum_ok,
            "bit_length": len(bit_str),
        }
