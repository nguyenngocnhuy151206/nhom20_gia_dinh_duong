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

    def __init__(self, so_lan: int, hat_giong: int) -> None:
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

    def ty_so_hang(self, a, e) -> dict:
        """Tinh ty so trung vi hang E chia trung vi hang A theo mot thuoc do.

        Gia tri NaN trong a va e bi bo qua truoc khi tinh.

        Tham so:
            a: list (hoac Series) cac gia tri cua nhom A theo mot thuoc do.
            e: list (hoac Series) cac gia tri cua nhom E theo mot thuoc do.

        Tra ve:
            dict {"ty_so": _, "duoi": _, "tren": _}. Ca ba la None khi mot nhom
            it hon mau_toi_thieu, khi trung vi A bang 0.

        Ngoai le:
            khong co.
        """
        array_a = np.asarray(a, dtype=float)
        array_e = np.asarray(e, dtype=float)
        array_a = array_a[~np.isnan(array_a)]
        array_e = array_e[~np.isnan(array_e)]
        trung_vi_a_goc = float(np.median(array_a))
        diem = float(np.median(array_e)) / trung_vi_a_goc
        rng = np.random.default_rng(self._hat_giong)
        ty_le = np.empty(self._so_lan)
        for i in range(self._so_lan):
            mau_a = array_a[rng.integers(0, len(array_a), size=len(array_a))]
            mau_e = array_e[rng.integers(0, len(array_e), size=len(array_e))]
            ty_le[i] = np.median(mau_e) / np.median(mau_a)
        duoi, tren = np.percentile(ty_le, [2.5, 97.5])
        return {"ty_so": diem, "duoi": float(duoi), "tren": float(tren)}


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

class BoPhanTich:
    """Gom nhom, tinh chi so gia va tra loi cau hoi phan tich.
        
        Tham so:
            uoc_luong: bo uoc luong bootstrap dung de tinh ty so E/A, tinh ty so gia tren nhom.
            cau_hinh: cau hinh chua nguong, ten cot va cac quy tac phan tich.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """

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

    
    def _kiem_tra_dau_vao(self, df: pd.DataFrame, cot_can: list[str]) -> None:
        """Kiem tra df du cot va khong rong.
        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiPhanTich: Thieu cot, bang rong.
        """
        thieu = [cot for cot in cot_can if cot not in df.columns]
        if thieu:
            raise LoiPhanTich(f"thieu cot trong bang: {thieu}")
        if df.empty:
            raise LoiPhanTich("bang du lieu rong")

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh.

        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, gom cot so_dong va trung vi cua
            cot gia cung cac cot thuoc do (trung_vi_<cot>).

        Ngoai le:
            LoiPhanTich: khong co.
        """
        thieu = [cot for cot in theo if cot not in df.columns]
        if thieu:
            raise LoiPhanTich(f"thieu cot trong bang: {thieu}")
        cot_so = df.select_dtypes(include="number").columns.tolist()
        cot_tong_hop = {"so_dong": (cot_so[0], "size")}
        for cot in cot_so:
            cot_tong_hop[f"trung_vi_{cot}"] = (cot, "median")
        return df.groupby(theo).agg(**cot_tong_hop)
    def tinh_ty_so_EA(self, df: pd.DataFrame, thuoc_do: list[str]) -> dict[str, object]:
        """Tinh chi so E/A tren cac thuoc do.

        Tham so:
            df: bang du lieu da lam sach

        Tra ve:
            Tu dien gom cac khoa ty_so_<thuoc do>, ty_so_<thuoc do>_duoi,
            ty_so_<thuoc do>_tren cho tung thuoc do, so_dong_phan_tich.

        Ngoai le:
            LoiPhanTich: khong co.
        """
        cau_hinh = self._cau_hinh.muc("phan_tich")
        mau_toi_thieu = cau_hinh["mau_toi_thieu"]
        hang_can = [cau_hinh["hang_thap"], cau_hinh["hang_cao"]]
        cot_hang = cau_hinh["cot_hang"]

        df_tam = df[df[cot_hang].astype(str).str.upper().isin(hang_can)].copy()
        
        ket_qua = {}
        for cot in thuoc_do:
            ten_goc = cot.removeprefix("chi_so_")
            cot_chi_so = f"chi_so_{ten_goc}"
            if cot_chi_so not in df_tam.columns:
                ket_qua[f"ty_so_{ten_goc}"] = None
                ket_qua[f"ty_so_{ten_goc}_duoi"] = None
                ket_qua[f"ty_so_{ten_goc}_tren"] = None
                continue
            df_tam = df_tam.dropna(subset=[cot_chi_so])
            mau_thap = df_tam.loc[df_tam[cot_hang].str.upper() == cau_hinh["hang_thap"], cot_chi_so].tolist()
            mau_cao = df_tam.loc[df_tam[cot_hang].str.upper() == cau_hinh["hang_cao"], cot_chi_so].tolist()
            if len(mau_thap) < mau_toi_thieu or len(mau_cao) < mau_toi_thieu:
                ket_qua[f"ty_so_{ten_goc}"] = None
                ket_qua[f"ty_so_{ten_goc}_duoi"] = None
                ket_qua[f"ty_so_{ten_goc}_tren"] = None
                continue
            kq = self._uoc_luong.ty_so_hang(mau_cao, mau_thap)
            ket_qua[f"ty_so_{ten_goc}"] = kq["ty_so"]
            ket_qua[f"ty_so_{ten_goc}_duoi"] = kq["duoi"]
            ket_qua[f"ty_so_{ten_goc}_tren"] = kq["tren"]
        return ket_qua
                
    def tao_bang_chi_so(self, df: pd.DataFrame, thuoc_do: list[str], theo: list[str]) -> dict[str, object]:
        """Tao bang chua chi_so cua cac thuoc do voi chi_so = gia / trung vi gia cua nhom.

        Tham so:
            df: bang du lieu da lam sach
            thuoc_do: ten cac cot thuoc do.
            theo: danh sach ten cot dung de gom nhom 

        Tra ve:
            Tu dien gom khoa bang_theo_hang (DataFrame thong ke theo hang).

        Ngoai le:
            LoiPhanTich: khong co.
        """
        cau_hinh = self._cau_hinh.muc("phan_tich")
        so_dong_toi_thieu = cau_hinh["so_dong_toi_thieu"]
        cot_hang = cau_hinh["cot_hang"]
        ket_qua = pd.DataFrame(index=df.index)
        ket_qua[cot_hang] = df[cot_hang].astype(str).str.upper()
        if df.empty:
            return {"bang_theo_hang": ket_qua, "so_dong_phan_tich": 0}
        for cot in thuoc_do:
            df_kq = pd.DataFrame(index=df.index)
            df_tam = df[[cot, *theo]].dropna(subset=[cot])
            bang_tong_hop = self.tong_hop(df_tam, theo)
            tong_hop_dat = bang_tong_hop[bang_tong_hop["so_dong"] >= so_dong_toi_thieu].reset_index()
            df_kq = df_tam.reset_index().merge(tong_hop_dat, on=theo, how="left").set_index("index")
            ket_qua[f"chi_so_{cot}"] = df_kq[cot] / df_kq[f"trung_vi_{cot}"]
        cot_chi_so = [f"chi_so_{cot}" for cot in thuoc_do]
        ket_qua = ket_qua.dropna(subset=cot_chi_so, how="all")
        return {"bang_theo_hang": ket_qua, "so_dong_phan_tich": len(ket_qua)}
        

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
            LoiPhanTich: Thieu cot, bang rong.
        """
        cau_hinh = self._cau_hinh.muc("phan_tich")
        cot_nhom = [cau_hinh["cot_nhom_do"], cau_hinh["cot_nhom_hang"]]
        thuoc_do = cau_hinh["thuoc_do"]
        

        self._kiem_tra_dau_vao(df, [*cot_nhom, *thuoc_do])

        logger.info("tra_loi_cau_hoi: vao %d dong", len(df))

        ket_qua = {}
        ket_qua.update(self.tao_bang_chi_so(df, thuoc_do, cot_nhom))
        ket_qua.update(self.tinh_ty_so_EA(ket_qua["bang_theo_hang"], thuoc_do))
        for cot in thuoc_do:
            logger.info("ty so %s: %s (%s - %s)", cot, ket_qua[f"ty_so_{cot}"], ket_qua[f"ty_so_{cot}_duoi"], ket_qua[f"ty_so_{cot}_tren"])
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
            hat_giong=cau_hinh["seed"],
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
    """Tra loi cau hoi: san pham hang E ton tien gap may lan hang A.

    Tham so:
        df: bang du lieu da lam sach, co cot hang (Nutri-Score), cot nhom,
            cot gia va cac cot thuoc do.

    Tra ve:
        Tu dien gom cac khoa ty_so_<thuoc do>, ty_so_<thuoc do>_duoi,
        ty_so_<thuoc do>_tren cho tung thuoc do, so_dong_phan_tich, va
        khoa bang_theo_hang (DataFrame thong ke theo hang).

    Ngoai le:
        LoiPhanTich: Thieu cot, bang rong.
    """
    return BoPhanTich.tu_cau_hinh(CauHinh.mac_dinh()).tra_loi_cau_hoi(df)