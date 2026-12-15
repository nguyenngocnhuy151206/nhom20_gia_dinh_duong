"""Diem vao cua do an: chay tung giai doan cua do an."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

if TYPE_CHECKING:
    from gia_dinh_duong.cau_hinh import CauHinh

logger = logging.getLogger("chay")

THU_MUC_GOC = Path(__file__).resolve().parent
TEN_NHAT_KY = "nhat_ky.log"
TEN_TOM_TAT = "tom_tat.json"
TEN_BANG_NOI = "bang_noi.pkl"
TEN_BANG_SACH = "bang_sach.pkl"
TEN_BANG_THEO_NHOM = "bang_theo_nhom.csv"
THU_TU_GIUA = (
    "nguon_du_lieu",
    "so_dong_tho",
    "so_dong_sach",
    "thong_ke_lam_sach",
    "ket_qua",
    "hinh",
    "bang",
)


def doc_bang(duong_dan: Path, giai_doan_truoc: str) -> pd.DataFrame:
    """Doc bang trung gian cua giai doan truoc; chua co tep thi bao loi ro rang.

    Tham so:
        duong_dan: duong dan tep .pkl can doc.
        giai_doan_truoc: ten giai doan tao ra tep nay.

    Tra ve:
        Bang du lieu doc tu tep.

    Ngoai le:
        LoiNapDuLieu: khi tep chua ton tai.
    """
    from gia_dinh_duong.lop_co_so import LoiNapDuLieu

    if not duong_dan.is_file():
        raise LoiNapDuLieu(
            f"Chua co {duong_dan.name}: chay `python chay.py --giai-doan {giai_doan_truoc}` truoc"
        )
    return pd.read_pickle(duong_dan)


def giai_doan_nap(cau_hinh: CauHinh, tom_tat: dict[str, Any]) -> None:
    """Nap hai nguon, noi theo ma vach, luu bang noi vao thu muc interim.

    Tham so:
        cau_hinh: cau hinh da kiem tra.
        tom_tat: tu dien tom tat, giai doan nay them cac khoa cua no vao.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiNapDuLieu: khi thieu nguon hoac nguon hong.
        LoiHopNhat: khi phep noi lam doi so dong.
    """
    from gia_dinh_duong.cau_hinh import TEN_NGUON
    from gia_dinh_duong.nap import BoNap

    bang = BoNap.tu_cau_hinh(cau_hinh, cau_hinh.thu_muc("raw")).nap()
    thu_muc_interim = cau_hinh.thu_muc("interim")
    thu_muc_interim.mkdir(parents=True, exist_ok=True)
    bang.to_pickle(thu_muc_interim / TEN_BANG_NOI)
    raw = cau_hinh.muc("thu_muc")["raw"]
    tom_tat["nguon_du_lieu"] = [
        {
            "ten": cau_hinh.nguon(ten)["ten"],
            "loai": cau_hinh.nguon(ten)["loai"],
            "duong_dan": f"{raw}/{cau_hinh.nguon(ten)['duong_dan']}",
        }
        for ten in TEN_NGUON
    ]
    tom_tat["so_dong_tho"] = len(bang)
    logger.info("Nap xong: %d dong vao, %d dong ra, 0 dong bi loai", len(bang), len(bang))


def giai_doan_lam_sach(cau_hinh: CauHinh, tom_tat: dict[str, Any]) -> None:
    """Lam sach bang noi, luu bang sach vao thu muc processed va ghi thong ke vao tom_tat.

    Tham so:
        cau_hinh: cau hinh da kiem tra.
        tom_tat: tu dien tom tat, giai doan nay them cac khoa cua no vao.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiLamSach: khi bang dua vao thieu cot bat buoc.
        LoiNapDuLieu: khi chua co tep dau vao cua giai doan truoc.
    """
    from gia_dinh_duong.lam_sach import BoLamSach

    truoc = doc_bang(cau_hinh.thu_muc("interim") / TEN_BANG_NOI, "nap")
    bo_lam_sach = BoLamSach.tu_cau_hinh(cau_hinh)
    sau = bo_lam_sach.lam_sach(truoc)
    thu_muc_processed = cau_hinh.thu_muc("processed")
    thu_muc_processed.mkdir(parents=True, exist_ok=True)
    sau.to_pickle(thu_muc_processed / TEN_BANG_SACH)
    tom_tat["so_dong_sach"] = len(sau)
    tom_tat["thong_ke_lam_sach"] = bo_lam_sach.thong_ke(truoc, sau)
    logger.info(
        "Lam sach xong: %d dong vao, %d dong ra, %d dong bi loai",
        len(truoc),
        len(sau),
        len(truoc) - len(sau),
    )


def giai_doan_phan_tich(cau_hinh: CauHinh, tom_tat: dict[str, Any]) -> None:
    """Tra loi cau hoi tren bang sach, ghi bang theo nhom ra CSV va ket qua so vao tom_tat.

    Tham so:
        cau_hinh: cau hinh da kiem tra.
        tom_tat: tu dien tom tat, giai doan nay them cac khoa cua no vao.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiPhanTich: khi bang sach thieu cot, rong, hoac mot thuoc do khong co nhom du nguong.
        LoiNapDuLieu: khi chua co tep dau vao cua giai doan truoc.
    """
    from gia_dinh_duong.phan_tich import BoPhanTich

    sach = doc_bang(cau_hinh.thu_muc("processed") / TEN_BANG_SACH, "lam-sach")
    ket_qua = BoPhanTich.tu_cau_hinh(cau_hinh).tra_loi_cau_hoi(sach)
    thu_muc_bang = cau_hinh.thu_muc("ket_qua") / "bang"
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    ket_qua.pop("bang_theo_nhom").to_csv(thu_muc_bang / TEN_BANG_THEO_NHOM, index=False)
    tom_tat["ket_qua"] = {}
    for ten in cau_hinh.muc("phan_tich")["thuoc_do"]:
        tom_tat["ket_qua"][f"ty_so_{ten}"] = round(ket_qua[f"ty_so_{ten}"], 3)
        tom_tat["ket_qua"][f"khoang_tin_cay_{ten}"] = (
            f"{ket_qua[f'ty_so_{ten}_duoi']:.3f} - {ket_qua[f'ty_so_{ten}_tren']:.3f}"
        )
    tom_tat["bang"] = [f"{cau_hinh.muc('thu_muc')['ket_qua']}/bang/{TEN_BANG_THEO_NHOM}"]
    logger.info("Phan tich xong: %d dong vao, %d khoa ket qua", len(sach), len(tom_tat["ket_qua"]))


def giai_doan_bieu_do(cau_hinh: CauHinh, tom_tat: dict[str, Any]) -> None:
    """Ve cac bieu do tu bang sach, luu .png vao ket_qua/hinh va ghi danh sach hinh vao tom_tat.

    Tham so:
        cau_hinh: cau hinh da kiem tra.
        tom_tat: tu dien tom tat, giai doan nay them cac khoa cua no vao.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiBieuDo: khi khong ve hoac khong luu duoc bieu do.
        LoiNapDuLieu: khi chua co tep dau vao cua giai doan truoc.
    """
    import matplotlib

    matplotlib.use("Agg")

    from gia_dinh_duong.bieu_do import BieuDo

    sach = doc_bang(cau_hinh.thu_muc("processed") / TEN_BANG_SACH, "lam-sach")
    cac_hinh = BieuDo.tu_cau_hinh(cau_hinh).ve(sach, cau_hinh.thu_muc("ket_qua") / "hinh")
    tom_tat["hinh"] = [f"{cau_hinh.muc('thu_muc')['ket_qua']}/hinh/{tep.name}" for tep in cac_hinh]
    logger.info("Ve bieu do xong: %d dong vao, %d hinh", len(sach), len(cac_hinh))


CAC_GIAI_DOAN: dict[str, Callable[[CauHinh, dict[str, Any]], None]] = {
    "nap": giai_doan_nap,
    "lam-sach": giai_doan_lam_sach,
    "phan-tich": giai_doan_phan_tich,
    "bieu-do": giai_doan_bieu_do,
}


def doc_tom_tat(duong_dan: Path) -> dict[str, Any]:
    """Doc tom_tat.json neu da co, de cac giai doan chay rieng le van cong don duoc.

    Tham so:
        duong_dan: duong dan toi tom_tat.json.

    Tra ve:
        Tu dien tom tat (rong neu tep chua ton tai).

    Ngoai le:
        json.JSONDecodeError: khi tep ton tai nhung khong phai JSON.
    """
    if duong_dan.is_file():
        return json.loads(duong_dan.read_text(encoding="utf-8"))
    return {}


def thiet_lap_nhat_ky(thu_muc_ket_qua: Path) -> None:
    """Chi ghi nhat ky vao ket_qua/nhat_ky.log, khong in ra man hinh.

    Tham so:
        thu_muc_ket_qua: thu muc ket_qua (duoc tao neu chua co).

    Tra ve:
        Khong co.

    Ngoai le:
        OSError: khi khong tao duoc thu muc hoac tep nhat ky.
    """
    thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=thu_muc_ket_qua / TEN_NHAT_KY,
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )


def main(argv: list[str] | None = None) -> int:
    """Chay cac giai doan duoc chon va ghi ket_qua/tom_tat.json.

    Tham so:
        argv: doi so dong lenh (mac dinh lay tu sys.argv).

    Tra ve:
        0 neu thanh cong, 1 neu co loi do an chu dong nem ra.

    Ngoai le:
        SystemExit: khi doi so dong lenh khong hop le.
    """
    sys.path.insert(0, str(THU_MUC_GOC / "src"))
    from gia_dinh_duong.cau_hinh import CauHinh
    from gia_dinh_duong.lop_co_so import LoiDoAn

    parser = argparse.ArgumentParser(description="Chay quy trinh cua do an nhom 20.")
    parser.add_argument("--giai-doan", default="tat-ca", choices=["tat-ca", *CAC_GIAI_DOAN])
    parser.add_argument("--cau-hinh", default=str(THU_MUC_GOC / "cau_hinh.yaml"))
    args = parser.parse_args(argv)

    bat_dau = time.perf_counter()
    try:
        cau_hinh = CauHinh.tu_tep(args.cau_hinh)
        thiet_lap_nhat_ky(cau_hinh.thu_muc("ket_qua"))
        duong_tom_tat = cau_hinh.thu_muc("ket_qua") / TEN_TOM_TAT
        tom_tat = doc_tom_tat(duong_tom_tat)
        cac_ten = list(CAC_GIAI_DOAN) if args.giai_doan == "tat-ca" else [args.giai_doan]
        for ten in cac_ten:
            logger.info("Bat dau giai doan %s", ten)
            CAC_GIAI_DOAN[ten](cau_hinh, tom_tat)
            print(f"[xong] {ten}")
    except LoiDoAn as loi:
        logger.error("Giai doan that bai: %s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1

    dinh_danh = cau_hinh.thong_tin_nhom()
    cuoi = {
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(time.perf_counter() - bat_dau, 2),
    }
    giua = {k: tom_tat[k] for k in THU_TU_GIUA if k in tom_tat}
    tom_tat = {**dinh_danh, **giua, **cuoi}
    duong_tom_tat.write_text(json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
