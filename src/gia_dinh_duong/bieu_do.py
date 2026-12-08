"""Tao va luu cac bieu do phan tich tu du lieu da duoc xu ly."""

from __future__ import annotations
from pathlib import Path
from typing import Any

import logging
import matplotlib.pyplot as plt
import pandas as pd

from gia_dinh_duong.phan_tich import BoPhanTich
from gia_dinh_duong.cau_hinh import CauHinh
from .lop_co_so import LoiBieuDo

logger = logging.getLogger(__name__)

class BieuDo:
    """Ve cac bieu do ket qua tu bang da duoc lam sach va luu thanh tep .png.
    
    Tham so:
        phan_tich: doi tuong BoPhanTich.
        cau_hinh_bieu_do: muc 'bieu_do' cua cau hinh.
    
    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, phan_tich: BoPhanTich, cau_hinh_bieu_do: dict[str, Any]) -> None:
        """Khoi tao BieuDo voi bo phan tich va cau hinh bieu do.
        
        Tham so:
            phan_tich: doi tuong BoPhanTich, dung de them chi so gia va tra loi cau hoi.
            cau_hinh_bieu_do: muc 'bieu_do' cua cau hinh.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._phan_tich = phan_tich
        self._cau_hinh_bieu_do = cau_hinh_bieu_do


    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> BieuDo: 
        """Dung bo phan tich va bieu do tu cau hinh cua du an.
        
        Tham so:
            cau_hinh: cau hinh da duoc kiem tra cua do an, gom 'bieu_do' va 'phan_tich'.

        Tra ve:
            Doi tuong BieuDo da duoc gan san voi BoPhanTich

        Ngoai le:
            Khong co.
        """
        return cls(
            BoPhanTich.tu_cau_hinh(cau_hinh), 
            cau_hinh.muc("bieu_do")
            )

    def _luu_hinh(self, fig: plt.Figure, ten_tep: str, thu_muc_ra: Path) -> Path:
        """Luu bieu do thanh tep PNG va dong Figure sau khi xu ly."""
        duong_dan = thu_muc_ra / ten_tep
        try:
            thu_muc_ra.mkdir(parents=True, exist_ok=True)
            fig.savefig(duong_dan, dpi = self._cau_hinh_bieu_do["dpi"], bbox_inches="tight")
        except OSError as loi:
            raise LoiBieuDo(f"Khong luu duoc hinh: {duong_dan.name}") from loi
        finally:
            plt.close(fig)
        logger.info("Da luu hinh: %s", duong_dan)
        return duong_dan

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Nem LoiBieuDo neu bang thieu mot trong cac cot can dung"""
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]

        if cot_thieu:
            raise LoiBieuDo(f"Bang du lieu thieu cot: {', '.join(cot_thieu)}")

    def _ve_top_nhom_hang(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve cot ngang so san pham khac nhau cua cac nhom hang dong nhat."""
        self._kiem_tra_cot(df, ["nhom_hang", "ma_vach_chuan"])
        so_san_pham = (
            df.groupby("nhom_hang")["ma_vach_chuan"]
            .nunique()
            .nlargest(self._cau_hinh_bieu_do["so_nhom_hien_thi"])
            .sort_values()
        )
        fig, ax = plt.subplots(figsize=(8,6))
        ax.barh(y=so_san_pham.index, x=so_san_pham.to_numpy())
        ax.set_xlabel("Số sản phẩm")
        ax.set_ylabel("Danh mục sản phẩm")
        ax.set_title("Các danh mục sản phẩm phổ biến nhất")
        return self._luu_hinh(fig, "top_nhom_hang.png", thu_muc_ra)

    def _ve_nutriscore_theo_nhom_hang(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve cot chong 100% ty le san pham theo hang Nutri-Score cua cac nhom hang dau."""
        df_loc = pd.unique(df["ma_vach_chuan"])
        so_san_pham = (
            df_loc.groupby("nhom_hang").count("ma_vach_chuan")
            .nlargest(self._cau_hinh_bieu_do["so_nhom_hien_thi"])
            .sort_values()
        )
        fig, ax = plt.subplots(figsize=(8,6))
        ax.bar(x=so_san_pham.index, y=so_san_pham.to_numpy())

    def _ve_hop_gia_theo_nutriscore(self, df: pd.DataFrame, thu_muc_ra) -> Path:
        """Ve ba o hop chi so gia theo hang Nutri-score, bang vao phai co cot chi_so_*."""
        cac_cot = ["chi_so_100kcal", "chi_so_10g_protein", "chi_so_10g_duong"]
        fig, ax = plt.subplots(figsize=(8,6))
        ax.boxplot()

    def _ve_ty_so_e_tren_a(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve cot ty so gia hang E voi hang A kem khoang tin cay cho ba thuoc do."""

    def _ve_tuong_quan_dinh_duong(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve ban do nhiet tuong quan giua cac chi so dinh duong (bo trung ma vach)."""

    def _ve_chi_phi_dinh_duong_theo_quy(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve cot nhom trung vi chi phi dinh duong theo quy, so sanh hang A voi hang E."""

    def _ve_co_cau_nutriscore_theo_quy(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve cot chong 100% the hien ty trong giua cac hang Nutri-Score trong cac quy."""
    
    def _ve_nhiet_gia_theo_nhom_hang_nutriscore(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve ban do nhiet the hien trung vi gia theo nhom hang voi Nutri-Score."""

    def _ve_phan_tan_gia_dinh_duong(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve diem phan tan gia theo ham luong dinh duong tren 100g, mau theo Nutri-Score."""

    def ve(self, df: pd.DataFrame, thu_muc_ra: Path) -> list[Path]:
        """Ve cac bieu do ket qua tu bang sach va luu .png vao thu_muc_ra.

        Tham so:
            df: bang du lieu da duoc lam sach.
            thu_muc_ra: thu muc luu ket qua da tao.

        Tra ve:
            Danh sach duong dan cac tep .png da luu, theo thu tu hinh 1 den 9.

        Ngoai le:
            LoiBieuDo: khi bang rong hoac thieu cot, hoac khong luu duoc hinh.
        """
    


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua tu bang sach va luu .png vao thu_muc_ra.
    
    Tham so:
        df: bang du lieu da duoc lam sach.
        thu_muc_ra: thu muc luu ket qua da tao; tu tao neu chua co.

    Tra ve:
        Danh sach duong dan cac tep .png da luu.

    Ngoai le:
        LoiBieuDo: khi bang rong hoac thieu cot, hoac khong luu duoc hinh.
        LoiCauHinh: khi khong tim thay hoac khong hop le cau_hinh.yaml.
    """
    return BieuDo.tu_cau_hinh(CauHinh.mac_dinh()).ve(df, Path(thu_muc_ra))