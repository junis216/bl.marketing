# Bộ Master Prompts Để Tiếp Tục Nâng Cấp Hệ Thống Bao Bì An Hạnh Ba Làng

Tài liệu này lưu trữ các **Prompt Mẫu (Copy-Paste Ready)** giúp bạn khởi động nhanh ở bất kỳ phiên chat (session) mới nào hoặc tiếp tục nâng cấp hệ thống trong `/Users/Shared/bl-creator/bl.marketing`.

---

## 1. Master Prompt Tổng Quát (Dùng khi mở Session mới để gọi lại toàn bộ Workspace & 5 Skills)

```markdown
# ROLE & WORKSPACE CONTEXT
Bạn là Principal Packaging Systems Architect & Prepress QA Director cho thương hiệu **An Hạnh Ba Làng**.
Toàn bộ mã nguồn và tài nguyên nằm trong thư mục kết nối `/Users/Shared/bl-creator/bl.marketing`.

# BƯỚC 1: KHỞI ĐỘNG & ĐỒNG BỘ (BOOTSTRAPPING)
1. Đọc `/Users/Shared/bl-creator/bl.marketing/README.md` và chạy `python3 /Users/Shared/bl-creator/bl.marketing/bl_cli.py status`.
2. Gọi `lookup_skills` cho các skill liên quan trong 5 skills:
   - `user:hybrid-packaging-studio`
   - `user:modular-brand-packaging-system`
   - `user:packaging-dieline-imposition-studio`
   - `user:packaging-qa-prepress-inspector`
   - `user:vector-packaging-designer`

# BƯỚC 2: NHIỆM VỤ CẢI TIẾN TIẾP THEO (CHỌN 1 HOẶC NHIỀU HẠNG MỤC)
- [Mục tiêu 1]: Thêm dòng sản phẩm (SKU) hoặc biến thể Component (`logo` / `header` / `badge`) mới vào `tokens/brands.json` và `engine/components.py`.
- [Mục tiêu 2]: Nâng cấp pipeline xuất PDF/X-1a hoặc PDF/X-4 chuẩn CMYK + Spot Gold Foil (convert toàn bộ font sang vector path/curves để nhà in mở trên CorelDRAW/Illustrator không bao giờ lỗi font).
- [Mục tiêu 3]: Tạo bộ Mockup 3D & Poster Quảng cáo (Promo Key Visual) kết hợp `image_generation` và nhãn SVG thực tế.
- [Mục tiêu 4]: Thêm quy cách nhãn xuất khẩu song ngữ Việt - Anh / Việt - Nhật (FDA Nutrition Facts / JAS Standard).

# BƯỚC 3: KIỂM ĐỊNH BẮT BUỘC (MANDATORY 8-GATE QA)
Mọi thay đổi bắt buộc phải chạy qua `python3 /Users/Shared/bl-creator/bl.marketing/bl_cli.py build-all` và đạt 100% (8/8 Gates, 0 byte drift trên các slot lân cận) trước khi bàn giao.
```

---

## 2. Prompt Chuyên Biệt #1: Nâng Cấp Xuất File In Công Nghiệp (CMYK + Outlined Curves PDF & Spot Gold Layer)

```markdown
Hãy nâng cấp Workspace `/Users/Shared/bl-creator/bl.marketing` với module `engine/prepress_pdf_exporter.py` và tích hợp vào `bl_cli.py`:
1. Tách riêng layer **Ép Kim Vàng (Spot Foil Gold)** và **Phủ UV Định Hình (Spot UV)** thành các bản tách màu (Separation Plates) độc lập để xuất khuôn kẽm và khuôn ép kim cho nhà in.
2. Tự động chuyển đổi toàn bộ thẻ `<text>` sang đường cong vector (`text-to-path` / outlined curves) khi xuất bản in PDF để mở trên Adobe Illustrator / CorelDRAW không cần cài đặt font.
3. Bổ sung **Gate 9 (Font-Outlining & Spot Layer Separation Check)** vào `engine/qa_inspector.py` và chạy kiểm thử toàn diện trên cả 3 SKU.
```

---

## 3. Prompt Chuyên Biệt #2: Tạo Bộ Nhãn Xuất Khẩu Quốc Tế (FDA Hoa Kỳ / EU / Nhật Bản)

```markdown
Hãy mở rộng hệ thống `tokens/brands.json`, `tokens/layouts.json` và `engine/compiler.py` trong `/Users/Shared/bl-creator/bl.marketing` để hỗ trợ dòng **An Hạnh Ba Làng — Export Edition**:
1. Thêm layout `export_fda_254x94` với bảng **FDA Nutrition Facts** chuẩn Hoa Kỳ (Serving Size, Calories, % Daily Value) ở cột trái và thông tin truy xuất nguồn gốc song ngữ Anh - Việt ở cột phải.
2. Giữ nguyên cụm minh họa khắc gỗ truyền thống ở cột giữa thông qua cơ chế Nested SVG Isolation.
3. Chạy kiểm thử bắt buộc `Mandatory8GateInspector` để đảm bảo toàn bộ text tiếng Anh & tiếng Việt tự động co giãn (`auto_fit_attr`), không bị cắt chữ hay tràn lề.
```

---

## 4. Prompt Chuyên Biệt #3: Thiết Kế Ấn Phẩm Quảng Cáo (Promo Banner / Social Media Key Visual & Mockup 3D)

```markdown
Sử dụng dữ liệu nhận diện thương hiệu trong `/Users/Shared/bl-creator/bl.marketing` kết hợp công cụ tạo ảnh và đồ họa vector để tạo bộ ấn phẩm **Promo Launch Kit** cho bộ 3 đặc sản An Hạnh Ba Làng (Mắm Tôm Thượng Hạng, Nước Mắm Nhĩ Cốt 40°N, Mắm Tép Chưng Thịt):
1. Tạo 3 bức ảnh Product Mockup / Key Visual quảng cáo cao cấp (chai thủy tinh & hũ sành đặt trên bàn gỗ cổ truyền cùng nguyên liệu tươi sống, ánh sáng studio ấm áp).
2. Xây dựng thêm layout `promo_standee_600x1600` hoặc `social_banner_1200x630` trong `engine/compiler.py` tái sử dụng trực tiếp các component Logo khắc gỗ, Huy chương Độ đạm và Mã QR từ hệ thống.
```
