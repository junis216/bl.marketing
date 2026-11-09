# Kiến Trúc Phân Tầng `core/` vs `releases/<version>/` (`ARCHITECTURE_AND_VERSIONING.md`)

Tài liệu này mô tả chi tiết cấu trúc lưu trữ phân tách giữa **Lõi Công Cụ (`core/`)** và **Sản Phẩm Đầu Ra Theo Phiên Bản (`releases/<version>/`)** tại `/Users/Shared/bl-creator/bl.marketing`.

---

## 1. Sơ Đồ Cây Thư Mục Chuẩn Hóa

```text
/Users/Shared/bl-creator/bl.marketing/
├── AGENTS.md                                      # [BẮT BUỘC ĐỌC ĐẦU TIÊN] Chỉ dẫn điều phối cho AI Agent
├── README.md                                      # Tổng quan kiến trúc & hướng dẫn nhanh cho người dùng
├── bl_cli.py                                      # CLI điều phối trung tâm (status, qa, release, diff-releases, swap)
│
├── core/                                          # [LÕI HỆ THỐNG ĐƠN NHIỆM — KHÔNG CHỨA FILE OUTPUT]
│   ├── __init__.py
│   ├── tokens/                                    # Tầng 1: Dữ liệu & Tham số Hình học (Single Source of Truth)
│   │   ├── brands.json                            #   - Dữ liệu thương hiệu, bảng màu, dinh dưỡng, pháp lý 3 SKU
│   │   └── layouts.json                           #   - Khung lưới tham số cho 3 quy cách (254x94, 120x94, 120x30)
│   ├── components/                                # Tầng 2: Thư viện Component Vector Cô lập
│   │   ├── __init__.py
│   │   └── registry.py                            #   - 4 biến thể Logo, 3 biến thể Header & thuật toán Auto-Fit Text
│   ├── generators/                                # Tầng 3: Các Bộ Biên Dịch Chuyên Biệt (Không chồng lấn)
│   │   ├── __init__.py
│   │   ├── gs1_barcode.py                         #   - Mã hóa & giải mã nhị phân 95-bit GS1 EAN-13 (Modulo-10)
│   │   ├── label_compiler.py                      #   - Lắp ghép Nhãn, Bình bản, Khuôn bế hộp & Hot-Swap SHA-256
│   │   ├── prepress_separations.py                #   - Tách Khuôn Ép Kim (100% K), Khuôn Spot UV & Xuất Vector PDF/X
│   │   └── hybrid_pipeline.py                     #   - Vector hóa ảnh AI (VTracer/OpenCV) & sửa nhanh Semantic ID
│   ├── qa/                                        # Tầng 4: Cổng Kiểm Định Chất Lượng Độc Lập (Read-Only Gatekeeper)
│   │   ├── __init__.py
│   │   └── inspector_9gate.py                     #   - Bộ kiểm định 9 Cổng bắt buộc trước mọi lần phát hành
│   ├── prompts/                                   # Tầng 5: Thư viện Prompt Nghệ thuật & Kịch bản Mở rộng
│   │   ├── art_prompts_library.md                 #   - Prompt tạo hình minh họa khắc gỗ / Đông Hồ
│   │   └── continuation_prompts.md                #   - Master Prompts cho các giai đoạn mở rộng tiếp theo
│   └── templates/                                 # Tầng 6: Các bản SVG chuẩn tham chiếu cho Hybrid Pipeline
│       ├── mam_tom_254x94.svg
│       ├── nuoc_mam_254x94.svg
│       └── mam_tep_254x94.svg
│
├── releases/                                      # [KHO LƯU TRỮ OUTPUT THEO PHIÊN BẢN — BẤT BIẾN & CÓ MANIFEST]
│   ├── VERSION_REGISTRY.json                      # Sổ cái theo dõi lịch sử toàn bộ các phiên bản phát hành
│   ├── latest -> v6.0.0                           # Symlink luôn trỏ tới phiên bản chuẩn mới nhất đã đạt 100% QA
│   ├── v5.0.0/                                    # Bản lưu lịch sử v5.0.0 (Baseline 8-Gate QA: 17 files)
│   │   ├── manifest.json                          #   - Danh sách file + mã băm SHA-256 của v5.0.0
│   │   ├── 01_labels/                             #   - 10 file SVG nhãn (3 SKU x 3 Layout + 1 bản Hot-Swap)
│   │   ├── 02_prepress_proofs/                    #   - 3 file Bình bản nhà in 284x124mm
│   │   ├── 03_box_dielines/                       #   - 3 file Khuôn bế hộp quà 274x194mm
│   │   └── 06_qa_reports/                         #   - Báo cáo QA của v5.0.0
│   └── v6.0.0/                                    # Bản phát hành hiện hành v6.0.0 (Full 9-Gate QA: 29 files)
│       ├── manifest.json                          #   - Danh sách file + mã băm SHA-256 của toàn bộ 29 thành phẩm
│       ├── 01_labels/                             #   - 10 file SVG nhãn thành phẩm
│       ├── 02_prepress_proofs/                    #   - 3 file Bình bản nhà in CMYK + Ốc chồng màu (284x124mm)
│       ├── 03_box_dielines/                       #   - 3 file Khuôn bế hộp quà 4 mặt (274x194mm)
│       ├── 04_spot_separations/                   #   - 9 file Tách Khuôn Ép Kim Vàng (100% K), Khuôn UV & Overprint
│       ├── 05_vector_pdf/                         #   - 3 file Vector PDF/X-4 không lỗi font (284x124mm)
│       └── 06_qa_reports/                         #   - Báo cáo chi tiết `qa_9gate_report.json`
│
├── guidelines/                                    # [TÀI LIỆU QUY CHUẨN & HƯỚNG DẪN AGENT]
│   ├── AGENT_TOOL_PLAYBOOK.md                     # Sổ tay SOP thực chiến cho từng tác vụ
│   ├── ARCHITECTURE_AND_VERSIONING.md             # Tài liệu kiến trúc phân tầng & quản lý phiên bản (file này)
│   └── SKILLS_ROUTING_MATRIX.md                   # Bảng ánh xạ 5 Skills sang cấu trúc `core/` mới
│
└── studio/                                        # [GIAO DIỆN WEB STUDIO TRỰC QUAN]
    └── index.html                                 # Dashboard đọc tự động từ `../releases/latest/`
```

---

## 2. Quy Chuẩn Đặt Tên Phiên Bản (`Semantic Versioning` Cho Bao Bì)

Khi phát hành bản mới qua `python3 bl_cli.py release --version vX.Y.Z`:
- **Major (`v5.0.0` -> `v6.0.0`):** Khi bổ sung thêm tầng công nghệ chế bản mới (ví dụ: bổ sung hệ thống tách khuôn Ép Kim Vàng, Khuôn Spot UV, xuất Vector PDF/X và nâng cấp từ 8 lên 9 Cổng QA).
- **Minor (`v6.0.0` -> `v6.1.0`):** Khi thêm dòng sản phẩm (SKU) mới, thêm kích thước khuôn nhãn (Layout) mới hoặc thêm biến thể Logo/Header mới vào `core/components/registry.py`.
- **Patch (`v6.0.0` -> `v6.0.1`):** Khi điều chỉnh nội dung chữ (độ đạm, số điện thoại, địa chỉ, hạn sử dụng, mã số TCB) trong `core/tokens/brands.json`.
