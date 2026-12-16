# Cắt lát và phân tích theo thời gian — Cá nhân Trần Gia Huy (Mã nhóm: 3049)

Mọi ô recall ghi cả tỉ lệ và tử số / mẫu số (`a/b`), dùng cùng tập hộp nhãn cho v1 và v2 (`lab_match >= 0` theo giao thức BEV IoU ≥ 0,3, class-agnostic). Các lát có mẫu số < 30 được đánh dấu rõ là **ít mẫu**.

## 1. Bảng cắt lát tổng hợp (gộp 5 sequence)

| Nhóm lát | Lát | Định nghĩa | Recall v1 (a/b) | Recall v2 (a/b) | Δ (v2−v1) | Nhận xét |
| --- | --- | --- | --- | --- | ---: | --- |
| **Khoảng cách BEV** | Khoảng cách 0–10 m | `hypot(x, y) < 10` từ tâm hộp nhãn tới xe ego | 92,3% (492/533) | 91,2% (486/533) | −1,1 điểm % | Giảm nhẹ (−6 hộp); cả hai bản bỏ sót 41 hộp |
| Khoảng cách BEV | Khoảng cách 10–20 m | `10 ≤ hypot(x, y) < 20` | 89,2% (1044/1171) | 80,8% (946/1171) | **−8,4 điểm %** | **Suy giảm mạnh nhất theo khoảng cách** (−98 hộp; 40,0% tổng số hộp giảm recall) |
| Khoảng cách BEV | Khoảng cách 20–30 m | `20 ≤ hypot(x, y) < 30` | 84,8% (1077/1270) | 79,1% (1004/1270) | **−5,7 điểm %** | Giảm mạnh (−73 hộp) dù khoảng cách trung bình |
| Khoảng cách BEV | Khoảng cách 30–40 m | `30 ≤ hypot(x, y) < 40` | 83,2% (1157/1390) | 78,9% (1097/1390) | −4,3 điểm % | Giảm −60 hộp |
| Khoảng cách BEV | Khoảng cách 40–50 m | `40 ≤ hypot(x, y) < 50` | 83,1% (828/996) | 82,5% (822/996) | −0,6 điểm % | Gần như không đổi (−6 hộp) |
| Khoảng cách BEV | Khoảng cách ≥ 50 m | `hypot(x, y) ≥ 50` | 74,5% (1085/1456) | 74,4% (1083/1456) | −0,1 điểm % | Recall thấp ở cả hai bản (371 hộp cùng sót) nhưng không phải nguyên nhân tụt v2 |
| **Class nhãn** | Class 1 (ô tô con, trung vị 4,4×1,8×1,6 m) | `cls == 1` | 82,8% (3808/4597) | 82,4% (3787/4597) | −0,5 điểm % | Gần như ổn định (−21 hộp trên 4597 hộp) |
| Class nhãn | Class 2 (xe tải/van, trung vị 6,0×2,4×2,4 m) | `cls == 2` | 91,0% (202/222) | 91,0% (202/222) | 0,0 điểm % | Không đổi; không đúng tuyên bố "ổn định hơn ở xe lớn" (chỉ giữ nguyên) |
| Class nhãn | Class 3 (xe buýt/lớn, trung vị 12,0×2,9×3,2 m) | `cls == 3` | 80,6% (125/155) | 80,6% (125/155) | 0,0 điểm % | Không đổi ở v2; recall thấp ở `sequence_03` (59,1%, 26/44) ở cả hai bản |
| Class nhãn | Class 4 (xe 2 bánh, trung vị 2,3×0,8×1,4 m) | `cls == 4` | 83,9% (1107/1320) | 82,8% (1093/1320) | −1,1 điểm % | Giảm nhẹ (−14 hộp) |
| Class nhãn | **Class 5 (người đi bộ, trung vị 0,8×0,8×1,7 m)** | `cls == 5` | **84,5% (441/522)** | **44,3% (231/522)** | **−40,2 điểm %** | **Làm đảo lộn hoàn toàn kết luận**: riêng Class 5 chiếm **210/245 (85,7%)** tổng số hộp giảm từ v1 → v2! |
| **Số điểm LiDAR** | 0 điểm LiDAR trong hộp | `n_points == 0` (`src=label` trong `support.csv`) | 7,1% (46/649) | 6,9% (45/649) | −0,2 điểm % | Cực thấp ở cả hai bản (603 hộp cùng sót) → chủ yếu SNS / PRC / LBL |
| Số điểm LiDAR | < 8 điểm LiDAR trong hộp | `n_points < 8` (`src=label`) | **8,2% (73/888)** | **8,0% (71/888)** | −0,2 điểm % | 815/888 hộp (91,8%) bị cả v1 lẫn v2 bỏ sót; v2 chỉ giảm thêm 2 hộp |
| Số điểm LiDAR | 8–19 điểm LiDAR | `8 ≤ n_points < 20` | 93,8% (1010/1077) | 91,5% (985/1077) | −2,3 điểm % | Giảm −25 hộp |
| Số điểm LiDAR | 20–49 điểm LiDAR | `20 ≤ n_points < 50` | 91,5% (1353/1479) | 85,3% (1262/1479) | **−6,2 điểm %** | Giảm −91 hộp dù vật có nhiều điểm LiDAR rõ ràng |
| Số điểm LiDAR | 50–199 điểm LiDAR | `50 ≤ n_points < 200` | 95,3% (1545/1622) | 88,8% (1440/1622) | **−6,5 điểm %** | Giảm −105 hộp trên các vật có mật độ điểm rất dày |
| Số điểm LiDAR | ≥ 200 điểm LiDAR | `n_points ≥ 200` | 97,3% (1702/1750) | 96,0% (1680/1750) | −1,3 điểm % | Vẫn giảm −22 hộp dù ≥ 200 điểm |
| Số điểm LiDAR | **Class 5 & ≥ 20 điểm LiDAR** (lát chéo tự chọn) | `cls == 5` và `n_points ≥ 20` | **95,2% (300/315)** | **35,2% (111/315)** | **−60,0 điểm %** | **Bằng chứng khẳng định MDL**: người đi bộ rõ điểm LiDAR, v1 bắt tới 95,2% nhưng v2 tụt còn 35,2% (−189 hộp)! |
| Số điểm LiDAR | Class 1–4 & ≥ 8 điểm LiDAR (lát chéo tự chọn) | `cls ∈ {1..4}` và `n_points ≥ 8` | 94,6% (5177/5470) | 94,0% (5142/5470) | −0,6 điểm % | Gần như không đổi giữa hai bản |
| **Vị trí trong sequence** | Đầu sequence (frame 0–19) | `0 ≤ frame ≤ 19` | 88,0% (2427/2758) | 83,8% (2310/2758) | −4,2 điểm % | Giảm −117 hộp (mật độ Class 5 gần xe cao ở đầu seq 1, 2, 4) |
| Vị trí trong sequence | Giữa sequence (frame 20–39) | `20 ≤ frame ≤ 39` | 83,2% (1808/2174) | 79,2% (1722/2174) | −4,0 điểm % | Chứa đoạn lệch frame ở `sequence_03` (f22–f30) và vùng mù LiDAR ở `sequence_04` (f10–f24) |
| Vị trí trong sequence | Cuối sequence (frame 40–59) | `40 ≤ frame ≤ 59` | 76,9% (1448/1884) | 74,6% (1406/1884) | −2,2 điểm % | Recall thấp ở cả hai bản do vùng mù LiDAR ở cuối `sequence_01`, `03`, `05` |
| **Khoảng đứt dữ liệu** | Đúng mép khoảng đứt (`g−1, g`) | `frame ∈ {g−1, g}` với `ego.json[g] == null` | 93,2% (544/584) | 88,2% (515/584) | −5,0 điểm % | Recall cao hơn trung bình chung; chỉ 5/49 IDSW (v1) và 5/94 IDSW (v2) vượt qua khoảng đứt |
| Khoảng đứt dữ liệu | Gần khoảng đứt (±1 frame) | `|f − g| ≤ 1` hoặc `|f − (g−1)| ≤ 1` | 89,9% (968/1077) | 85,7% (923/1077) | −4,2 điểm % | Xu hướng giảm tương đương vùng xa khoảng đứt (−4,2 vs −3,5 điểm %) |
| Khoảng đứt dữ liệu | Xa khoảng đứt (> ±1 frame) | Ngoài vùng ±1 frame quanh khoảng đứt | 82,2% (4715/5739) | 78,7% (4515/5739) | −3,5 điểm % | 200/245 hộp tụt recall xảy ra xa khoảng đứt |
| **Lát phát hiện đặc biệt** | **Đoạn `sequence_03` f22–f30** (lát tự chọn) | 9 frame ngay sau khoảng đứt `f21` của `sequence_03` | **7,6% (9/118)** | **7,6% (9/118)** | **0,0 điểm %** | **Lỗi quy trình PRC (lệch +1 frame)**: nếu dịch `predictions` +1 frame thì số cặp khớp nhảy vọt từ **9/118 (7,6%) lên 109/118 (92,4%)**! |
| Lát phát hiện đặc biệt | **Trong vùng mù LiDAR 120°** (lát tự chọn) | 4 vùng mất cung góc 120° trong `bev_points.json` (chi tiết mục 2) | **13,1% (72/548)** | **13,1% (72/548)** | **0,0 điểm %** | **Lỗi cảm biến SNS**: cả v1 và v2 đều tụt xuống 13,1% so với 89,5%/85,6% ngoài vùng mù |
| Lát ít mẫu (tham khảo) | `sequence_02` Class 2 *(ít mẫu)* | `seq == sequence_02` & `cls == 2` | 100,0% (4/4) | 100,0% (4/4) | 0,0 điểm % | Mẫu số = 4 (< 30, **ít mẫu** — không dùng để khái quát) |
| Lát ít mẫu (tham khảo) | `sequence_04` Class 3 *(ít mẫu)* | `seq == sequence_04` & `cls == 3` | 71,4% (15/21) | 71,4% (15/21) | 0,0 điểm % | Mẫu số = 21 (< 30, **ít mẫu**) |

*(Ghi chú: trong toàn bộ 6816 hộp nhãn, có đúng 245 hộp bị tụt `v1✓ → v2✗` và **0 hộp** được v2 cải thiện `v1✗ → v2✓`.)*

## 2. Phân tích theo thời gian và khoảng đứt dữ liệu

Kiểm tra phân bố theo từng frame của 5 sequence kết hợp điểm LiDAR (`bev_points.json`) và danh sách khoảng đứt (`ego.json`):

1. **Vùng đứt dữ liệu (`ego.json` = `null`) không phải nguyên nhân gây suy giảm v2, trừ một lỗi lệch frame sau khoảng đứt `f21` của `sequence_03`**:
   - Các vị trí khoảng đứt: `sequence_01`: không có; `sequence_02`: `f28, f49, f52`; `sequence_03`: `f5 (Δt=13,5s), f21 (Δt=2,0s)`; `sequence_04`: `f4, f7`; `sequence_05`: `f3, f20 (Δt=13,5s), f26, f29, f36`.
   - Tại đúng mép các khoảng đứt (`g−1, g`), recall v1 đạt 93,2% (544/584) và v2 đạt 88,2% (515/584). Trong 94 sự kiện IDSW của v2, chỉ có **5 sự kiện** xảy ra khi track nhãn đi qua khoảng đứt (giống hệt v1: 5/49); toàn bộ **+45 IDSW tăng thêm ở v2 (89 vs 44)** đều xảy ra ở các đoạn **không** có khoảng đứt.
2. **Sự cố đồng loạt trên nhiều track ở `sequence_03` f22–f30 (`PRC` — lệch frame)**:
   - Ngay sau khoảng đứt `f21`, từ `f22` đến `f30` (9 frame liên tiếp), recall của **cả v1 lẫn v2** đồng loạt rơi tự do từ 96,2% (`f21`) xuống còn **0,0%–20,0%** (gộp 9/118 = 7,6%), đồng thời phát sinh bùng nổ episode `fp` (ví dụ `f22` có 67 episode đồng thời, `f23` có 52 episode).
   - Phép kiểm chứng dịch frame: khi khớp `labels[f]` với `predictions[f+1]` cho `f=22..30`, số cặp khớp tăng từ **9/118 (7,6%) lên 109/118 (92,4%)** (riêng `f24..f30` khớp 100%). Đây là lỗi lệch +1 frame giữa nhãn và dữ liệu/dự đoán (`PRC`), đồng thời giải thích vì sao Precision của `sequence_03` thấp bất thường ở cả hai bản (86,4% / 85,1%).
3. **Bốn đoạn mất cung góc LiDAR 120° kéo dài 13–15 frame (`SNS`) gây tụt recall đồng loạt ở cả v1 và v2**:
   - Kiểm tra histogram góc phương vị 12 cung 30° của `bev_points.json` cho thấy 4 vùng mất điểm LiDAR đột ngột (số điểm trong cung 120° rơi xuống 0–11 điểm trong khi các cung khác có 200–600 điểm):
     - `sequence_01`, **f40–f54** (15 frame): mất cung **+60° đến +180°**. Recall mỗi frame rơi xuống 57,7%–75,0% ở cả hai bản.
     - `sequence_03`, **f38–f50** (13 frame): mất cung **−180° đến −60°**. Recall rơi xuống 22,2%–62,5% ở cả hai bản.
     - `sequence_04`, **f10–f24** (15 frame): mất cung **0° đến +120°**. Recall rơi xuống 42,3%–65,1% ở cả hai bản.
     - `sequence_05`, **f38–f52** (15 frame): mất cung **+60° đến +180°**. Đặc biệt `f45–f48` có nhiều track đi vào cung này nên recall rơi xuống 37,5%–63,6% ở cả hai bản.
   - Tổng cộng 548 hộp nhãn nằm trong 4 vùng mù này có recall chỉ **13,1% (72/548)** ở **cả v1 lẫn v2** (Δ = 0,0 điểm %). Riêng `sequence_02` không có vùng mù LiDAR nào (nên có recall v1 cao nhất: 91,5%).

## 3. Lát nào suy giảm nhiều nhất từ v1 sang v2?

- **Lát thay đổi hoàn toàn kết luận chung là Class 5 (người đi bộ)**: Recall rơi từ **84,5% (441/522)** xuống **44,3% (231/522)** (**−40,2 điểm %**), chiếm **210/245 (85,7%)** tổng mức suy giảm recall toàn bộ 5 sequence. Nếu chỉ xét Class 5 có đủ điểm LiDAR (`≥ 20 điểm`), mức tụt còn nghiêm trọng hơn: từ **95,2% (300/315)** xuống **35,2% (111/315)** (**−60,0 điểm %**). Hiện tượng này xảy ra đều trên cả 5/5 sequence (từ −19,8 điểm % ở `sequence_05` đến −48,3 điểm % ở `sequence_01`).
- Kéo theo đó, lát khoảng cách **10–20 m (−8,4 điểm %)**, **20–30 m (−5,7 điểm %)** và lát **50–199 điểm LiDAR (−6,5 điểm %)**, **20–49 điểm (−6,2 điểm %)** giảm mạnh nhất — hoàn toàn trái ngược với giả thuyết "lỗi do vật xa hoặc thiếu điểm" hay "lỗi nhãn" của đội mô hình.
- Ngược lại, **Class 2 (0,0 điểm %)** và **Class 3 (0,0 điểm %)** không hề cải thiện hay thay đổi gì ở v2 — bác bỏ tuyên bố của đội mô hình rằng v2 "ổn định hơn ở xe lớn".

## 4. Lát nào có recall thấp ở cả hai bản (khả năng không phải do mô hình v2)?

1. **Hộp nhãn có `< 8 điểm LiDAR`**: v1 = **8,2% (73/888)**, v2 = **8,0% (71/888)** (trong đó `0 điểm`: 7,1% và 6,9%). Phần lớn nằm trong **4 vùng mù cảm biến 120° (`SNS`: 13,1%, 72/548 ở cả hai bản)** hoặc các vật ở rất xa/bị che khuất (`≥ 50 m`: 74,5% vs 74,4%) và một số nhãn trống không có điểm LiDAR (`LBL`).
2. **Đoạn `sequence_03` f22–f30**: v1 = **7,6% (9/118)**, v2 = **7,6% (9/118)** — lỗi lệch +1 frame do quy trình đồng bộ sau khoảng đứt (`PRC`), ảnh hưởng như nhau tới cả hai bản mô hình.
3. **Nửa cuối sequence (`f40–59`)**: recall thấp ở cả hai bản (76,9% vs 74,6%) do trùng với các đoạn mù LiDAR ở `sequence_01` (f40–54), `sequence_03` (f38–50) và `sequence_05` (f38–52).
