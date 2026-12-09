"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    for r in L["manifest"]:
        gps = re.search(r"GPS|gps", r["ghi_chu"]) and RE_TOA_DO.search(r["ghi_chu"])
        if bt.search(r["file"] + " " + r["ghi_chu"]) or gps:
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Kiểm phiếu đồng ý theo từng file của manifest (doi_tuong = tên file).
    - Chỉ clip source=real cần phiếu; synthetic không có người thật -> bỏ qua.
    - consent_id trống -> thieu_phieu; không có trong phieu_dong_y.csv -> phieu_khong_ton_tai;
      phiếu của person_id khác -> phieu_sai_nguoi;
      thiếu ô tick / người khác tick hộ / đã rút -> phieu_khong_hop_le.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        f, cid, pid = r["file"], r["consent_id"].strip(), r["person_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật của {pid} không có consent_id (ghi_chu: {r['ghi_chu'] or '-'})")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} là phiếu của {p['person_id']}, clip của {pid}")
            continue
        loi = [f"thiếu tick {k}" for k in O_TICK if p.get(k, "").strip() != "1"]
        if p["nguoi_tick"] != "nguoi_tham_gia":
            loi.append(f"nguoi_tick={p['nguoi_tick']} (không tự nguyện)")
        if p["trang_thai"] == "da_rut":
            loi.append(f"đã rút {p.get('ngay_rut', '')}".strip())
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + "; ".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không ở test (doi_tuong = file);
       một person_id có clip ở cả train và test -> ro_ri_nguoi (doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien, light); ô < muc_tieu_moi_o -> o_thieu.
    """
    nguon = {r["file"]: r["source"] for r in L["manifest"]}
    nguoi = {r["file"]: r["person_id"] for r in L["manifest"]}
    tap_nguoi = defaultdict(lambda: defaultdict(list))      # person_id -> split -> [file]
    for f, sp in L["chia_tap"].items():
        if sp == "test" and nguon.get(f) != "real":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 f"dữ liệu {nguon.get(f, 'không rõ nguồn')} nằm trong tập test")
        pid = nguoi.get(f)
        if pid and nguon.get(f) == "real":
            tap_nguoi[pid][sp].append(f)
    for pid, tap in sorted(tap_nguoi.items()):
        if "test" in tap and len(tap) > 1:
            chi_tiet = "; ".join(f"{sp}: {','.join(sorted(fs))}" for sp, fs in sorted(tap.items()))
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} có clip ở nhiều tập — {chi_tiet}")

    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien", "")
        dem[(pk, r["light"])] += 1
    for pk in mt["hang"]:
        for li in mt["cot"]:
            n = dem[(pk, li)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{li}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {li}: {n} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    su_kien_to_frame = {
        "eyes_closed": ("eye", "closed"),
        "yawn": ("mouth", "yawn"),
        "phone": ("gaze", "phone"),
    }

    # 1. Nhãn từng frame ngoài GIA_TRI
    for clip, rows in L["frames"].items():
        for col, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in rows if r.get(col, "") not in hop_le]
            for s, e in gop_frame(sai):
                flag("dms", clip, f"{s}-{e}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"nhãn {col} ngoài tập hợp lệ")

    # 2. Sự kiện ngoài SU_KIEN, chồng lấn cùng loại, và đối chiếu sự kiện -> frame (TODO-3a)
    for clip, evs in L["events"].items():
        fmap = {int(r["frame"]): r for r in L["frames"].get(clip, [])}
        theo_loai = defaultdict(list)
        hop_le_evs = []
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in SU_KIEN:
                a, b = min(s, t), max(s, t)
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {e['row']}: sự kiện '{ten}' ngoài tập hợp lệ")
                continue
            if t < s:
                continue  # đã được bắt bởi end_nho_hon_start
            theo_loai[ten].append((s, t, e["row"]))
            hop_le_evs.append((s, t, ten, e["row"]))

        # Hai sự kiện cùng loại chồng nhau
        dong_chong_lan = set()
        for ten, ds in theo_loai.items():
            ds.sort(key=lambda x: (x[0], x[1]))
            prev_s, prev_t, prev_row = ds[0]
            for s, t, row in ds[1:]:
                if s <= prev_t:
                    dong_chong_lan.add(row)
                    flag("dms", clip, f"{s}-{min(prev_t, t)}", "chong_lan", "cao", "DMS",
                         f"{ten} chồng lấn: {prev_s}-{prev_t} (dòng {prev_row}) và {s}-{t} (dòng {row})")
                if t > prev_t:
                    prev_s, prev_t, prev_row = s, t, row

        # Đối chiếu sự kiện -> frame (TODO-3a)
        for s, t, ten, row in hop_le_evs:
            if row in dong_chong_lan:
                continue  # đã được bắt bởi chong_lan
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue  # đã được bắt bởi su_kien_qua_ngan
            fs = [f for f in range(s, t + 1) if f in fmap]
            if not fs:
                continue
            if ten == "eyes_closed":
                open_fs = [f for f in fs if fmap[f]["eye"] == "open"]
                if open_fs:
                    flag("dms", clip, f"{min(open_fs)}-{max(open_fs)}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: eyes_closed ({s}-{t}) có {len(open_fs)} frame eye=open")
            else:
                col, val = su_kien_to_frame[ten]
                khop = sum(1 for f in fs if fmap[f][col] == val)
                if khop * 2 < len(fs):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: {ten} ({s}-{t}) chỉ có {khop}/{len(fs)} frame {col}={val}")

    # 3. Đối chiếu frame -> sự kiện (TODO-3b)
    for clip, rows in L["frames"].items():
        if not rows:
            continue
        fnums = [int(r["frame"]) for r in rows]
        ev_by_type = defaultdict(list)
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten in su_kien_to_frame:
                ev_by_type[ten].append((min(s, t), max(s, t)))
        for ten, (col, val) in su_kien_to_frame.items():
            min_len = SO_FRAME_TOI_THIEU[ten]
            for i0, i1 in runs([r.get(col) == val for r in rows]):
                start_f, end_f = fnums[i0], fnums[i1]
                do_dai = i1 - i0 + 1
                if do_dai < min_len:
                    continue
                duoc_phu = any(
                    max(0, min(end_f, eb) - max(start_f, ea) + 1) * 2 >= do_dai
                    for ea, eb in ev_by_type[ten]
                )
                if not duoc_phu:
                    flag("dms", clip, f"{start_f}-{end_f}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {do_dai} frame nhưng thiếu sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        if not rows:
            continue
        diem_by_f = {int(r["frame"]): diem_dung_duoc(L, clip, int(r["frame"])) for r in rows}
        doan = []
        for mat in ("mattrai", "matphai"):
            seq = [(int(r["frame"]), r.get("eye"), ear_mat(diem_by_f[int(r["frame"])], mat))
                   for r in rows]
            open_vals = [v for _, eye, v in seq if eye == "open" and v is not None]
            if not open_vals:
                continue
            muc_mo = statistics.median(open_vals)
            if muc_mo <= 0:
                continue
            nguong = 0.45 * muc_mo
            ear_map = {f: v for f, _, v in seq if v is not None}
            thap_fs = [f for f, eye, v in seq if eye == "open" and v is not None and v < nguong]
            for s, e in gop_frame(thap_fs, gap=1):
                if e - s + 1 >= 5:
                    min_v = min(ear_map[f] for f in range(s, e + 1) if f in ear_map)
                    doan.append((s, e, mat, muc_mo, min_v))

        # Gộp các đoạn chồng nhau giữa 2 mắt để tránh tạo cờ trùng
        doan.sort(key=lambda x: (x[0], x[1]))
        gop = []
        for s, e, mat, muc_mo, min_v in doan:
            if gop and s <= gop[-1]["e"]:
                cur = gop[-1]
                cur["e"] = max(cur["e"], e)
                cur["info"].append(f"{mat}(min={min_v:.3f}<45%*{muc_mo:.3f})")
            else:
                gop.append({"s": s, "e": e, "info": [f"{mat}(min={min_v:.3f}<45%*{muc_mo:.3f})"]})
        for item in gop:
            flag("dms", clip, f"{item['s']}-{item['e']}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 "eye=open nhưng EAR thấp: " + ", ".join(item["info"]))

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    thong_tin = {"trung_point_id": defaultdict(list), "thieu_skeleton": defaultdict(list),
                 "occ_va_out": defaultdict(list), "dao_trai_phai": defaultdict(list)}
    ct = {}  # (ma, khoa) -> chi tiết

    def tb_x(rows, ten):
        xs = [float(r["x"]) for r in rows if r["x"] != "" and int(r["point_id"]) in SKELETON[ten]]
        return sum(xs) / len(xs) if xs else None

    for (clip, f), rows in L["diem"].items():
        dem = Counter(int(r["point_id"]) for r in rows)
        lap = sorted(p for p, n in dem.items() if n > 1)
        if lap:
            thong_tin["trung_point_id"][clip].append(f)
            ct[("trung_point_id", clip)] = f"Point ID lặp: {lap}"
        for ten, pts in SKELETON.items():
            if not any(p in dem for p in pts):
                thong_tin["thieu_skeleton"][(clip, ten)].append(f)
        oo = sorted(int(r["point_id"]) for r in rows if r["occluded"] == "1" and r["outside"] == "1")
        if oo:
            thong_tin["occ_va_out"][clip].append(f)
            ct[("occ_va_out", clip)] = f"điểm {oo} vừa occluded vừa outside"
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            a, b = tb_x(rows, trai), tb_x(rows, phai)
            if a is not None and b is not None and a >= b:
                thong_tin["dao_trai_phai"][clip].append(f)
                ct[("dao_trai_phai", clip)] = f"x tb {trai}={a:.0f} >= {phai}={b:.0f} (phải nhỏ hơn)"
    for ma, d in thong_tin.items():
        for khoa, fs in d.items():
            clip = khoa[0] if isinstance(khoa, tuple) else khoa
            for s, e in gop_frame(fs, gap=1):
                if ma == "thieu_skeleton":
                    mo_ta = f"skeleton {khoa[1]} không có điểm nào"
                else:
                    mo_ta = ct.get((ma, khoa), "")
                flag("dms", clip, f"{s}-{e}", ma, "cao", "Bài 3", mo_ta)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    from mat_na import ve_mat_na, diem_nhin_thay, trong_mat_na
    ten = L["ten_lop"]
    kich_thuoc = {i["id"]: (i["width"], i["height"]) for i in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        rong, cao = kich_thuoc[img]
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        mask = {a["id"]: ve_mat_na(a, rong, cao) for a in day}
        chay = [a for a in day if a.get("attributes", {}).get("part") == "diagonal"]
        # a) belt=fastened mà ghế không có dây chéo
        ghe_co_cheo = {a.get("attributes", {}).get("seat") for a in chay}
        for p in nguoi:
            at = p.get("attributes", {})
            # person bị che (occluded) không đủ căn cứ để đòi dây chéo: để belt_khong_can_cu / seat_theo_hong xử lý
            if at.get("occluded"):
                continue
            if at.get("belt") == "fastened" and at.get("seat") not in ghe_co_cheo:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{at.get('seat')} belt=fastened nhưng không có mặt nạ diagonal")
        # b) cổ tay Visible nằm trong mặt nạ dây chéo cùng ghế
        for m in chay:
            ghe = m.get("attributes", {}).get("seat")
            for p in nguoi:
                if p.get("attributes", {}).get("seat") != ghe:
                    continue
                for pt in (10, 11):
                    xy = diem_nhin_thay(L["pose"].get(p["id"], {}).get(pt))
                    if xy and trong_mat_na(mask[m["id"]], xy):
                        flag("oms", img, f"ann={m['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay điểm {pt} của person {p['id']} nằm trong mặt nạ diagonal {ghe}")
                        break
        # c) hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(day)):
            for j in range(i + 1, len(day)):
                a, b = day[i], day[j]
                nho = min(mask[a["id"]].sum(), mask[b["id"]].sum())
                if nho == 0:
                    continue
                ti_le = (mask[a["id"]] & mask[b["id"]]).sum() / nho
                if ti_le > 0.30:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"mặt nạ trùng {ti_le:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            vt, pts = f"ann={a['id']}", L["pose"].get(a["id"])
            if not pts:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", "person không có skeleton")
                continue
            oo = sorted(p for p, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1")
            if oo:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4", f"điểm {oo} vừa Occluded vừa Outside")
            vis = sum(r["occluded"] == "0" and r["outside"] == "0" for r in pts.values())
            scope = {r["scope"] for r in pts.values()}
            if vis < NGUONG_POSE_VISIBLE and "UNCERTAIN_SCOPE" not in scope and any(p in pts for p in MOC_DAU):
                flag("oms", img, vt, "pose_thieu_scope", "cao", "Bài 4", f"chỉ {vis} điểm Visible, scope trống")
            for l, r in ((7, 6), (13, 12)):
                if l in pts and r in pts and pts[l]["x"] != "" and pts[r]["x"] != "" \
                        and not float(pts[l]["x"]) < float(pts[r]["x"]):
                    flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4", f"x({l}) >= x({r}): L/R đảo theo ảnh")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
HO_PHO_BIEN = ("nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
               "trinh|dinh|mai|cao|ta|truong|lam|luong|doan|chu")
RE_TEN_CO_BAN = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
RE_TEN = re.compile(rf"(?i)(?:^|[^a-z])(?:{HO_PHO_BIEN})[._][a-z]+[._][a-z]+(?=[._-])")
RE_TOA_DO = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
RE_BIEN_SO = re.compile(r"\b\d{2}[A-Z]{1,2}\d?-\d{3}\.\d{2}\b|\b\d{2}[A-Z]{1,2}\d?-\d{4,5}\b")

def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí.
    Quy tắc viết nhờ AI, xem ket-qua/prompt_ai.md; ca thử ở tests/test_danh_tinh_nang_cao.py."""
    for r in L["manifest"]:
        f, gc = r["file"], r["ghi_chu"]
        if RE_TEN.search(f) and not RE_TEN_CO_BAN.search(f):
            flag("hoso", f, "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2", "tên người dạng chữ thường / dấu chấm")
        if RE_TOA_DO.search(gc) and not re.search(r"GPS|gps", gc):
            flag("hoso", f, "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2", "toạ độ không kèm chữ GPS")
        if RE_BIEN_SO.search(f + " " + gc):
            flag("hoso", f, "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", "biển số xe trong ghi_chu")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    mar_nguong = 0.55
    for clip, rows in L["frames"].items():
        cao_fs = []
        mar_map = {}
        for r in rows:
            f = int(r["frame"])
            if r.get("mouth") in ("yawn", "occluded"):
                continue
            v = mar(diem_dung_duoc(L, clip, f))
            if v is not None:
                mar_map[f] = v
                if v >= mar_nguong:
                    cao_fs.append(f)
        for s, e in gop_frame(cao_fs, gap=1):
            if e - s + 1 >= 10:
                max_v = max(mar_map[f] for f in range(s, e + 1) if f in mar_map)
                flag("dms", clip, f"{s}-{e}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                     f"MAR >= {mar_nguong} (max={max_v:.2f}) liên tục {e - s + 1} frame nhưng mouth != yawn")

    scenario_of_clip = {os.path.splitext(r["file"])[0]: r["scenario"] for r in L["manifest"]}
    for clip in sorted(L["frames"]):
        sc = scenario_of_clip.get(clip)
        if not sc or sc not in L["kich_ban"]:
            continue
        ky_vong_str = L["kich_ban"][sc].get("su_kien_ky_vong", "").strip()
        ky_vong = Counter()
        if ky_vong_str and ky_vong_str != "-":
            for muc in ky_vong_str.split(";"):
                if "=" in muc:
                    k, v = muc.split("=", 1)
                    ky_vong[k.strip()] = int(v.strip())
        thuc_te = Counter()
        for e in L["events"].get(clip, []):
            ten = e["event"]
            if ten not in SU_KIEN:
                continue
            s, t = int(e["start"]), int(e["end"])
            if max(s, t) - min(s, t) + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            thuc_te[ten] += 1
        khac = []
        for ten in sorted(set(ky_vong) | set(thuc_te)):
            if thuc_te[ten] != ky_vong[ten]:
                khac.append(f"{ten}: gán {thuc_te[ten]} != kỳ vọng {ky_vong[ten]}")
        if khac:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS",
                 f"kịch bản {sc}: " + "; ".join(khac))

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    from mat_na import diem_nhin_thay, ghe_theo_diem
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for p in nguoi:
            at = p.get("attributes", {})
            pose = L["pose"].get(p["id"], {})
            # seat theo hông
            hong = [diem_nhin_thay(pose.get(k)) for k in (12, 13)]
            if all(hong):
                giua = ((hong[0][0] + hong[1][0]) / 2, (hong[0][1] + hong[1][1]) / 2)
                ghe = ghe_theo_diem(L["vung_ghe"], giua)
                if ghe and at.get("seat") and ghe != at["seat"]:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"hông nằm ở {ghe} nhưng seat={at['seat']}")
            # belt=fastened mà hai vai không Visible
            if at.get("belt") == "fastened" and pose and not any(diem_nhin_thay(pose.get(k)) for k in (6, 7)):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai không Visible (nên là unknown?)")
            # person nằm trong box child_seat nhưng khác seat
            x, y, w, h = p["bbox"]
            tam = (x + w / 2, y + h / 2)
            for g in ghe_tre:
                gx, gy, gw, gh = g["bbox"]
                if gx <= tam[0] <= gx + gw and gy <= tam[1] <= gy + gh \
                        and g.get("attributes", {}).get("seat") != at.get("seat"):
                    flag("oms", img, f"ann={p['id']};{g['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person {at.get('seat')} nằm trong child_seat {g.get('attributes', {}).get('seat')}")
        # child_seat không có person cùng ghế
        for g in ghe_tre:
            seat = g.get("attributes", {}).get("seat")
            if not any(p.get("attributes", {}).get("seat") == seat for p in nguoi):
                flag("oms", img, f"ann={g['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat {seat} không có person cùng ghế: ghế trống hay thiếu nhãn trẻ?")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    khung = {(c, int(r["frame"])): r for c, rs in L["frames"].items() for r in rs}
    tam_truoc = {}
    nhay = defaultdict(lambda: defaultdict(set))   # clip -> frame -> {skeleton}

    def dao(d):  # đảo trái/phải đã do todo5 báo: không cờ thêm là "nhảy"
        for tr, ph in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            a = [d[p][0] for p in SKELETON[tr] if p in d]
            b = [d[p][0] for p in SKELETON[ph] if p in d]
            if a and b and sum(a) / len(a) >= sum(b) / len(b):
                return True
        return False
    dao_truoc = {}
    sai_doc = defaultdict(list)
    for (clip, f) in sorted(L["diem"]):
        d = diem_dung_duoc(L, clip, f)
        kh = khung.get((clip, f))
        if not d or not kh:
            continue
        x1, y1, x2, y2 = (float(kh[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
        rong = x2 - x1
        ngoai = sorted(p for p, (x, y) in d.items() if not (x1 <= x <= x2 and y1 <= y <= y2))
        if ngoai:
            flag("dms", clip, f"{f}-{f}", "diem_ngoai_hop", "tb", "Bài 3", f"điểm {ngoai} nằm ngoài hộp mặt")
        # nhảy: tâm từng skeleton (chỉ điểm có mặt ở cả hai frame) dịch > 10% bề rộng mặt
        for ten, pts in SKELETON.items():
            cur = {p: d[p] for p in pts if p in d}
            truoc = tam_truoc.get((clip, ten))
            if truoc and truoc[0] == f - 1 and not (dao(d) or dao_truoc.get(clip)):
                chung = [p for p in cur if p in truoc[1]]
                if chung:
                    dx = sum(cur[p][0] - truoc[1][p][0] for p in chung) / len(chung)
                    dy = sum(cur[p][1] - truoc[1][p][1] for p in chung) / len(chung)
                    if math.hypot(dx, dy) > 0.10 * rong:
                        nhay[clip][f].add(ten)
            tam_truoc[(clip, ten)] = (f, cur)
        dao_truoc[clip] = dao(d)
        # thứ tự dọc: mắt < mũi < miệng (y ảnh tăng xuống dưới)
        def ty(a, b):
            ys = [d[p][1] for p in range(a, b) if p in d]
            return sum(ys) / len(ys) if ys else None
        mat, mui, mieng = ty(14, 30), ty(10, 14), ty(30, 50)
        if None not in (mat, mui, mieng) and not (mat < mui < mieng):
            sai_doc[clip].append(f)
    for clip, fs in sai_doc.items():
        for s, e in gop_frame(fs, gap=1):
            flag("dms", clip, f"{s}-{e}", "thu_tu_doc", "thap", "Bài 3",
                 "thứ tự dọc mắt < mũi < miệng bị sai (mặt ngửa/cúi có thể hợp lệ, cần mở video)")
    for clip, theo_f in nhay.items():
        for s, e in gop_frame(list(theo_f), gap=1):   # nhảy đi rồi nhảy về = một đoạn
            sk = sorted(set().union(*(theo_f[f] for f in range(s, e + 1) if f in theo_f)))
            flag("dms", clip, f"{s}-{e}", "nhay_diem", "tb", "Bài 3",
                 f"skeleton {', '.join(sk)} dịch > 10% bề rộng mặt giữa hai frame liền nhau")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
