# Framework Architecture Document (`FRAMEWORK_ARCHITECTURE.md`)

Tài liệu kiến trúc tổng thể của **An Hạnh Ba Làng — Modular Brand, Prepress & 9-Gate QA Packaging Framework (`v7.0.0`)**.

---

## 1. Tổng Quan Kiến Trúc 5 Tầng (5-Tier Decoupled Architecture)

Hệ thống được thiết kế theo nguyên lý **Single-Responsibility Core** và **Zero External Dependencies**, cho phép vận hành đồng thời qua **Python SDK**, **CLI (`bl_cli.py`)**, **Local-First Web Studio (`studio_server.py`)** và **AI Agent Skills**.

```text
+-----------------------------------------------------------------------+
|  Tầng 5: Presentation & Orchestration                                 |
|  • Web Studio UI (studio/index.html)  • CLI (bl_cli.py)  • SDK        |
+-----------------------------------+-----------------------------------+
                                    | REST API / Python Calls
                                    v
+-----------------------------------------------------------------------+
|  Tầng 4: Mandatory 9-Gate QA Gatekeeper (Read-Only)                   |
|  • core/qa/inspector_9gate.py (Chặn Save/Release nếu < 100%)          |
+-----------------------------------+-----------------------------------+
                                    | Inspects Compiled Outputs
                                    v
+-----------------------------------------------------------------------+
|  Tầng 3: Specialized Compilers & Encoders (`core/generators/`)        |
|  • label_compiler.py      (SVG Labels, Prepress 284x124, Box 274x194) |
|  • prepress_separations.py (Spot Foil 100%K, Spot UV, Vector PDF/X)   |
|  • gs1_barcode.py         (95-bit GS1 EAN-13 + Modulo-10 Decoder)     |
|  • qr_vector.py           (ISO/IEC 18004 QR v2/v3 Reed-Solomon)       |
|  • hybrid_pipeline.py     (VTracer / OpenCV AI Art Vectorization)     |
+-----------------------------------+-----------------------------------+
                                    | Reads Isolated Components & Tokens
                                    v
+-----------------------------------------------------------------------+
|  Tầng 1 & 2: Tokens & Isolated Components                             |
|  • core/tokens/brands.json   (Màu sắc, nội dung, pháp lý, qr_url)     |
|  • core/tokens/layouts.json  (Khung lưới tham số, bleed, safe_margin) |
|  • core/components/registry.py (Nested <svg overflow="hidden">)       |
+-----------------------------------------------------------------------+
                                    | Persists Immutable Snapshots
                                    v
+-----------------------------------------------------------------------+
|  Kho Phát Hành Bất Biến (`releases/<version>/`)                       |
|  • 01_labels/ .. 06_qa_reports/ + manifest.json (SHA-256) + latest    |
+-----------------------------------------------------------------------+
```

---

## 2. Cơ Chế Cô Lập Thành Phần & Chống Tràn Lề

### 2.1 Nested `<svg>` Viewport Isolation
Mỗi thành phần trên nhãn (Header, Logo Medallion, Bảng dinh dưỡng, Huy hiệu độ đạm, Cụm QR & EAN-13, Footer) được đóng gói trong thẻ `<svg id="slot-..." data-component="..." viewBox="0 0 W H" overflow="hidden">` độc lập:
- Mọi tọa độ bên trong chỉ tính cục bộ từ `(0, 0)` đến `(W, H)`.
- Khi thay thế một biến thể (`hot_swap_component`), chỉ XML của `target_slot_id` thay đổi; toàn bộ các slot lân cận được kiểm chứng giữ nguyên mã băm **SHA-256** (`0 byte drift`).

### 2.2 Auto-Fit Typography (`auto_fit_attr`)
Hàm `estimate_visual_width_mm()` tính độ rộng ước lượng theo từng ký tự tiếng Việt (kể cả ký tự rộng như `M, W, Đ, Ư, Ơ`). Nếu vượt quá `max_width_mm` của slot, trình biên dịch tự động gắn `textLength` và `lengthAdjust="spacingAndGlyphs"` để chữ co khít an toàn trong cột.

---

## 3. Các Bộ Biên Dịch Chế Bản & Mã Hóa (`core/generators/`)

1. **`GS1BarcodeEngine` (`gs1_barcode.py`):**
   - Tự động tính chữ số kiểm tra thứ 13 (Modulo-10), mã hóa đúng **95 module nhị phân** theo bảng `L/G/R` và hỗ trợ giải mã ngược trực tiếp từ các thẻ `<rect>` trong SVG để kiểm chứng máy quét POS đọc được.
2. **`QRVectorEngine` (`qr_vector.py`):**
   - Triển khai chuẩn **ISO/IEC 18004** (Version 2-M `25×25` và Version 3-M `29×29`) với mã sửa lỗi Reed-Solomon `GF(256)`, BCH format bits và chọn mask tối ưu hoàn toàn bằng Python chuẩn.
   - Xuất đồng nhất cả `<path>` SVG lẫn hình chữ nhật Vector PDF theo trường `qr_url` của từng SKU.
3. **`PrepressSeparationExporter` (`prepress_separations.py`):**
   - **Dẫn xuất tọa độ tham số (`_geom()`):** Mọi tọa độ bản tách khuôn Ép Kim Vàng, Spot UV và Vector PDF đều được tính động từ `layouts.json` (`bottle_1000ml_254x94`), đảm bảo độ lệch `0.00mm` khi điều chỉnh layout.
   - **Spot Foil Gold (`100% K`):** Xuất bản kẽm đen đặc `#000000` kèm 4 ốc chồng màu đối xứng.
   - **Spot UV Varnish & Keep-Out Zones:** Phủ bóng chọn lọc (`#EC008C`) và khóa cứng 2 vùng cấm UV (`inkjet-date-keepout-zone`, `barcode-keepout-zone`).
   - **Native Vector PDF/X:** Xuất PDF 1.6 thuần vector (`/MediaBox`, `/BleedBox`, `/TrimBox`, `/Separation /Spot_Foil_Gold`, `/Separation /Spot_UV_Varnish`), sử dụng đường cong Bézier bậc 3 cho vòng tròn/huy hiệu và `0` đối tượng `/Font` rời.

---

## 4. Cổng Kiểm Định Độc Lập 9 Cổng (`Mandatory9GateInspector`)

Mọi thao tác lưu token (`/api/save-sku`) và xuất bản (`bl_cli.py release`) đều phải vượt qua 100% 9 cổng:
1. **Gate 1:** DOM Text Clipping & Auto-Fit across isolated Sub-SVGs.
2. **Gate 2:** AABB Slot Collision (`0` giao cắt) & Safe-Zone (`bleed + safe_margin`).
3. **Gate 3:** GS1 EAN-13 95-Bit Scanline Decode & Dynamic QR Payload Verification.
4. **Gate 4:** WCAG AAA Contrast Ratio (`>= 7.0:1`).
5. **Gate 5:** Parametric Aspect-Ratio Lock (`|slot_ratio - viewBox_ratio| <= 0.025`).
6. **Gate 6:** 24/24 Semantic ID Completeness (cho nhãn `254×94mm`).
7. **Gate 7:** Prepress Crop/Reg & Box Dieline (`dieline-cut`, `dieline-crease`) Integrity.
8. **Gate 8:** SHA-256 Zero Side-Effects Component Isolation Lock.
9. **Gate 9:** Spot Foil Gold, Spot UV Keep-Out (`0` va chạm), Parametric Alignment (`<= 0.1mm`) & Vector PDF/X Verification.

---

## 5. Hợp Đồng API của Web Studio (`studio_server.py`)

| Method & Endpoint | Đầu vào | Đầu ra & Hành vi |
| :--- | :--- | :--- |
| `GET /api/state` | — | Trả về `brands`, `layouts`, `logo_variants`, `header_variants`, `registry` |
| `POST /api/preview` | `{sku, layout, logo_variant, header_variant, colors, product_data, view_mode}` | Biên dịch trên RAM (không ghi đĩa), trả về `{svg, qa}` |
| `POST /api/save-sku` | `{sku, ...}` | Chạy 9-Gate QA; nếu đạt 100% mới ghi vào `core/tokens/brands.json` |
| `POST /api/release` | `{version, notes}` | Gọi `build_versioned_release()`, trả về `manifest.json` |
| `GET /api/pdf?sku=...` | Query `sku` | Trả về file `application/pdf` Vector PDF/X (`284×124mm`) |
| `GET /api/export-zip?sku=...&version=latest` | Query `sku`, `version` | Nén toàn bộ SVG, tách bản kẽm, PDF/X và manifest của SKU thành `.zip` |
