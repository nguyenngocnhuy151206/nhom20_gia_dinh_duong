"""Tao va luu cac bieu do phan tich tu du lieu da duoc xu ly."""

from __future__ import annotations
from pathlib import Path
from typing import Any

import logging
import matplotlib.pyplot as plt
import pandas as pd

from .phan_tich import BoPhanTich
from .cau_hinh import CauHinh
from .lop_co_so import LoiBieuDo

logger = logging.getLogger(__name__)

class BieuDo:
    """Ve cac bieu do ket qua tu bang da duoc lam sach va luu thanh tep .png.
    
    Tham so:
        phan_tich: doi tuong BoPhanTich.
        cau_hinh_bieu_do: muc 'bieu_do' cua cau hinh.
        cau_hinh: doi tuong CauHinh.
    
    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, phan_tich: BoPhanTich, cau_hinh_bieu_do: dict[str, Any], cau_hinh: CauHinh) -> None:
        """Khoi tao BieuDo voi bo phan tich va cac cau hinh can dung.
        
        Tham so:
            phan_tich: doi tuong BoPhanTich, dung de them chi so gia va tra loi cau hoi.
            cau_hinh_bieu_do: muc 'bieu_do' cua cau hinh.
            cau_hinh: doi tuong CauHinh.
            
        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        muc_ls = cau_hinh.muc("lam_sach")
        muc_pt = cau_hinh.muc("phan_tich")
        self._phan_tich = phan_tich
        # Cau hinh bieu do
        self._dpi = int(self._lay(cau_hinh_bieu_do, "dpi"))
        self._so_nhom_hien_thi = int(self._lay(cau_hinh_bieu_do, "so_nhom_hien_thi"))
        self._thuoc_do_dinh_duong = self._lay(cau_hinh_bieu_do, "thuoc_do_dinh_duong")
        self._nhan_thuoc_do = dict(self._lay(cau_hinh_bieu_do, "nhan_thuoc_do"))
        self._mau_hang = dict(self._lay(cau_hinh_bieu_do, "mau_hang"))
        self._cot_dinh_duong = dict(self._lay(cau_hinh_bieu_do, "cot_dinh_duong"))
        self._ten_hinh = dict(self._lay(cau_hinh_bieu_do, "ten_hinh"))
        # Cau hinh lam sach
        self._cot_hang = self._lay(muc_ls, "cot_hang")
        self._hang = list(self._lay(muc_ls, "hang_nutriscore"))
        # Cau hinh phan tich
        self._hang_tot, self._hang_kem = self._lay(muc_pt, "hang_so_sanh")
        self._thuoc_do = dict(self._lay(muc_pt, "thuoc_do"))
        self._cot_nhom = list(self._lay(muc_pt, "cot_nhom"))


    @staticmethod
    def _lay(muc: dict[str, Any], khoa: str) -> Any:
        """Lay mot khoa cua muc cau hinh; thieu khoa thi bao LoiBieuDo."""
        if khoa not in muc:
            raise LoiBieuDo(f"Cau hinh thieu khoa: {khoa}")
        return muc[khoa]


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
            cau_hinh.muc("bieu_do"),
            cau_hinh
            )

    def _luu_hinh(self, fig: plt.Figure, ten_tep: str, thu_muc_ra: Path) -> Path:
        """Luu bieu do thanh tep PNG va dong Figure sau khi xu ly."""
        duong_dan = thu_muc_ra / ten_tep
        try:
            thu_muc_ra.mkdir(parents=True, exist_ok=True)
            fig.savefig(duong_dan, dpi = self._dpi, bbox_inches="tight")
        except OSError as loi:
            raise LoiBieuDo(f"Khong luu duoc hinh: {duong_dan.name}") from loi
        finally:
            plt.close(fig)
        logger.info("Da luu hinh: %s", duong_dan)
        return duong_dan

    def _ten_hinh_ve(self, ten: str) -> str:
        """Lay ten cho bieu do"""
        return self._ten_hinh[ten]

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Nem LoiBieuDo neu bang thieu mot trong cac cot can dung."""
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]

        if cot_thieu:
            raise LoiBieuDo(f"Bang du lieu thieu cot: {', '.join(cot_thieu)}")

    def _ve_h1_pheu_du_lieu(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Bieu do pheu the hien luong du lieu qua cac giai doan."""
        bang_sp = self._phan_tich.gop_san_pham(df)
        ten_giai_doan = [
            "Lượt ghi giá thô",
            "Lượt ghi giá sau làm sạch",
            ""
        ]

    def _ve_h2_co_cau_nutri_score_theo_nhom(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Bieu do co cau cua Nutri-Score theo cac nhom san pham."""

    def _ve_h3_chi_phi_a_e_theo_nhom(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Bieu do the hien chi phi A va E theo tung nhom."""

    def _ve_h4_ty_so_theo_nhom(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Bieu do the hien ty so cua E tren A trong tung nhom."""

    def _ve_h5_ty_so_e_tren_a(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Bieu do the hien ty so gia cua E tren A tren toan bo du lieu."""

    def _ve_h6_dinh_duong_a_e(self, df: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Bieu do the hien thanh phan dinh duong theo A va E"""

    def ve(self, df: pd.DataFrame, thu_muc_ra: Path) -> list[Path]:
        """Ve cac bieu do ket qua tu bang sach va luu .png vao thu_muc_ra.

        Tham so:
            df: bang du lieu da duoc lam sach.
            thu_muc_ra: thu muc luu ket qua da tao.

        Tra ve:
            Danh sach duong dan cac tep .png da luu, theo thu tu hinh 1 den 6.

        Ngoai le:
            LoiBieuDo: khi bang rong hoac thieu cot, du lieu khong du, hoac khong luu duoc hinh.
        """
        plt.switch_backend("Agg")
        if df.empty:
            raise LoiBieuDo("Bang du lieu rong.")
        cac_hinh = [
            self._ve_h1_pheu_du_lieu,
            self._ve_h2_co_cau_nutri_score_theo_nhom,
            self._ve_h3_chi_phi_a_e_theo_nhom,
            self._ve_h4_ty_so_theo_nhom,
            self._ve_h5_ty_so_e_tren_a,
            self._ve_h6_dinh_duong_a_e
        ]

        return [
            ham_ve(df, thu_muc_ra) for ham_ve in cac_hinh
        ]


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