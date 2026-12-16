#!/usr/bin/env python3
"""CVAT Pre-Close Track Health & Pipeline QA Checker (Phần nâng cao · Day 28).

Chạy kiểm định tự động trước khi đóng job gán nhãn 3D trên gói dữ liệu đã giao:
  1. Phát hiện vùng mù cung góc LiDAR 120° (SNS) để tránh cảnh báo giả nhãn ảo.
  2. Kiểm tra lệch frame ±1 (PRC) ở từng sequence / ngay sau khoảng đứt ego=null.
  3. Phát hiện nhãn ảo 0 điểm ngoài vùng mù (delete_label), phình kích thước (set_size),
     lật hướng 180° ngược chiều chuyển động bù ego (set_yaw), sai class theo hình học
     (set_class), và track gộp/tách bất thường (split/merge).
  4. Tùy chọn xuất báo cáo JSON tổng hợp và đề xuất bảng fixes (chỉ dựa trên LiDAR & động học).

Cách chạy:
  python src/tinh-nang/track_health_qa.py
  python src/tinh-nang/track_health_qa.py --seq sequence_01
  python src/tinh-nang/track_health_qa.py --json
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evalkit import SEQS, load_seq
from evalkit.core import _track_rows, find_pack, match_boxes, wrap


def decode_bev_frame(bev_json: dict, frame: int) -> np.ndarray:
    raw = bev_json["frames"][frame]
    if not raw:
        return np.zeros((0, 2), float)
    sc = float(bev_json.get("scale_m", 0.1))
    return np.frombuffer(base64.b64decode(raw), dtype="<i2").astype(float).reshape(-1, 2) * sc


def detect_blind_wedges(bev_json: dict, n_frames: int, n_bins: int = 12, min_pts: int = 15, min_bins: int = 3):
    """Phát hiện các frame có >= min_bins cung 30° liên tiếp bị mù (< min_pts điểm BEV)."""
    wedges = {}
    edges = np.linspace(-180.0, 180.0, n_bins + 1)
    for f in range(n_frames):
        pts = decode_bev_frame(bev_json, f)
        if not len(pts):
            wedges[f] = set(range(n_bins))
            continue
        ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
        hist = np.histogram(ang, bins=edges)[0]
        sparse = {i for i, c in enumerate(hist) if c < min_pts}
        if len(sparse) >= min_bins:
            wedges[f] = sparse
    return wedges


def in_wedge(wedges: dict, f: int, x: float, y: float, n_bins: int = 12) -> bool:
    if f not in wedges:
        return False
    ang = math.degrees(math.atan2(y, x))
    b = int(min(n_bins - 1, max(0, math.floor((ang + 180.0) / (360.0 / n_bins)))))
    return b in wedges[f]


def audit_sequence(seq_name: str, pack: Path) -> dict:
    seq = load_seq(seq_name, pack=pack, v1=False)
    bev = json.loads((pack / seq_name / "bev_points.json").read_text(encoding="utf-8"))
    L, P = seq["labels"], seq["preds"]
    ltr = _track_rows(L)
    n_frames = seq["n_frames"]

    # 1. Sensor blind-wedge detection (SNS)
    wedges = detect_blind_wedges(bev, n_frames)

    # 2. Frame-shift detection (PRC): compare same-frame match vs ±1 shift
    shift_alerts = []
    for f in range(n_frames):
        li = np.flatnonzero(L["frame"] == f)
        if len(li) < 4:
            continue
        pi0 = np.flatnonzero(P["frame"] == f)
        m0 = len(match_boxes(L["box"][li], P["box"][pi0], 0.3))
        for sh in (-1, 1):
            if 0 <= f + sh < n_frames:
                pis = np.flatnonzero(P["frame"] == f + sh)
                ms = len(match_boxes(L["box"][li], P["box"][pis], 0.3))
                if ms >= m0 + 4 and ms >= int(0.6 * len(li)) and m0 <= int(0.3 * len(li)):
                    shift_alerts.append({"frame": f, "shift": sh, "same_match": m0, "shift_match": ms, "n_gt": int(len(li))})

    shift_frames = {a["frame"] for a in shift_alerts}

    # 3. Label health checks (pure LiDAR + kinematics, never copying v2 boxes)
    ghosts = []
    size_drifts = []
    yaw_flips = []
    cls_anomalies = []
    teleports = []

    for tid, rows in sorted(ltr.items()):
        frames = [int(L["frame"][r]) for r in rows]
        boxes = L["box"][rows]
        clss = L["cls"][rows]
        pts = [seq["support"].get(("label", f, tid), (0, 0.0))[0] for f in frames]
        dists = [float(math.hypot(b[0], b[1])) for b in boxes]

        # 3a. Ghost tracks: >=3 frames, all 0 LiDAR points, outside blind wedges & shift frames
        outside_wedge = all(not in_wedge(wedges, f, b[0], b[1]) for f, b in zip(frames, boxes))
        outside_shift = not any(f in shift_frames for f in frames)
        if len(rows) >= 3 and all(p == 0 for p in pts) and outside_wedge and outside_shift and min(dists) < 45.0:
            ghosts.append({
                "track": tid, "f0": frames[0], "f1": frames[-1], "n_frames": len(rows),
                "dist_med": round(float(np.median(dists)), 1),
                "suggested_fix": f"delete_label,{seq_name},{tid},{frames[0]},{frames[-1]},,"
            })

        # 3b. Size drift / inflation on vehicles (cls 1): simultaneous expansion >1.20x in >=2 dims & >1.32x max
        if len(rows) >= 3 and int(clss[0]) == 1 and len(set(clss.tolist())) == 1:
            for k in range(len(rows) - 1):
                ratios = [boxes[k + 1][d] / max(boxes[k][d], 1e-3) for d in (3, 4, 5)]
                if sum(r > 1.20 for r in ratios) >= 2 and max(ratios) > 1.30:
                    pre = boxes[: k + 1, 3:6].mean(axis=0)
                    size_drifts.append({
                        "track": tid, "jump_frame": frames[k + 1], "max_ratio": round(float(max(ratios)), 2),
                        "pre_lwh": [round(float(x), 2) for x in pre],
                        "suggested_fix": f"set_size,{seq_name},{tid},{pre[0]:.2f},{pre[1]:.2f},{pre[2]:.2f},"
                    })
                    break

        # 3c. Class vs geometry sanity (sedan-sized vehicle labeled as Class 2 truck)
        if len(rows) >= 3 and len(set(clss.tolist())) == 1 and int(clss[0]) == 2:
            med_l, med_w, med_h = np.median(boxes[:, 3]), np.median(boxes[:, 4]), np.median(boxes[:, 5])
            if med_l < 4.7 and med_h < 1.85 and np.median(pts) >= 20:
                cls_anomalies.append({
                    "track": tid, "cls": 2, "n_frames": len(rows),
                    "med_lwh": [round(float(med_l), 2), round(float(med_w), 2), round(float(med_h), 2)],
                    "pts_med": int(np.median(pts)),
                    "suggested_fix": f"set_class,{seq_name},{tid},1,,,"
                })

        # 3d. Kinematic 180-deg yaw flip (moving vehicle >4.5 m/s whose yaw opposes ego-comp motion >155 deg)
        if len(rows) >= 3 and int(clss[0]) == 1:
            flipped_frames = []
            for k in range(len(rows)):
                m_vec = None
                if k > 0 and frames[k] == frames[k - 1] + 1 and seq["ego"][frames[k]] is not None:
                    p_prev = seq["ego"][frames[k]] @ np.array([boxes[k - 1][0], boxes[k - 1][1], 1.0])
                    dv = np.array([boxes[k][0] - p_prev[0], boxes[k][1] - p_prev[1]])
                    if np.hypot(dv[0], dv[1]) > 4.5:
                        m_vec = dv
                elif k + 1 < len(rows) and frames[k + 1] == frames[k] + 1 and seq["ego"][frames[k + 1]] is not None:
                    p_prev = seq["ego"][frames[k + 1]] @ np.array([boxes[k][0], boxes[k][1], 1.0])
                    dv = np.array([boxes[k + 1][0] - p_prev[0], boxes[k + 1][1] - p_prev[1]])
                    if np.hypot(dv[0], dv[1]) > 4.5:
                        m_vec = dv
                if m_vec is not None:
                    m_yaw = math.atan2(m_vec[1], m_vec[0])
                    diff = abs(math.degrees(float(wrap(boxes[k][6] - m_yaw))))
                    if diff > 155.0 and pts[k] >= 15:
                        fixed_yaw = float(wrap(boxes[k][6] + math.pi))
                        flipped_frames.append((frames[k], round(diff, 1), round(fixed_yaw, 3)))
            if len(flipped_frames) >= 3:
                yaw_flips.append({"track": tid, "n_flipped": len(flipped_frames), "frames": flipped_frames})

        # 3e. Sudden lateral teleport / wrong merge (lateral jump > 8 m AND yaw flips > 120 deg in window)
        for k in range(len(rows) - 1):
            fa, fb = frames[k], frames[k + 1]
            if fb == fa + 1 and seq["ego"][fb] is not None:
                p_prev = seq["ego"][fb] @ np.array([boxes[k][0], boxes[k][1], 1.0])
                dx, dy = boxes[k + 1][0] - p_prev[0], boxes[k + 1][1] - p_prev[1]
                dist_jump = math.hypot(dx, dy)
                dyaw_next = abs(math.degrees(float(wrap(boxes[min(k + 2, len(rows) - 1)][6] - boxes[k][6]))))
                if abs(dx) > 10.0 and dist_jump > 12.0 and dyaw_next > 120.0:
                    teleports.append({
                        "track": tid, "split_frame": fb, "ego_jump_m": round(dist_jump, 1), "dyaw_deg": round(dyaw_next, 1),
                        "suggested_fix": f"split,{seq_name},{tid},{fb},,,"
                    })

    return {
        "seq": seq_name,
        "n_frames": n_frames,
        "n_boxes": int(len(L["id"])),
        "n_tracks": len(ltr),
        "blind_wedge_frames": sorted(wedges.keys()),
        "frame_shift_alerts": shift_alerts,
        "ghost_tracks": ghosts,
        "size_drifts": size_drifts,
        "cls_anomalies": cls_anomalies,
        "yaw_flips": yaw_flips,
        "teleports": teleports,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seq", default="all", help="sequence_01..sequence_05 hoặc all (mặc định)")
    ap.add_argument("--pack", help="đường dẫn student_pack/ (mặc định tự tìm)")
    ap.add_argument("--json", action="store_true", help="xuất kết quả dạng JSON")
    args = ap.parse_args()

    t0 = time.perf_counter()
    pack = find_pack(args.pack)
    seqs = SEQS if args.seq == "all" else [args.seq]
    results = [audit_sequence(s, pack) for s in seqs]
    elapsed = time.perf_counter() - t0

    if args.json:
        print(json.dumps({"elapsed_s": round(elapsed, 3), "results": results}, indent=2, ensure_ascii=False))
        return

    tot_boxes = sum(r["n_boxes"] for r in results)
    tot_wedges = sum(len(r["blind_wedge_frames"]) for r in results)
    tot_shifts = sum(len(r["frame_shift_alerts"]) for r in results)
    tot_ghosts = sum(len(r["ghost_tracks"]) for r in results)
    tot_sizes = sum(len(r["size_drifts"]) for r in results)
    tot_cls = sum(len(r["cls_anomalies"]) for r in results)
    tot_yaws = sum(len(r["yaw_flips"]) for r in results)
    tot_yaw_frames = sum(y["n_flipped"] for r in results for y in r["yaw_flips"])
    tot_splits = sum(len(r["teleports"]) for r in results)

    print(f"=== CVAT Track Health & Pipeline QA Report ({len(results)} sequence, {tot_boxes} hộp nhãn, {elapsed:.2f}s) ===")
    for r in results:
        wf = f"{r['blind_wedge_frames'][0]}..{r['blind_wedge_frames'][-1]} ({len(r['blind_wedge_frames'])}f)" if r["blind_wedge_frames"] else "không"
        sf = f"{r['frame_shift_alerts'][0]['frame']}..{r['frame_shift_alerts'][-1]['frame']} ({len(r['frame_shift_alerts'])}f, shift {r['frame_shift_alerts'][0]['shift']:+d})" if r["frame_shift_alerts"] else "không"
        print(f"\n[{r['seq']}] {r['n_tracks']} track / {r['n_boxes']} hộp | Vùng mù LiDAR 120°: {wf} | Lệch frame: {sf}")
        print(f"  - Nhãn ảo 0 điểm (ngoài vùng mù): {len(r['ghost_tracks'])} track -> {[g['track'] for g in r['ghost_tracks']]}")
        print(f"  - Phình kích thước (>1.32x):      {len(r['size_drifts'])} track -> {[d['track'] for d in r['size_drifts']]}")
        print(f"  - Sai class theo kích thước:      {len(r['cls_anomalies'])} track -> {[c['track'] for c in r['cls_anomalies']]}")
        print(f"  - Lật yaw 180° ngược chiều chạy:  {len(r['yaw_flips'])} track -> {[(y['track'], y['n_flipped']) for y in r['yaw_flips']]}")
        print(f"  - Nhảy ngang/gộp sai track:       {len(r['teleports'])} track -> {[(t['track'], 'f'+str(t['split_frame'])) for t in r['teleports']]}")

    print("\n--- TỔNG HỢP TOÀN BỘ ---")
    print(f"  Thời gian quét tự động : {elapsed:.2f} giây cho {tot_boxes} hộp nhãn (so với duyệt thủ công ~25–40 phút)")
    print(f"  Cảnh báo SNS (mù 120°) : {tot_wedges} frame (được tự động loại trừ khỏi bộ lọc nhãn ảo)")
    print(f"  Cảnh báo PRC (lệch f)  : {tot_shifts} frame")
    print(f"  Lỗi nhãn tự phát hiện  : {tot_ghosts} track ảo, {tot_sizes} phình kích thước, {tot_cls} sai class, {tot_yaws} track lật yaw ({tot_yaw_frames} frame), {tot_splits} track gộp sai")


if __name__ == "__main__":
    main()
