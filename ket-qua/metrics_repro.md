# Tái lập số liệu — Cá nhân Trần Gia Huy (Mã nhóm: 3049)

Lệnh đã chạy (dán nguyên văn):

```
python -m evalkit --metrics all --v1
python -m evalkit --metrics all
```

Các lệnh kiểm tra độ nhạy giao thức đã chạy thêm:

```
python -m evalkit --metrics all --v1 --iou 0.5
python -m evalkit --metrics all --iou 0.5
python -m evalkit --metrics all --v1 --iou 0.1
python -m evalkit --metrics all --iou 0.1
python -m evalkit --metrics all --v1 --consecutive-idsw
python -m evalkit --metrics all --consecutive-idsw
```

## Gộp 5 sequence

| Chỉ số | Bản | Đội mô hình công bố | Nhóm đo | Chênh lệch | Tử số / mẫu số | Giải thích chênh lệch |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Recall | v1 | 83,4% (0,8338) | 83,4% (83,38%) | 0,0 điểm % | 5683 / 6816 | Khớp hoàn toàn với `model_report.json` |
| Recall | v2 | 79,8% (0,7978) | 79,8% (79,78%) | 0,0 điểm % | 5438 / 6816 | Khớp hoàn toàn (v2 − v1 = −3,59 điểm %, làm tròn −3,6 điểm %) |
| Precision | v1 | 96,8% (0,9683) | 96,8% (96,83%) | 0,0 điểm % | 5683 / 5869 | Khớp hoàn toàn với `model_report.json` |
| Precision | v2 | 95,9% (0,9586) | 95,9% (95,86%) | 0,0 điểm % | 5438 / 5673 | Khớp hoàn toàn (v2 − v1 = −0,97 điểm %, làm tròn −1,0 điểm %) |
| IDSW | v1 | 49 | 49 | 0 | 49 sự kiện (đếm mọi lần đổi pred ID giữa hai lần khớp bất kỳ trên cùng track nhãn) | Khớp hoàn toàn (nếu bật `--consecutive-idsw` chỉ còn 27) |
| IDSW | v2 | 94 | 94 | 0 | 94 sự kiện (đếm mọi lần đổi pred ID giữa hai lần khớp bất kỳ trên cùng track nhãn) | Khớp hoàn toàn (tăng +45 sự kiện; bật `--consecutive-idsw` còn 51) |
| Frag | v1 | 207 | 207 | 0 | 207 sự kiện (cộng `(số đoạn khớp liên tiếp − 1)` trên mọi track nhãn có ≥ 1 lần khớp) | Khớp hoàn toàn |
| Frag | v2 | 225 | 225 | 0 | 225 sự kiện (cộng `(số đoạn khớp liên tiếp − 1)` trên mọi track nhãn có ≥ 1 lần khớp) | Khớp hoàn toàn (tăng +18 sự kiện) |

Recall = TP / số hộp nhãn. Precision = TP / số hộp dự đoán. IDSW và Frag là số đếm sự kiện theo đúng định nghĩa của `evalkit/core.py`.

## Theo sequence (v1)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall | Precision | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sequence_01 | 1662 | 1450 | 1431 | 86,1% (1431/1662) | 98,7% (1431/1450) | 18 | 57 |
| sequence_02 | 1079 | 987 | 987 | 91,5% (987/1079) | 100,0% (987/987) | 0 | 26 |
| sequence_03 | 1155 | 1006 | 869 | 75,2% (869/1155) | 86,4% (869/1006) | 12 | 33 |
| sequence_04 | 1422 | 1125 | 1110 | 78,1% (1110/1422) | 98,7% (1110/1125) | 10 | 50 |
| sequence_05 | 1498 | 1301 | 1286 | 85,8% (1286/1498) | 98,8% (1286/1301) | 9 | 41 |
| **Gộp (pooled)** | **6816** | **5869** | **5683** | **83,4% (5683/6816)** | **96,8% (5683/5869)** | **49** | **207** |

## Theo sequence (v2)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall | Precision | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sequence_01 | 1662 | 1378 | 1350 | 81,2% (1350/1662) | 98,0% (1350/1378) | 25 | 62 |
| sequence_02 | 1079 | 941 | 931 | 86,3% (931/1079) | 98,9% (931/941) | 11 | 32 |
| sequence_03 | 1155 | 969 | 825 | 71,4% (825/1155) | 85,1% (825/969) | 22 | 34 |
| sequence_04 | 1422 | 1099 | 1071 | 75,3% (1071/1422) | 97,5% (1071/1099) | 20 | 54 |
| sequence_05 | 1498 | 1286 | 1261 | 84,2% (1261/1498) | 98,1% (1261/1286) | 16 | 43 |
| **Gộp (pooled)** | **6816** | **5673** | **5438** | **79,8% (5438/6816)** | **95,9% (5438/5673)** | **94** | **225** |

## Kiểm tra độ nhạy giao thức (thay đổi từng yếu tố)

| Phép thử giao thức | Recall v1 | Recall v2 | Δ Recall (v2−v1) | Prec v1 | Prec v2 | IDSW v1 → v2 | Frag v1 → v2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mặc định (BEV IoU ≥ 0,3, class-agnostic, pooled) | 83,4% (5683/6816) | 79,8% (5438/6816) | −3,6 điểm % | 96,8% | 95,9% | 49 → 94 (+45) | 207 → 225 (+18) |
| Đổi `--iou 0.5` | 82,1% (5598/6816) | 78,6% (5359/6816) | −3,5 điểm % | 95,4% | 94,5% | 48 → 92 (+44) | 221 → 233 (+12) |
| Đổi `--iou 0.1` | 83,7% (5704/6816) | 80,1% (5459/6816) | −3,6 điểm % | 97,2% | 96,2% | 51 → 96 (+45) | 204 → 222 (+18) |
| Bật `--consecutive-idsw` | 83,4% (5683/6816) | 79,8% (5438/6816) | −3,6 điểm % | 96,8% | 95,9% | 27 → 51 (+24) | 207 → 225 (+18) |
| Khớp có xét class (class-aware, IoU ≥ 0,3) | 83,1% (5665/6816) | 78,9% (5380/6816) | −4,2 điểm % | 96,5% | 94,8% | 29 → 78 (+49) | 207 → 223 (+16) |
| Trung bình cộng 5 sequence (macro average) | 83,3% | 79,7% | −3,7 điểm % | — | — | — | — |

## Giao thức đã kiểm

- **Ngưỡng IoU**: BEV IoU ≥ 0,3 (bỏ qua trục `z` và chiều cao `h`). Khi thay đổi ngưỡng sang `0,5` hoặc `0,1`, mức suy giảm recall của v2 gần như không đổi (−3,5 đến −3,6 điểm %) và IDSW vẫn tăng thêm +44 đến +45 sự kiện; do đó xu hướng suy giảm của v2 **không nhạy với ngưỡng IoU**.
- **Cách khớp**: Khớp tham lam (greedy) theo BEV IoU giảm dần trong từng frame (hòa thì ưu tiên theo chỉ số dòng nhãn rồi dự đoán).
- **Có xét class không**: **Không** (class-agnostic). Khi thử chuyển sang khớp có xét class (class-aware), chênh lệch recall còn nới rộng từ −3,6 lên **−4,2 điểm %** (v1 giảm 18 TP, v2 giảm 58 TP do v2 nhầm class nhiều hơn v1: 58 hộp so với 18 hộp ở các cặp khớp).
- **Cách gộp sequence**: Cộng toàn bộ tử số và mẫu số của 5 sequence rồi mới chia (micro/pooled average). Nếu tính macro average trên 5 sequence thì kết quả gần tương đương (83,34% → 79,69%, giảm 3,66 điểm %).
- **Chênh lệch với số công bố**: Không có chênh lệch nào giữa số nhóm đo và `model_report.json` (khớp 100% ở cả 5 sequence lẫn số gộp cho cả v1 và v2). Đáng chú ý:
  1. Cả 5/5 sequence đều giảm recall từ v1 sang v2 (mạnh nhất ở `sequence_02`: −5,2 điểm % và `sequence_01`: −4,9 điểm %), và 5/5 sequence đều tăng IDSW (đặc biệt `sequence_02` tăng từ 0 lên 11).
  2. `sequence_03` có Precision bất thường thấp ở cả hai bản (86,4% ở v1 và 85,1% ở v2, trong khi 4 sequence còn lại đều ≥ 97,5%) — dấu hiệu rõ ràng có lỗi không phụ thuộc phiên bản mô hình, cần cắt lát ở T3.
  3. Khi bật `--consecutive-idsw`, IDSW giảm gần một nửa ở cả hai bản (49 → 27 ở v1; 94 → 51 ở v2), cho thấy ~45% IDSW xảy ra sau các đoạn mất khớp không liên tiếp, nhưng ngay cả IDSW trên frame liền kề ở v2 vẫn tăng gần gấp đôi (+24 sự kiện, +88,9%).
