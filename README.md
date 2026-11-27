# An Hạnh Ba Làng — Packaging & Prepress Studio Workspace (Structured Core & Versioned Releases)

Workspace quản lý tập trung toàn bộ **5 Skills Thiết kế & Kiểm định Bao bì** cùng hệ thống **Prepress & Modular Packaging Engine** cho thương hiệu **An Hạnh Ba Làng (Tĩnh Gia - Thanh Hóa)** tại `/Users/Shared/bl-creator/bl.marketing`.

Hệ thống được thiết kế theo nguyên lý **Phân tách Đơn nhiệm (`core/`) & Lưu trữ Xuất bản theo Phiên bản (`releases/<version>/`)** giúp mở rộng dễ dàng, không bao giờ chồng lấn nhiệm vụ hoặc ghi đè mất lịch sử các bản in.

---

## 1. Tài Liệu Dành Cho AI Agent & Kỹ Sư Chế Bản

- **Chỉ dẫn Gốc cho AI Agent (Đọc đầu tiên):** [`AGENTS.md`](file:///Users/Shared/bl-creator/bl.marketing/AGENTS.md)
- **Sổ tay Kịch bản Thực chiến (SOP Playbook):** [`guidelines/AGENT_TOOL_PLAYBOOK.md`](file:///Users/Shared/bl-creator/bl.marketing/guidelines/AGENT_TOOL_PLAYBOOK.md)
- **Kiến trúc Phân tầng `core/` vs `releases/`:** [`guidelines/ARCHITECTURE_AND_VERSIONING.md`](file:///Users/Shared/bl-creator/bl.marketing/guidelines/ARCHITECTURE_AND_VERSIONING.md)
- **Ma trận Định tuyến 5 Skills:** [`guidelines/SKILLS_ROUTING_MATRIX.md`](file:///Users/Shared/bl-creator/bl.marketing/guidelines/SKILLS_ROUTING_MATRIX.md)
- **Giao diện Web Studio Trực quan:** [`studio/index.html`](file:///Users/Shared/bl-creator/bl.marketing/studio/index.html)

---

## 2. Cấu Trúc Phân Tầng (`core/` vs `releases/<version>/`)

| Phân vùng | Thư mục / Tệp tin | Trách nhiệm Duy nhất (Single Responsibility) |
| :--- | :--- | :--- |
| **`core/tokens/`** | `brands.json`, `layouts.json` | Dữ liệu sản phẩm, bảng màu, dinh dưỡng, pháp lý (3 SKU) & khung lưới hình học tham số (3 Layout) |
| **`core/components/`** | `registry.py` | Thư viện 4 biến thể Logo khắc gỗ, 3 biến thể Header cô lập bằng Nested SVG & thuật toán `auto_fit_attr` |
| **`core/generators/`** | `gs1_barcode.py`, `label_compiler.py`, `prepress_separations.py`, `hybrid_pipeline.py` | Mã vạch GS1 EAN-13 95-bit; lắp ghép nhãn/hộp quà; tách bản kẽm Ép Kim Vàng (`100% K`), Khuôn Phủ UV Định Hình & xuất Vector PDF/X |
| **`core/qa/`** | `inspector_9gate.py` | Cổng kiểm định độc lập 9 Cổng (Read-Only Gatekeeper) chặn mọi lỗi cắt chữ, tràn lề, sai mã vạch hoặc phủ UV đè vùng cấm |
| **`releases/<version>/`** | `v5.0.0/`, `v6.0.0/`, `latest/` | Lưu trữ tách biệt từng phiên bản phát hành gồm 6 phân mục (`01_labels` .. `06_qa_reports`) kèm `manifest.json` khóa mã băm SHA-256 |

---

## 3. Các Lệnh Điều Phối Trung Tâm (`bl_cli.py`)

```bash
cd /Users/Shared/bl-creator/bl.marketing

# 1. Xem trạng thái tổng quan của Core, 5 Skills và lịch sử các bản phát hành
python3 bl_cli.py status

# 2. Chạy kiểm định độc lập 9 Cổng QA (Read-Only)
python3 bl_cli.py qa

# 3. Xuất bản phát hành mới theo Semantic Version (tự động cập nhật symlink releases/latest)
python3 bl_cli.py release --version v6.0.0 --notes "Full 9-Gate Prepress, Spot Foil/UV & Vector PDF Release"

# 4. Liệt kê và so sánh sự thay đổi (SHA-256 Diff) giữa 2 phiên bản
python3 bl_cli.py list-releases
python3 bl_cli.py diff-releases --v1 v5.0.0 --v2 v6.0.0

# 5. Thay thế độc lập (Hot-Swap) một thành phần với khóa SHA-256
python3 bl_cli.py swap --sku mam_tom_thuong_hang --layout bottle_1000ml_254x94 --slot logo --variant minimal_sail_seal
```
# bl.marketing
# bl.marketing
# bl.marketing
# bl.marketing
# bl.marketing
