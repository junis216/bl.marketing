# Bảng Ánh Xạ 5 Skills Sang Kiến Trúc `core/` & `releases/<version>/` (`SKILLS_ROUTING_MATRIX.md`)

Tài liệu này giúp AI Agent kết nối chính xác **5 Skills đã lưu trong hệ thống** với các module đơn nhiệm trong `core/` và quy trình xuất bản theo phiên bản trong `releases/<version>/`.

| STT | Tên Skill Hệ Thống | Module Đảm Nhiệm Trong `core/` | Thư Mục Đích Trong `releases/<version>/` | Lệnh CLI Chuẩn (`bl_cli.py`) |
| :--- | :--- | :--- | :--- | :--- |
| **1** | `hybrid-packaging-studio` | `core/generators/hybrid_pipeline.py`<br>`core/prompts/art_prompts_library.md`<br>`core/templates/*.svg` | `01_labels/` | `python3 core/generators/hybrid_pipeline.py update --svg core/templates/mam_tom_254x94.svg ...` |
| **2** | `modular-brand-packaging-system` | `core/tokens/brands.json`<br>`core/tokens/layouts.json`<br>`core/components/registry.py`<br>`core/generators/label_compiler.py` | `01_labels/` | `python3 bl_cli.py swap --sku mam_tom_thuong_hang --slot logo --variant minimal_sail_seal` |
| **3** | `packaging-dieline-imposition-studio` | `core/generators/gs1_barcode.py`<br>`core/generators/prepress_separations.py`<br>`core/generators/label_compiler.py` | `02_prepress_proofs/`<br>`03_box_dielines/`<br>`04_spot_separations/`<br>`05_vector_pdf/` | `python3 bl_cli.py release --version v6.0.0` |
| **4** | `packaging-qa-prepress-inspector` | `core/qa/inspector_9gate.py` | `06_qa_reports/qa_9gate_report.json`<br>`manifest.json` | `python3 bl_cli.py qa`<br>`python3 bl_cli.py diff-releases --v1 v5.0.0 --v2 v6.0.0` |
| **5** | `vector-packaging-designer` | `core/components/registry.py`<br>`core/templates/*.svg` | `01_labels/`<br>`04_spot_separations/` | `python3 bl_cli.py status` |
