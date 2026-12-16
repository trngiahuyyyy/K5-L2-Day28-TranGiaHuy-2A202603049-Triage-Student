# Báo cáo cá nhân · Day 28

- **MSSV:** 2A202603049
- **Họ và tên:** Trần Gia Huy
- **Mã nhóm và vai trò:** Mã nhóm `3049` — Làm cá nhân (kiêm toàn bộ 5 vai trò P1 Trưởng đánh giá, P2 Trưởng phân loại, P3 Trưởng sửa nhãn, P4 Trưởng báo cáo, P5 Điều phối)

## Việc đã thực hiện

Thực hiện trọn vẹn các chặng T1–T6 và phần nâng cao trong repo cá nhân:

- **T1 (Khởi động & quản trị):** Kiểm tra gói dữ liệu (`python check_setup.py` báo `Sẵn sàng.`), thiết lập mã nhóm `3049` và phân công cá nhân tại [TEAM.md](../../TEAM.md).
- **T2 (Tái lập số liệu):** Chạy `evalkit` cho cả v1 và v2 cùng 5 phép thử độ nhạy giao thức (`--iou 0.5`, `--iou 0.1`, `--consecutive-idsw`, class-aware, macro average), hoàn thiện [ket-qua/metrics_repro.md](../../ket-qua/metrics_repro.md).
- **T3 (Cắt lát & phân tích thời gian):** Cắt lát đầy đủ theo khoảng cách, class 1–5, số điểm LiDAR, vị trí trong sequence, khoảng đứt dữ liệu và phân tích histogram góc phương vị LiDAR 120° cùng phép dịch frame tại [ket-qua/slices.md](../../ket-qua/slices.md).
- **T4 (Phân loại mẫu 40 episode):** Sinh mẫu cố định [ket-qua/sample40.json](../../ket-qua/sample40.json) bằng `python -m evalkit --sample 3049`, phân loại 40/40 episode kèm bằng chứng số đối chiếu đa nguồn (v1 vs v2, số điểm LiDAR, cụm BEV, khoảng đứt và vùng mù) tại [ket-qua/triage.json](../../ket-qua/triage.json) (`MDL 21`, `SNS 8`, `LBL 7`, `PRC 4`).
- **T5 (Sửa nhãn có bằng chứng):** Soạn và kiểm định 30/30 thao tác hợp lệ (0 lỗi) chỉ dựa trên bằng chứng LiDAR và động học ego tại [ket-qua/fixes.csv](../../ket-qua/fixes.csv), xử lý 128 hộp lỗi nhãn.
- **T6 (Báo cáo, trọng số VRU, quyết định & trình bày):** Viết báo cáo 1 trang [report/team/group_report.md](group_report.md), bảng quyết định [ket-qua/decision.md](../../ket-qua/decision.md), 6 slide [ket-qua/present.pdf](../../ket-qua/present.pdf) và phiếu [ket-qua/exit_ticket.md](../../ket-qua/exit_ticket.md).
- **Phần nâng cao (+10 điểm):** Đề xuất 6 tính năng CVAT gắn trực tiếp với bằng chứng lab tại [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) và xây dựng công cụ kiểm định tự động sức khỏe track & lỗi pipeline chạy thật trên dữ liệu đã giao tại [src/tinh-nang/track_health_qa.py](../../src/tinh-nang/track_health_qa.py).

## Kiểm chứng và điều đã học

- **Kết quả đã kiểm và cách kiểm:** Ban đầu chỉ nhìn chỉ số gộp (Recall v1 = 83,4% → v2 = 79,8%, giảm 3,6 điểm %) và thấy `sequence_03` có Precision thấp (86,4% / 85,1%) rất dễ kết luận nhầm do nhãn hoặc do toàn bộ mô hình suy yếu đều. Tôi tự kiểm bằng 3 phép đo độc lập: (1) cắt lát chéo `Class × số điểm LiDAR` cho thấy **210/245 hộp (85,7%)** tụt recall thuộc riêng Class 5 (với ≥ 20 điểm tụt từ 95,2% xuống 35,2%, −60,0 điểm %); (2) thử dịch chỉ số frame ±1 cho `sequence_03` chứng minh 9 frame sau khoảng đứt tăng khớp từ **7,6% (9/118) lên 92,4% (109/118)** (lỗi `PRC`); và (3) kiểm histogram 12 cung góc 30° trên đám mây BEV phát hiện 4 vùng mù LiDAR 120° có recall chỉ **13,1% (72/548)** ở cả hai bản (`SNS`).
- **Điều rút ra:** Một con số gộp duy nhất có thể che giấu hoàn toàn sự cố an toàn nghiêm trọng (người đi bộ tụt 40,2 điểm %, recall trọng số VRU tụt 7,4 điểm %) và trộn lẫn 4 nguyên nhân gốc khác nhau (MDL, SNS, LBL, PRC). Phân tích theo **episode** kết hợp đối chiếu v1–v2 và bằng chứng LiDAR trực tiếp giúp phân định đúng trách nhiệm từng đội (mô hình, dữ liệu, cảm biến, gán nhãn) thay vì đổ lỗi cảm tính.
