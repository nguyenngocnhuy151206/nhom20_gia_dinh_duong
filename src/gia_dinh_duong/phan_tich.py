"""Phan tich du lieu"""

from __future__ import annotations
import logging

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import LoiPhanTich

logger = logging.getLogger(__name__)


class BoUocLuong:
    """Bo uoc luong tinh ty so cua trung vi hang E chia trung vi hang A
    theo mot thuoc do, kem khoang tin cay 95% bang bootstrap.

    Tham so:
        so_lan: so lan lap bootstrap.
        hat_giong: hat giong gieo mau ngau nhien.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiPhanTich: khi so_lan khong phai so nguyen duong.
    """

    def __init__(self, so_lan: int, hat_giong: int, mau_toi_thieu: int) -> None:
        """Khoi tao bo uoc luong voi so lan lap va seed.

        Tham so:
            so_lan: so lan lap.
            hat_giong: seed de chon mau.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiPhanTich: khi so_lan khong phai so nguyen duong.
        """
        if not isinstance(so_lan, int) or so_lan <= 0:
            raise LoiPhanTich(f"so_lan phai la so nguyen duong: {so_lan}")
        self._so_lan = so_lan
        self._hat_giong = hat_giong
        self._mau_toi_thieu = mau_toi_thieu 

    def ty_so_hang(self, a, e) -> dict:
        """Tinh ty so trung vi hang E chia trung vi hang A theo mot thuoc do.

        Gia tri NaN trong a va e bi bo qua truoc khi tinh.

        Tham so:
            a: list (hoac Series) cac gia tri cua nhom A theo mot thuoc do.
            e: list (hoac Series) cac gia tri cua nhom E theo mot thuoc do.
            mau_toi_thieu: so gia tri toi thieu moi nhom de tinh ty so.

        Tra ve:
            dict {"ty_so": _, "duoi": _, "tren": _}. Ca ba la None khi mot nhom
            it hon mau_toi_thieu, khi trung vi A bang 0.

        Ngoai le:
            LoiPhanTich: khi a hoac e rong.
        """
        if len(a) == 0 or len(e) == 0:
            raise LoiPhanTich("Khong nhan list rong")
        array_a = np.asarray(a, dtype=float)
        array_e = np.asarray(e, dtype=float)
        array_a = array_a[~np.isnan(array_a)]
        array_e = array_e[~np.isnan(array_e)]
        ket_qua_rong = {"ty_so": None, "duoi": None, "tren": None}
        if len(array_a) < self._mau_toi_thieu or len(array_e) < self._mau_toi_thieu:
            return ket_qua_rong
        trung_vi_a_goc = float(np.median(array_a))
        if trung_vi_a_goc == 0:
            return ket_qua_rong
        diem = float(np.median(array_e)) / trung_vi_a_goc
        rng = np.random.default_rng(self._hat_giong)
        ty_le = np.empty(self._so_lan)
        for i in range(self._so_lan):
            mau_a = array_a[rng.integers(0, len(array_a), size=len(array_a))]
            mau_e = array_e[rng.integers(0, len(array_e), size=len(array_e))]
            ty_le[i] = np.median(mau_e) / np.median(mau_a)
        duoi, tren = np.percentile(ty_le, [2.5, 97.5])
        return {"ty_so": diem, "duoi": float(duoi), "tren": float(tren)}

    def ty_so_gia(self, df: pd.DataFrame, cot_gia: str, theo: list[str]) -> pd.DataFrame:
        """Tinh chi so gia: gia chia trung vi gia cua nhom cung cac cot trong theo.

        Tham so:
            df: bang du lieu.
            cot_gia: ten cot gia.
            theo: danh sach ten cot dung de gom nhom .

        Tra ve:
            Ban sao cua df kem them cot chi_so_<cot_gia>.
            Dong thieu gia hoac thieu khoa nhom, hoac nhom co trung vi bang 0,
            co chi so la NaN.

        Ngoai le:
            LoiPhanTich: khi thieu cot hoac cot_gia hoac cot nhom rong.
        """
        if not cot_gia or not theo:
            raise LoiPhanTich("cot gia hoac cot nhom rong")
        thieu = [cot for cot in [cot_gia, *theo] if cot not in df.columns]
        if thieu:
            raise LoiPhanTich(f"thieu cot trong bang: {thieu}")

        ket_qua = df.copy()
        trung_vi = ket_qua.groupby(theo)[cot_gia].transform("median")
        trung_vi = trung_vi.where(trung_vi != 0)
        ket_qua[f"chi_so_{cot_gia}"] = ket_qua[cot_gia] / trung_vi
        return ket_qua

    @property
    def so_lan(self) -> int:
        """So lan lap bootstrap.

        Tham so:
            Khong co.

        Tra ve:
            So lan lap.

        Ngoai le:
            Khong co.
        """
        return self._so_lan

    @property
    def hat_giong(self) -> int:
        """Hat giong gieo ngau nhien.

        Tham so:
            Khong co.

        Tra ve:
            Hat giong.

        Ngoai le:
            Khong co.
        """
        return self._hat_giong
    @property
    def mau_toi_thieu(self) -> int:
        """So gia tri toi thieu moi nhom de tinh ty so.

        Tham so:
            Khong co.

        Tra ve:
            Nguong mau toi thieu.

        Ngoai le:
            Khong co.
        """
        return self._mau_toi_thieu


class BoPhanTich:
    """Gom nhom, tinh chi so gia va tra loi cau hoi phan tich."""

    def __init__(self, uoc_luong: BoUocLuong, cau_hinh: CauHinh) -> None:
        """Khoi tao bo phan tich voi bo uoc luong va cau hinh.

        Tham so:
            uoc_luong: bo uoc luong bootstrap dung de tinh ty so E/A, tinh ty so gia tren nhom.
            cau_hinh: cau hinh chua nguong, ten cot va cac quy tac phan tich.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._uoc_luong = uoc_luong
        self._cau_hinh = cau_hinh

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tra loi cau hoi: san pham hang E ton tien gap may lan hang A.

        Tham so:
            df: bang du lieu da lam sach, co cot hang (Nutri-Score), cot nhom,
                cot gia va cac cot thuoc do.

        Tra ve:
            Tu dien gom cac khoa ty_so_<thuoc do>, ty_so_<thuoc do>_duoi,
            ty_so_<thuoc do>_tren cho tung thuoc do, so_dong_phan_tich, va
            khoa bang_theo_hang (DataFrame thong ke theo hang).

        Ngoai le:
            LoiPhanTich: khi thieu cot, bang rong, khong con dong nao sau khi
                loc.
        """
        cau_hinh = self._cau_hinh.muc("phan_tich")
        cot_hang = cau_hinh["cot_hang"]
        cot_gia = cau_hinh["cot_gia"]
        cot_nhom = [cau_hinh["cot_nhom_do"], cau_hinh["cot_nhom_hang"]]
        thuoc_do = list(cau_hinh["thuoc_do"])
        hang_thap = cau_hinh["hang_thap"]
        hang_cao = cau_hinh["hang_cao"]
        hop_le = [h for h in cau_hinh["hang_hop_le"]]
        so_dong_toi_thieu = cau_hinh["so_dong_toi_thieu"]

        thieu = [cot for cot in [cot_hang, cot_gia, *cot_nhom, *thuoc_do] if cot not in df.columns]
        if thieu:
            raise LoiPhanTich(f"thieu cot trong bang: {thieu}")
        if df.empty:
            raise LoiPhanTich("bang du lieu rong")

        hang_chuan = df[cot_hang].astype(str).str.upper()
        df_tam = df.copy()
        df_tam = df_tam[hang_chuan.isin(hop_le)].copy()
        if df_tam.empty:
            raise LoiPhanTich("khong con dong nao sau khi loc hang va nhom")

        so_dong = df_tam.groupby(cot_nhom)[cot_hang].transform("size")
        df_tam = df_tam[so_dong >= so_dong_toi_thieu]
        if df_tam.empty:
            raise LoiPhanTich("khong con dong nao sau khi loc hang va nhom")

        logger.info("tra_loi_cau_hoi: vao %d dong, con %d dong sau khi loc", len(df), len(df_tam))

        hang = df_tam[cot_hang].astype(str).str.upper()
        ket_qua = {}
        for cot in thuoc_do:
            mau_thap = df_tam.loc[hang == hang_thap, cot].dropna().tolist()
            mau_cao = df_tam.loc[hang == hang_cao, cot].dropna().tolist()
            kq = self._uoc_luong.ty_so_hang(mau_cao, mau_thap)
            ket_qua[f"ty_so_{cot}"] = kq["ty_so"]
            ket_qua[f"ty_so_{cot}_duoi"] = kq["duoi"]
            ket_qua[f"ty_so_{cot}_tren"] = kq["tren"]
            logger.info("ty so %s: %s (%s - %s)", cot, kq["ty_so"], kq["duoi"], kq["tren"])

        df_chi_so = self._uoc_luong.ty_so_gia(df_tam, cot_gia, cot_nhom)
        cot_chi_so = f"chi_so_{cot_gia}"
        bang_theo_hang = (
            df_chi_so.groupby(hang)
            .agg(
                so_dong=(cot_gia, "size"),
                trung_vi_gia=(cot_gia, "median"),
                trung_vi_chi_so=(cot_chi_so, "median"),
            )
        )

        ket_qua["so_dong_phan_tich"] = len(df_tam)
        ket_qua["bang_theo_hang"] = bang_theo_hang
        return ket_qua
    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> BoPhanTich:
        """Tao BoPhanTich cung BoUocLuong theo cau hinh (so_lan, mau_toi_thieu, seed).

        Tham so:
            cau_hinh: doi tuong cau hinh da kiem tra.

        Tra ve:
            Doi tuong BoPhanTich da dung san bo uoc luong.

        Ngoai le:
            Khong co.
        """
        muc = cau_hinh.muc("phan_tich")
        uoc_luong = BoUocLuong(
            so_lan=muc["so_lan"],
            hat_giong=cau_hinh.muc("seed"),
            mau_toi_thieu=muc["mau_toi_thieu"],
        )
        return cls(uoc_luong=uoc_luong, cau_hinh=cau_hinh)
    
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        LoiPhanTich: khi theo rong, thieu cot, bang rong hoac cot so toan gia tri thieu.
    """
    return BoPhanTich.tu_cau_hinh(CauHinh.mac_dinh()).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich: hang E ton tien gap may lan hang A.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien ty so E/A kem khoang tin cay cho tung thuoc do, so dong phan tich
        va bang thong ke theo hang.

    Ngoai le:
        LoiPhanTich: khi thieu cot, bang rong, cot so toan gia tri thieu hoac
            khong con dong nao sau khi loc.
    """
    return BoPhanTich.tu_cau_hinh(CauHinh.mac_dinh()).tra_loi_cau_hoi(df)