# Sổ Tay Kịch Bản Thực Chiến Cho AI Agent (`AGENT_TOOL_PLAYBOOK.md`)

Tài liệu này cung cấp các **Quy trình Thao tác Chuẩn (SOP - Standard Operating Procedures)** kèm câu lệnh cụ thể để AI Agent thực thi chính xác từng yêu cầu mà không cần viết lại code từ đầu.

---

## Kịch Bản 1: Tạo Bản Phát Hành Mới Theo Phiên Bản (`Versioned Release`)

Khi bạn vừa cập nhật màu sắc, thông tin sản phẩm hoặc thêm tính năng mới trong `core/`, hãy đóng gói thành một phiên bản độc lập trong `releases/<version>/`:

```bash
cd /Users/Shared/bl-creator/bl.marketing

# 1. Chạy kiểm định độc lập 9 Cổng trước khi phát hành
python3 bl_cli.py qa

# 2. Đóng gói bản phát hành mới (tự động tạo 6 thư mục con 01..06 + manifest.json + trỏ symlink releases/latest)
python3 bl_cli.py release --version v6.1.0 --notes "Cập nhật thông số hoặc thêm biến thể mới"

# 3. Kiểm tra lịch sử các bản phát hành
python3 bl_cli.py list-releases
```

---

## Kịch Bản 2: So Sánh Sự Thay Đổi Giữa 2 Phiên Bản (`SHA-256 Release Diff`)

Để chứng minh với người dùng rằng một chỉnh sửa chỉ tác động đúng những file mong muốn và không làm hỏng các file khác giữa 2 phiên bản:

```bash
cd /Users/Shared/bl-creator/bl.marketing
python3 bl_cli.py diff-releases --v1 v5.0.0 --v2 v6.0.0
```
- Lệnh này đọc `releases/v5.0.0/manifest.json` và `releases/v6.0.0/manifest.json`, phân loại rõ:
  - **Unchanged Files:** Các file giữ nguyên 100% mã băm SHA-256.
  - **Added Files:** Các file mới được bổ sung ở phiên bản sau (ví dụ: bộ tách khuôn Ép Kim & UV ở `04_spot_separations/` và `05_vector_pdf/`).
  - **Modified Files:** Các file có thay đổi nội dung kèm mã SHA-256 trước và sau.

---

## Kịch Bản 3: Hot-Swap Một Thành Phần (`Logo` hoặc `Header`) Mà Không Làm Xô Lệch Bố Cục

Khi người dùng yêu cầu: *"Đổi logo của nhãn Mắm Tôm sang bản tối giản (hoặc bản Hoàng gia) nhưng giữ nguyên các cột thông tin khác"*:

```bash
cd /Users/Shared/bl-creator/bl.marketing

# Thay đổi độc lập slot logo sang minimal_sail_seal hoặc royal_monogram_ah
python3 bl_cli.py swap \
  --sku mam_tom_thuong_hang \
  --layout bottle_1000ml_254x94 \
  --slot logo \
  --variant minimal_sail_seal \
  --version v6.0.0
```
- Hệ thống tự động kiểm tra mã băm SHA-256 của 8 slot lân cận (`slot-left-tech`, `slot-left-nutri`, `slot-left-warn`, `slot-center-header`, `slot-center-badge`, `slot-right-guide`, `slot-right-barcode`, `slot-footer-slogan`) và xác nhận `0 byte drift`.

---

## Kịch Bản 4: Thêm Một Dòng Sản Phẩm (SKU) Mới Vào Hệ Thống

Khi người dùng yêu cầu thêm một sản phẩm mới (ví dụ: **Nước Mắm Cốt Tôm** hoặc **Mắm Chua Ba Làng**):

1. Mở `core/tokens/brands.json`, sao chép cấu trúc của `nuoc_mam_nhi_cot` sang khóa mới (ví dụ `"mam_chua_ba_lang"`).
2. Điền thông số màu sắc (`primary`, `secondary`, `gold_solid`, `surface_bg`) và `product_data` (lưu ý: `barcode_number` chỉ cần truyền 12 chữ số đầu như `"893850912304"`, `GS1BarcodeEngine` sẽ tự động tính chữ số kiểm tra thứ 13 theo chuẩn Modulo-10).
3. Chạy `python3 bl_cli.py qa` để kiểm tra độ tương phản WCAG AAA (`>= 7.0:1`), tự động co giãn chữ (`auto_fit_attr`) và vùng cấm UV.
4. Chạy `python3 bl_cli.py release --version v6.1.0 --notes "Thêm SKU Mắm Chua Ba Làng"` để tự động sinh đủ:
   - 3 quy cách nhãn (`254x94mm`, `120x94mm`, `120x30mm`) trong `01_labels/`
   - 1 bình bản nhà in (`284x124mm`) trong `02_prepress_proofs/`
   - 1 khuôn bế hộp quà (`274x194mm`) trong `03_box_dielines/`
   - 3 bản tách màu Ép Kim, Spot UV, Overprint trong `04_spot_separations/`
   - 1 file Vector PDF/X trong `05_vector_pdf/`

---

## Kịch Bản 5: Thêm Một Biến Thể Đồ Họa (`Component Variant`) Mới

Khi người dùng muốn thiết kế thêm một kiểu Logo hoặc khung Header mới:

1. Mở `core/components/registry.py`.
2. Thêm phương thức tĩnh mới vào `ComponentVariantLibrary` (ví dụ `logo_dong_son_drum(slot, tokens)`), đảm bảo trả về thẻ `<svg id="slot-center-art" data-component="CenterArtwork" x="{slot['x']}" y="{slot['y']}" width="{w:g}" height="{h:g}" viewBox="0 0 118 46" preserveAspectRatio="xMidYMid meet" overflow="hidden">...</svg>`.
3. Đăng ký tên biến thể vào `LOGO_VARIANTS` trong `core/generators/label_compiler.py`.
4. Chạy `python3 bl_cli.py qa` để đảm bảo Cổng 5 (`Aspect-Ratio Lock`) và Cổng 8 (`SHA-256 Isolation`) đạt 100%.
