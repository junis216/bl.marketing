#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pure-Python ISO/IEC 18004 QR Code Vector Engine (Zero External Dependencies)
===========================================================================
Generates scannable QR Code matrices (Version 2-M: 25x25 up to 26 bytes,
Version 3-M: 29x29 up to 42 bytes) with full GF(256) Reed-Solomon ECC,
BCH(15,5) format information, and optimal mask penalty scoring.
Outputs crisp SVG `<path>` or PDF vector rectangles.
"""


class QRVectorEngine:
    # Version specs for Error Correction Level M (1 block)
    # (version, size, data_codewords, ecc_codewords, align_pos)
    VERSION_SPECS_M = [
        (2, 25, 28, 16, 18),
        (3, 29, 44, 26, 22),
    ]

    # GF(256) with primitive polynomial 0x11D
    _EXP = [0] * 512
    _LOG = [0] * 256
    _v = 1
    for _i in range(255):
        _EXP[_i] = _v
        _LOG[_v] = _i
        _v <<= 1
        if _v & 0x100:
            _v ^= 0x11D
    for _i in range(255, 512):
        _EXP[_i] = _EXP[_i - 255]

    @classmethod
    def _gf_mul(cls, a: int, b: int) -> int:
        if a == 0 or b == 0:
            return 0
        return cls._EXP[cls._LOG[a] + cls._LOG[b]]

    @classmethod
    def _rs_generator(cls, degree: int) -> list[int]:
        poly = [1]
        for i in range(degree):
            factor = [1, cls._EXP[i]]
            res = [0] * (len(poly) + 1)
            for j, a in enumerate(poly):
                for k, b in enumerate(factor):
                    res[j + k] ^= cls._gf_mul(a, b)
            poly = res
        return poly

    @classmethod
    def _rs_encode(cls, data: list[int], ecc_len: int) -> list[int]:
        gen = cls._rs_generator(ecc_len)
        buf = list(data) + [0] * ecc_len
        for i in range(len(data)):
            coef = buf[i]
            if coef != 0:
                for j in range(len(gen)):
                    buf[i + j] ^= cls._gf_mul(gen[j], coef)
        return buf[len(data) :]

    @staticmethod
    def _format_bits(mask_id: int) -> int:
        # EC Level M = 00 (0), mask_id = 0..7
        data = (0 << 3) | mask_id
        d = data << 10
        g = 0x537
        for i in range(4, -1, -1):
            if d & (1 << (i + 10)):
                d ^= g << i
        return ((data << 10) | d) ^ 0x5412

    @classmethod
    def encode_matrix(cls, payload: str) -> list[list[int]]:
        raw = payload.encode("utf-8")
        spec = None
        for ver, size, data_cw, ecc_cw, align_pos in cls.VERSION_SPECS_M:
            if len(raw) <= data_cw - 2:
                spec = (ver, size, data_cw, ecc_cw, align_pos)
                break
        if spec is None:
            raise ValueError(f"QR payload too long ({len(raw)} bytes > 42 bytes max): {payload}")

        ver, size, data_cw, ecc_cw, align_pos = spec

        # 1. Build bit stream: Byte mode (0100) + 8-bit length + bytes + terminator
        bits = [0, 1, 0, 0]
        for b in range(7, -1, -1):
            bits.append((len(raw) >> b) & 1)
        for byte in raw:
            for b in range(7, -1, -1):
                bits.append((byte >> b) & 1)

        total_data_bits = data_cw * 8
        for _ in range(min(4, total_data_bits - len(bits))):
            bits.append(0)
        while len(bits) % 8 != 0:
            bits.append(0)

        codewords = []
        for i in range(0, len(bits), 8):
            val = 0
            for b in range(8):
                val = (val << 1) | bits[i + b]
            codewords.append(val)

        pad_bytes = [0xEC, 0x11]
        p_idx = 0
        while len(codewords) < data_cw:
            codewords.append(pad_bytes[p_idx % 2])
            p_idx += 1

        ecc = cls._rs_encode(codewords, ecc_cw)
        all_cw = codewords + ecc
        stream = []
        for cw in all_cw:
            for b in range(7, -1, -1):
                stream.append((cw >> b) & 1)
        # Version 2 & 3 both require 7 remainder bits
        stream.extend([0] * 7)

        # 2. Initialize function pattern grid (-1 = unset, 0 = light, 1 = dark)
        grid = [[-1] * size for _ in range(size)]
        is_func = [[False] * size for _ in range(size)]

        def set_func(r: int, c: int, val: int):
            grid[r][c] = val
            is_func[r][c] = True

        # Finder patterns (7x7) + 1-module white separator
        def place_finder(r0: int, c0: int):
            for dr in range(-1, 8):
                for dc in range(-1, 8):
                    rr, cc = r0 + dr, c0 + dc
                    if 0 <= rr < size and 0 <= cc < size:
                        if 0 <= dr <= 6 and 0 <= dc <= 6:
                            dark = (
                                dr in (0, 6)
                                or dc in (0, 6)
                                or (2 <= dr <= 4 and 2 <= dc <= 4)
                            )
                            set_func(rr, cc, 1 if dark else 0)
                        else:
                            set_func(rr, cc, 0)

        place_finder(0, 0)
        place_finder(0, size - 7)
        place_finder(size - 7, 0)

        # Alignment pattern (5x5) centered at (align_pos, align_pos)
        for dr in range(-2, 3):
            for dc in range(-2, 3):
                dark = abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)
                set_func(align_pos + dr, align_pos + dc, 1 if dark else 0)

        # Timing patterns
        for i in range(8, size - 8):
            val = 1 if i % 2 == 0 else 0
            set_func(6, i, val)
            set_func(i, 6, val)

        # Dark module + reserve format info cells
        set_func(size - 8, 8, 1)
        for i in range(9):
            if i != 6:
                is_func[8][i] = True
                is_func[i][8] = True
        for i in range(size - 8, size):
            is_func[8][i] = True
        for i in range(size - 7, size):
            is_func[i][8] = True

        # 3. Place data bits in zig-zag order
        bit_idx = 0
        up = True
        col = size - 1
        while col > 0:
            if col == 6:
                col -= 1
            rows = range(size - 1, -1, -1) if up else range(size)
            for r in rows:
                for dc in (0, -1):
                    c = col + dc
                    if not is_func[r][c]:
                        grid[r][c] = stream[bit_idx] if bit_idx < len(stream) else 0
                        bit_idx += 1
            up = not up
            col -= 2

        # 4. Evaluate masks 0..7 and pick lowest penalty
        def apply_mask_and_score(mask_id: int) -> tuple[int, list[list[int]]]:
            mgrid = [row[:] for row in grid]
            for r in range(size):
                for c in range(size):
                    if not is_func[r][c]:
                        cond = (
                            (r + c) % 2 == 0 if mask_id == 0 else
                            r % 2 == 0 if mask_id == 1 else
                            c % 3 == 0 if mask_id == 2 else
                            (r + c) % 3 == 0 if mask_id == 3 else
                            (r // 2 + c // 3) % 2 == 0 if mask_id == 4 else
                            ((r * c) % 2 + (r * c) % 3) == 0 if mask_id == 5 else
                            ((r * c) % 2 + (r * c) % 3) % 2 == 0 if mask_id == 6 else
                            ((r + c) % 2 + (r * c) % 3) % 2 == 0
                        )
                        if cond:
                            mgrid[r][c] ^= 1

            # Place format bits
            fmt = cls._format_bits(mask_id)
            for i in range(6):
                b = (fmt >> (14 - i)) & 1
                mgrid[8][i] = b
                mgrid[size - 1 - i][8] = b
            mgrid[8][7] = (fmt >> 8) & 1
            mgrid[8][8] = (fmt >> 7) & 1
            mgrid[7][8] = (fmt >> 6) & 1
            for i in range(6):
                mgrid[5 - i][8] = (fmt >> (5 - i)) & 1
            mgrid[size - 7][8] = (fmt >> 8) & 1
            for i in range(8):
                mgrid[8][size - 8 + i] = (fmt >> (7 - i)) & 1

            # Penalty Rule 1: runs of 5+ same color
            pen = 0
            for r in range(size):
                run = 1
                for c in range(1, size):
                    if mgrid[r][c] == mgrid[r][c - 1]:
                        run += 1
                    else:
                        if run >= 5:
                            pen += run - 2
                        run = 1
                if run >= 5:
                    pen += run - 2
            for c in range(size):
                run = 1
                for r in range(1, size):
                    if mgrid[r][c] == mgrid[r - 1][c]:
                        run += 1
                    else:
                        if run >= 5:
                            pen += run - 2
                        run = 1
                if run >= 5:
                    pen += run - 2
            # Penalty Rule 2: 2x2 blocks
            for r in range(size - 1):
                for c in range(size - 1):
                    v = mgrid[r][c]
                    if mgrid[r][c + 1] == v and mgrid[r + 1][c] == v and mgrid[r + 1][c + 1] == v:
                        pen += 3
            return pen, mgrid

        best_pen = 10**9
        best_grid = None
        for mid in range(8):
            p, mg = apply_mask_and_score(mid)
            if p < best_pen:
                best_pen = p
                best_grid = mg
        return best_grid

    @classmethod
    def render_qr_svg_path(
        cls, payload: str, x_off: float = 0.85, y_off: float = 0.85, box_mm: float = 10.9
    ) -> str:
        """Render the QR matrix as a single merged horizontal-run SVG path."""
        mat = cls.encode_matrix(payload)
        n = len(mat)
        mod = box_mm / n
        cmds = []
        for r in range(n):
            c = 0
            while c < n:
                if mat[r][c] == 1:
                    c_end = c + 1
                    while c_end < n and mat[r][c_end] == 1:
                        c_end += 1
                    rx = x_off + c * mod
                    ry = y_off + r * mod
                    rw = (c_end - c) * mod
                    cmds.append(f"M{rx:.3f},{ry:.3f} h{rw:.3f} v{mod:.3f} h-{rw:.3f} Z")
                    c = c_end
                else:
                    c += 1
        return " ".join(cmds)

    @classmethod
    def iter_qr_rects_mm(
        cls, payload: str, x_off: float = 0.85, y_off: float = 0.85, box_mm: float = 10.9
    ):
        """Yield (x_mm, y_mm, w_mm, h_mm) tuples for native Vector PDF rendering."""
        mat = cls.encode_matrix(payload)
        n = len(mat)
        mod = box_mm / n
        for r in range(n):
            c = 0
            while c < n:
                if mat[r][c] == 1:
                    c_end = c + 1
                    while c_end < n and mat[r][c_end] == 1:
                        c_end += 1
                    yield (x_off + c * mod, y_off + r * mod, (c_end - c) * mod, mod)
                    c = c_end
                else:
                    c += 1
