# Báo cáo gửi đội mô hình — Cá nhân Trần Gia Huy (Mã nhóm: 3049)

*(Báo cáo một trang, chỉ dùng số liệu tổng hợp, tuân thủ quy định bảo mật dữ liệu VinFast.)*

## Kết luận ngắn (2 câu)

Tuyên bố của đội mô hình rằng suy giảm ở v2 do nhãn dữ liệu và v2 "ổn định hơn ở xe lớn" là **không đúng với bằng chứng định lượng**: recall gộp giảm 3,6 điểm % (và giảm tới **7,4 điểm %** theo trọng số an toàn VRU) chủ yếu do mô hình v2 tụt mạnh trên người đi bộ Class 5 (−40,2 điểm %, chiếm 85,7% tổng số hộp mất recall), tăng gấp đôi IDSW (49 → 94) và co chiều dài xe lớn Class 3 theo hệ số 0,62×. Nhóm quyết định **Rework** bản v2 (không phát hành), đồng thời **Rework** quy trình đồng bộ `sequence_03` (lệch +1 frame) và làm sạch các lỗi nhãn cục bộ ở `sequence_01`, `04`, `05`.

## Suy giảm recall và phân loại nguyên nhân

Recall gộp v1 = **83,4% (5683/6816)**, v2 = **79,8% (5438/6816)**. Chênh lệch = **−3,6 điểm %** (−3,59 điểm %, tương ứng −245 hộp TP; không có hộp nào `v1✗ → v2✓`). Precision giảm từ 96,8% (5683/5869) xuống 95,9% (5438/5673); IDSW tăng từ **49 lên 94 (+45)**; Frag tăng từ **207 lên 225 (+18)**.

| Nguyên nhân | Số episode trong mẫu v2 | Mẫu số phân loại | Tỉ lệ trong mẫu | Biểu hiện chính |
| --- | ---: | ---: | ---: | --- |
| **MDL** | **21** | 40 | 52,5% | Bỏ sót Class 5 đủ điểm, tráo ID ở tracker v2, co chiều dài Class 3 (0,62×), FP ảo 0 điểm, lật yaw 180° |
| **SNS** | **8** | 40 | 20,0% | 4 đoạn mất cung góc LiDAR 120° kéo dài 13–15 frame (0 điểm) và vật xa < 8 điểm |
| **LBL** | **7** | 40 | 17,5% | Phình kích thước hộp (~1,35×), tráo/gộp sai ID nhãn, hộp nhãn trùng lặp sai class |
| **PRC** | **4** | 40 | 10,0% | Lệch +1 frame ở `sequence_03` (9 frame sau khoảng đứt) và mất liên tục qua khoảng đứt 13,5 s |

**Giới hạn khi quy phần chênh lệch recall từ mẫu 40 episode:** Mẫu `sample40` lấy trên tập lỗi **v2** và ưu tiên tối đa 24 episode loại cấu trúc (`id/cls/yaw/size`) trước `miss/fp` dài ≥ 3 frame, nên tỉ lệ trong mẫu 40 **không** tương đương trực tiếp phần trăm suy giảm recall từ v1 → v2. Để quy phần chênh lệch recall v1 → v2, nhóm đối chiếu trực tiếp **từng cặp (hộp nhãn, frame)** giống nhau giữa v1 và v2 trên toàn bộ 6816 hộp: (1) **210/245 hộp (85,7%)** suy giảm nằm ở Class 5 (nhất là lát `≥ 20 điểm LiDAR`: 95,2% → 35,2%, −60,0 điểm %); (2) **243/245 hộp (99,2%)** có ≥ 8 điểm LiDAR; (3) các lát `SNS` (vùng mù 120°: 13,1% vs 13,1%) và `PRC` (`sequence_03` đoạn lệch frame: 7,6% vs 7,6%) cho recall **giống hệt nhau** ở v1 và v2 (Δ = 0,0 điểm %). Giả định còn lại: việc đo trên nhãn chưa sửa hoàn toàn có thể còn sai số nhỏ ở các hộp trùng lặp hoặc chưa kiểm hết toàn bộ 1009 episode.

## Căn cứ sửa nhãn (`ket-qua/fixes.csv`, 30/30 thao tác hợp lệ)

Mọi thao tác sửa nhãn đều dựa trên điểm LiDAR (`support.csv`, bề rộng cụm BEV) và động học bù chuyển động ego — **không** sao chép dự đoán v2:

- **Thao tác #1–#8 (`delete_label`, 8 track, 40 hộp):** Xóa 8 track nhãn ảo (2 ở seq 01, 3 ở seq 04, 3 ở seq 05) có đúng **0 điểm LiDAR** suốt cả 5 frame ở khoảng cách 12–43 m và nằm hoàn toàn ngoài các vùng mù 120°.
- **Thao tác #9–#14 (`set_size`, 6 track, 36 hộp):** Khôi phục kích thước 6 xe con bị phình đột ngột ~1,35× (2 ở seq 01, 2 ở seq 04, 2 ở seq 05) về đúng kích thước khung trước khi phình và khớp bề rộng cụm điểm BEV (3,7–4,5 × 1,5–1,9 m).
- **Thao tác #15–#17 (`set_class`, 3 track, 19 hộp):** Sửa 3 xe con kích thước chuẩn (~4,3×1,7×1,5 m, 133–1343 điểm) bị gán nhầm class 2 sang class 1 (2 ở seq 01, 1 ở seq 05).
- **Thao tác #18–#19 (`merge` 1, `split` 1):** Gộp 2 đoạn nhãn của cùng một xe chạy trơn (seq 01) và tách 1 track gộp nhầm 2 xe chạy ngược chiều lệch làn 14 m và lật hướng 173° (seq 04).
- **Thao tác #20–#30 (`set_yaw`, 11 frame trên 3 track ở seq 04–05):** Xoay lại đúng 180° (`wrap(yaw + π)`) các frame bị lật ngược hướng chuyển động đã bù ego.
- **Phần chưa sửa do giới hạn 30 thao tác / loại thao tác:** Còn 11 frame lật yaw 180° ở seq 01 và seq 05, một số cặp tráo ID nhãn cục bộ và hộp trùng lặp; lỗi lệch +1 frame ở `sequence_03` (9 frame) không sửa được bằng thao tác từng track → kiến nghị xử lý ở pipeline. *(Điểm chất lượng nhãn khôi phục sẽ cập nhật sau khi coach chấm `fixes-d28`.)*

## Phát hiện và khuyến nghị ưu tiên

| # | Nguyên nhân gốc | Bằng chứng (số tổng hợp) | Khuyến nghị | Ưu tiên |
| --- | --- | --- | --- | --- |
| 1 | **MDL** (tụt Class 5 & tracker v2) | Class 5 recall tụt 84,5% → 44,3% (441/522 → 231/522, −40,2 điểm %; với ≥ 20 điểm tụt −60,0 điểm %); IDSW tăng 49 → 94 (+45; 89/94 không qua khoảng đứt); 5/5 seq cùng tụt | Rà lại loss/ngưỡng điểm & tăng cường dữ liệu Class 5; sửa thuật toán liên kết dữ liệu tracker v2 trước khi phát hành | **P0 (Khẩn cấp)** |
| 2 | **MDL** (co chiều dài Class 3 & FP ảo) | 5/5 episode `size` của Class 3 trong mẫu bị v2 co chiều dài đúng hệ số 0,62× (v1 khớp 100%); 3/3 `fp` mẫu v2 có 0 điểm LiDAR (score 0,34–0,50, không có ở v1) | Kiểm tra hậu xử lý/hồi quy `l` của Class 3 (bác bỏ tuyên bố "ổn định hơn ở xe lớn"); lọc FP vùng 0 điểm LiDAR | **P0 (Khẩn cấp)** |
| 3 | **PRC** (lệch +1 frame `sequence_03`) | 9 frame sau khoảng đứt ở `sequence_03` có recall chỉ 7,6% (9/118) ở cả v1 & v2; dịch dự đoán +1 frame khôi phục lên **92,4% (109/118)**; kéo Precision seq 03 xuống ~85% | Đồng bộ lại timestamp/chỉ số frame sau khoảng đứt trong pipeline xuất dữ liệu `sequence_03` rồi đánh giá lại | **P1 (Cao)** |
| 4 | **SNS** (mất cung LiDAR 120°) | 4 đoạn dài 13–15 frame ở seq 01, 03, 04, 05 mất cung góc 120°; recall trong vùng mù chỉ 13,1% (72/548) ở cả hai bản; lát `< 8 điểm` chỉ đạt 8,2% / 8,0% | Kiểm tra phần cứng/driver LiDAR gây rớt gói theo góc phương vị; tách lát `< 8 điểm` khỏi báo cáo chất lượng mô hình | **P1 (Cao)** |
| 5 | **LBL** (nhãn ảo, phình hộp, lật yaw, sai class) | 7/40 episode mẫu là LBL; 30 thao tác `fixes.csv` xử lý 128 hộp lỗi nhãn (8 track ảo, 6 track phình, 3 track sai class, 2 lỗi ID, 11 frame lật hướng) | Áp quy trình QC khóa kích thước theo track, cảnh báo 0 điểm LiDAR ngoài vùng mù và kiểm hướng theo vận tốc trong CVAT | **P2 (Trung bình)** |

## Recall có trọng số theo class

**Lý do chọn trọng số:** Người đi bộ (Class 5) và xe 2 bánh (Class 4) là nhóm đối tượng dễ bị tổn thương (VRU), rủi ro an toàn khi bỏ sót cao nhất; các phương tiện 4 bánh trở lên (Class 1–3) dùng trọng số nền. Áp cùng bộ trọng số **Class 5 = 3; Class 4 = 2; Class 1, 2, 3 = 1** cho cả v1 và v2 trên cùng giao thức BEV IoU ≥ 0,3:

| Phiên bản | Tổng trọng số hộp nhãn đã khớp | Tổng trọng số mọi hộp nhãn | Recall có trọng số | Recall thường | IDSW (báo riêng) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **v1** | 7672 | 9180 | **83,6%** (83,57%) | 83,4% (5683/6816) | 49 |
| **v2** | 6993 | 9180 | **76,2%** (76,18%) | 79,8% (5438/6816) | 94 |
| **v2 − v1** | **−679** | — | **−7,4 điểm %** | −3,6 điểm % | **+45 (+91,8%)** |

*(Kiểm chứng nhạy trọng số: ngay cả khi dùng bộ nhẹ hơn Class 4–5 = 2, Class 1–3 = 1, recall có trọng số vẫn tụt −5,4 điểm % từ 83,5% [7231/8658] xuống 78,1% [6762/8658].)* Khi phản ánh đúng mức độ nghiêm trọng an toàn của người đi bộ, mức suy giảm của v2 **tăng hơn gấp đôi** (−7,4 điểm % so với −3,6 điểm %), đồng thời IDSW tăng thêm +45 lần đổi ID.

## Quyết định: **Rework** mô hình v2 (không Release) — điều kiện:

Chỉ xem xét phát hành v2 khi: (1) recall Class 5 đạt ≥ 84,5% (≥ 90% trên lát `≥ 20 điểm`), (2) loại bỏ lỗi co chiều dài 0,62× ở Class 3 và FP 0 điểm, (3) IDSW giảm về ≤ 49, và (4) chấm lại trên dữ liệu đã sửa lỗi lệch +1 frame `sequence_03` và nhãn đã làm sạch. Chi tiết trong `ket-qua/decision.md`.
