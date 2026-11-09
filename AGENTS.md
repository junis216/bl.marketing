# AGENTS.md — Quy Tắc Vận Hành & Điều Phối Công Cụ Dành Cho AI Agent

> **ĐỌC TÀI LIỆU NÀY ĐẦU TIÊN TRƯỚC KHI THỰC HIỆN BẤT KỲ THAO TÁC NÀO TRONG WORKSPACE.**
> Workspace `/Users/Shared/bl-creator/bl.marketing` được thiết kế theo kiến trúc **Phân tầng Đơn nhiệm (Single-Responsibility Core) & Quản lý Bản phát hành theo Phiên bản (Immutable Versioned Releases)**.

---

## 1. Bản Đồ Phân Tách Kiến Trúc (`core/` vs `releases/` vs `guidelines/`)

Để tránh tuyệt đối tình trạng "sửa chỗ này hỏng chỗ khác" hoặc ghi đè mất lịch sử các bản in trước đó, hệ thống chia làm 4 phân vùng độc lập:

| Phân vùng | Đường dẫn | Quyền hạn của Agent | Nhiệm vụ duy nhất (Zero Overlap) |
| :--- | :--- | :--- | :--- |
| **1. Lõi Hệ Thống (`core/`)** | `/Users/Shared/bl-creator/bl.marketing/core/` | **Chỉ sửa khi nâng cấp dữ liệu gốc, thêm biến thể hoặc nâng cấp thuật toán** | Chứa `tokens/`, `components/`, `generators/`, `qa/`, `prompts/` và `templates/`. Không bao giờ lưu file xuất bản (output) vào trong `core/`. |
| **2. Kho Phát Hành (`releases/`)** | `/Users/Shared/bl-creator/bl.marketing/releases/` | **CẤM sửa tay trực tiếp** — Chỉ sinh tự động qua `bl_cli.py release --version <vX.Y.Z>` | Lưu trữ các bản xuất theo từng phiên bản độc lập (`v5.0.0`, `v6.0.0`...) kèm `manifest.json` (mã băm SHA-256) và symlink `releases/latest`. |
| **3. Sổ Tay Chỉ Dẫn (`guidelines/`)** | `/Users/Shared/bl-creator/bl.marketing/guidelines/` | **Đọc để định tuyến (Routing) & Cập nhật khi có quy chuẩn mới** | Chứa kịch bản SOP sử dụng tool (`AGENT_TOOL_PLAYBOOK.md`), quy chuẩn kiến trúc (`ARCHITECTURE_AND_VERSIONING.md`) và ma trận 5 Skills (`SKILLS_ROUTING_MATRIX.md`). |
| **4. Giao Diện Trực Quan (`studio/`)** | `/Users/Shared/bl-creator/bl.marketing/studio/index.html` | **Đọc dữ liệu từ `../releases/latest/`** | Bảng điều khiển Web Studio tĩnh để người dùng xem trực tiếp bản phát hành mới nhất (`releases/latest`) trên trình duyệt. |

---

## 2. Ranh Giới Trách Nhiệm Trong `core/` (Chống Chồng Lấn Nhiệm Vụ)

Mỗi thư mục con trong `core/` chỉ đảm nhận **ĐÚNG 1 NHIỆM VỤ** và không được xâm phạm sang nhiệm vụ của module khác:

1. **`core/tokens/brands.json` (Dữ liệu Sản phẩm & Bảng màu)**:
   - **Được phép chứa:** Tên thương hiệu, tên sản phẩm, bảng màu Hex (`primary`, `secondary`, `gold_solid`, `surface_bg`), thành phần dinh dưỡng, địa chỉ pháp lý, mã số `barcode_number` (GS1 EAN-13).
   - **CẤM chứa:** Tọa độ `x, y, width, height` hoặc mã lệnh SVG.
2. **`core/tokens/layouts.json` (Khung Lưới Hình Học Tham Số)**:
   - **Được phép chứa:** Kích thước khổ giấy (`canvas`), độ tràn lề (`bleed`), khoảng an toàn (`safe_margin`), đường chia cột (`dividers`) và tọa độ khung chứa (`slots`: `x, y, w, h`).
   - **CẤM chứa:** Nội dung chữ, màu sắc thương hiệu hoặc hình vẽ của bất kỳ SKU cụ thể nào.
3. **`core/components/registry.py` (Thư viện Component Cô Lập)**:
   - **Được phép chứa:** Các hàm trả về thẻ `<svg id="slot-*" viewBox="0 0 W H" preserveAspectRatio="xMidYMid meet">...</svg>` cho từng biến thể Logo (`woodcut_boats`, `woodcut_barrel`, `minimal_sail_seal`, `royal_monogram_ah`) và Header (`classic_heritage`, `modern_capsule_est`, `royal_scroll_banner`), cùng hàm co giãn chữ tự động `auto_fit_attr()`.
   - **CẤM chứa:** Logic đọc/ghi file, logic tạo bình bản in hay kiểm định QA.
4. **`core/generators/` (Các Bộ Biên Dịch Chuyên Biệt)**:
   - `gs1_barcode.py`: Chỉ tính toán checksum Modulo-10, sinh chuỗi 95-bit nhị phân và giải mã ngược các vạch `<rect>` của mã vạch EAN-13.
   - `label_compiler.py`: Chỉ kết hợp `brands.json` + `layouts.json` + `registry.py` để xuất SVG nhãn hoàn chỉnh, khuôn bế hộp quà (`274x194mm`), bình bản cơ bản (`284x124mm`) và thực hiện `hot_swap_component()` kèm khóa SHA-256.
   - `prepress_separations.py`: Chỉ phụ trách tách bản kẽm Ép Kim Vàng (`SPOT_FOIL_GOLD` 100% K), Khuôn Phủ UV Định Hình (`SPOT_UV_VARNISH` kèm 2 vùng cấm UV), Bản Overprint và kết xuất file **Vector PDF/X (`0` đối tượng `/Font` rời)**.
   - `hybrid_pipeline.py`: Chỉ phụ trách vector hóa ảnh AI (VTracer/OpenCV) và cập nhật nhanh trường text qua Semantic ID trên một file SVG đơn lẻ.
5. **`core/qa/inspector_9gate.py` (Cổng Kiểm Định Độc Lập Read-Only)**:
   - **Được phép làm:** Đọc chuỗi SVG/PDF do `core/generators/` tạo ra và chấm điểm 9 Cổng kỹ thuật (Text Clipping, AABB Collision, GS1 95-bit Scanline, WCAG AAA Contrast, Aspect-Ratio Lock, 24 Semantic IDs, Prepress/Dieline Paths, SHA-256 Neighbor Lock, Spot Foil/UV Keep-Out & Vector PDF).
   - **CẤM làm:** Tự ý sửa đổi dữ liệu trong `core/tokens/` hay bỏ qua bất kỳ lỗi nào.

---

## 3. Ma Trận Định Tuyến Công Cụ & Skills Cho Agent (Decision Tree)

Khi nhận yêu cầu từ người dùng, Agent **PHẢI** tra cứu bảng dưới đây để gọi đúng Skill và chạy đúng công cụ mà không viết lại script rời rạc:

| Yêu cầu của Người dùng | Skill Cần Tra Cứu (`lookup_skills`) | File `core/` Cần Tác Động | Lệnh Thực Thi & Kiểm Định (`bl_cli.py`) |
| :--- | :--- | :--- | :--- |
| **1. Xem trạng thái hiện tại, danh sách SKU, Layout và các Version đã xuất** | Không cần gọi thêm nếu chỉ kiểm tra nhanh | Không sửa file | `python3 bl_cli.py status` và `python3 bl_cli.py list-releases` |
| **2. Đổi nhanh thông tin (độ đạm, SĐT, NSX) hoặc lấy prompt vẽ minh họa khắc gỗ** | `user:hybrid-packaging-studio` | `core/tokens/brands.json` hoặc `core/prompts/art_prompts_library.md` | `python3 bl_cli.py release --version v6.x.x --notes "Update product data"` |
| **3. Thay đổi kiểu Logo / Header cho 1 sản phẩm mà không làm lệch các phần khác** | `user:modular-brand-packaging-system` | `core/components/registry.py` | `python3 bl_cli.py swap --sku <sku> --slot logo --variant <variant> --version <ver>` |
| **4. Thêm dòng sản phẩm (SKU) mới hoặc kích thước bao bì (Layout) mới** | `user:modular-brand-packaging-system` & `user:vector-packaging-designer` | `core/tokens/brands.json` hoặc `core/tokens/layouts.json` | `python3 bl_cli.py release --version v6.x.x --notes "Add new SKU/Layout"` |
| **5. Xuất bình bản nhà in, khuôn bế hộp quà, bản kẽm Ép Kim Vàng, Khuôn UV & Vector PDF** | `user:packaging-dieline-imposition-studio` | `core/generators/prepress_separations.py` | `python3 bl_cli.py release --version v6.x.x --notes "Prepress & Spot Separations"` |
| **6. Kiểm tra lỗi cắt chữ, tràn lề, mã vạch EAN-13, vùng cấm UV hoặc so sánh 2 phiên bản** | `user:packaging-qa-prepress-inspector` | `core/qa/inspector_9gate.py` | `python3 bl_cli.py qa` và `python3 bl_cli.py diff-releases --v1 v5.0.0 --v2 v6.0.0` |

---

## 4. Quy Trình 4 Bước Bắt Buộc Khi Thực Hiện Mọi Nâng Cấp

1. **Bước 1 — Kiểm tra Trạng thái (`Inspect`):** Chạy `python3 bl_cli.py status` để biết phiên bản `latest` hiện tại là bao nhiêu (ví dụ `v6.0.0`).
2. **Bước 2 — Chỉnh sửa đúng tầng trong `core/` (`Modify Core`):** Chỉ sửa đúng module có trách nhiệm tương ứng trong `core/` theo Mục 2.
3. **Bước 3 — Kiểm định 9 Cổng (`Verify 9-Gate QA`):** Chạy `python3 bl_cli.py qa`. Nếu bất kỳ cổng nào báo `FAIL`, phải sửa ngay trong `core/` cho đến khi đạt `9/9 Gates (100.0%)`.
4. **Bước 4 — Đóng gói Phiên bản Mới (`Versioned Release`):** Chạy `python3 bl_cli.py release --version vX.Y.Z --notes "Mô tả ngắn gọn thay đổi"` để hệ thống xuất toàn bộ 28 file vào `releases/vX.Y.Z/`, tính toán mã băm `manifest.json` và tự động cập nhật con trỏ `releases/latest` -> `vX.Y.Z`.
