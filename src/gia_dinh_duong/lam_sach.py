"""Lam sach du lieu bang noi gia va san pham truoc khi phan tich."""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .cau_hinh import CauHinh
from .lop_co_so import LoiLamSach

logger = logging.getLogger(__name__)


class BoLamSach:
    """Bo lam sach du lieu bang noi theo cau hinh cua do an.

    Tham so:
        chuan_bi: pipeline sklearn dung de dien thieu cac cot dinh duong phu.
        cau_hinh: doi tuong cau hinh cua do an.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, chuan_bi: Pipeline, cau_hinh: CauHinh) -> None:
        """Khoi tao bo lam sach voi pipeline chuan bi va cau hinh.

        Tham so:
            chuan_bi: pipeline sklearn chuan bi du lieu.
            cau_hinh: doi tuong cau hinh da kiem tra.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._chuan_bi = chuan_bi
        self._muc = cau_hinh.muc("lam_sach")
        self._nhat_ky: list[tuple[str, int]] = []

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> BoLamSach:
        """Tao BoLamSach tu doi tuong CauHinh.

        Tham so:
            cau_hinh: doi tuong cau hinh da kiem tra.

        Tra ve:
            Doi tuong BoLamSach da dung san pipeline dien thieu.

        Ngoai le:
            Khong co.
        """
        chuan_bi = Pipeline(steps=[("dien_trung_vi", SimpleImputer(strategy="median"))])
        return cls(chuan_bi=chuan_bi, cau_hinh=cau_hinh)

    @property
    def nhat_ky(self) -> list[tuple[str, int]]:
        """Danh sach (ten_buoc, so_dong_sau_buoc) cua lan lam sach gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Ban sao danh sach cac cap (ten buoc, so dong).

        Ngoai le:
            Khong co.
        """
        return list(self._nhat_ky)

    @staticmethod
    def chuan_chu(van_ban: Any) -> Any:
        """Bo dau tieng Viet/Phap, dua ve chu thuong va xoa khoang trang thua.

        Tham so:
            van_ban: gia tri dau vao can chuan hoa.

        Tra ve:
            Chuoi da chuan hoa neu van_ban la chuoi, nguoc lai giu nguyen.

        Ngoai le:
            Khong co.
        """
        if not isinstance(van_ban, str):
            return van_ban
        chuoi = van_ban.replace("đ", "d").replace("Đ", "D")
        chuoi = unicodedata.normalize("NFD", chuoi)
        chuoi = "".join(ky_tu for ky_tu in chuoi if unicodedata.category(ky_tu) != "Mn")
        chuoi = unicodedata.normalize("NFC", chuoi).lower()
        return re.sub(r"\s+", " ", chuoi).strip()

    def _lay(self, khoa: str) -> Any:
        """Lay mot khoa cua muc lam_sach; thieu khoa thi nem LoiLamSach."""
        if khoa not in self._muc:
            raise LoiLamSach(f"Cau hinh lam_sach thieu khoa: {khoa}")
        return self._muc[khoa]

    def _kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra cac cot bat buoc phai co trong bang dau vao."""
        cot_bat_buoc = {
            "id_gia",
            "loai",
            "ma_vach_chuan",
            "quoc_gia",
            "ngay",
            "gia",
            "don_vi_gia",
            "khoi_luong",
            "don_vi_khoi_luong",
            "nutriscore",
            "nhan_danh_muc",
            "nang_luong_kcal_100g",
            "protein_100g",
            "duong_100g",
            *self._lay("khoa_trung"),
            *self._lay("cot_chu"),
            *self._lay("cot_dien_thieu"),
            *self._lay("khoang_hop_le"),
        }
        thieu = sorted(cot_bat_buoc - set(df.columns))
        if thieu:
            raise LoiLamSach(f"Bang du lieu thieu cac cot bat buoc: {thieu}")

    def _ghi_buoc(self, ten_buoc: str, df: pd.DataFrame) -> None:
        """Luu so dong sau moi buoc vao nhat ky va ghi log."""
        so_dong = len(df)
        self._nhat_ky.append((ten_buoc, so_dong))
        logger.info("Buoc %s: con %d dong", ten_buoc, so_dong)

    def _trich_nhom_hang(self, danh_sach: Any, cap: int, tien_to: str) -> Any:
        """Lay the co tien to tien_to o cap cap (tu 1; ngan hon thi lay the cuoi)."""
        if not isinstance(danh_sach, (list, tuple, np.ndarray)) or len(danh_sach) == 0:
            return np.nan
        cac_the = [str(the).strip() for the in danh_sach if pd.notna(the) and str(the).strip()]
        the_tieng_anh = [the for the in cac_the if the.startswith(tien_to)]
        if not the_tieng_anh:
            return np.nan
        vi_tri = min(max(cap - 1, 0), len(the_tieng_anh) - 1)
        return the_tieng_anh[vi_tri]

    def _buoc_1_bo_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 1: Bo ban ghi trung theo id_gia va to hop khoa_trung."""
        khoa_trung = list(self._lay("khoa_trung"))
        ket_qua = df.drop_duplicates(subset=["id_gia"], keep="first")
        if khoa_trung:
            ket_qua = ket_qua.drop_duplicates(subset=khoa_trung, keep="first")
        return ket_qua

    def _buoc_2_loc_dieu_kien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 2: Loc loai san pham, ma vach chuan hop le, quoc gia va don vi gia."""
        loai_giu = self._lay("loai_giu")
        quoc_gia = self._lay("quoc_gia")
        don_vi_loai_cfg = self._lay("don_vi_gia_loai")
        if isinstance(don_vi_loai_cfg, str):
            ds_don_vi_loai = {don_vi_loai_cfg.strip().upper()}
        else:
            ds_don_vi_loai = {str(dv).strip().upper() for dv in don_vi_loai_cfg}

        ma_vach_hop_le = df["ma_vach_chuan"].notna() & (
            df["ma_vach_chuan"].astype(str).str.strip() != ""
        )
        don_vi_gia_sach = df["don_vi_gia"].apply(
            lambda gia_tri: gia_tri.strip().upper() if isinstance(gia_tri, str) else ""
        )
        don_vi_gia_hop_le = ~don_vi_gia_sach.isin(ds_don_vi_loai)
        return df[
            (df["loai"] == loai_giu)
            & ma_vach_hop_le
            & (df["quoc_gia"] == quoc_gia)
            & don_vi_gia_hop_le
        ].copy()

    def _buoc_3_ep_kieu_va_loc_gia(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 3: Ep kieu ngay, gia, khoi_luong; bo dong ngay/gia khong hop le.

        khoi_luong <= 0 duoc dua ve NaN (khong bo dong) de cac cot dan xuat
        theo khoi_luong tro thanh NaN thay vi chia cho 0.
        """
        ket_qua = df.copy()
        ket_qua["ngay"] = pd.to_datetime(ket_qua["ngay"], errors="coerce")
        ket_qua["gia"] = pd.to_numeric(ket_qua["gia"], errors="coerce")
        khoi_luong = pd.to_numeric(ket_qua["khoi_luong"], errors="coerce")
        ket_qua["khoi_luong"] = khoi_luong.where(khoi_luong > 0, np.nan)
        return ket_qua[
            ket_qua["ngay"].notna() & ket_qua["gia"].notna() & (ket_qua["gia"] > 0)
        ].copy()

    def _buoc_4_chuan_thieu_va_nutriscore(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 4: Thay gia tri thieu an thanh NaN va chuan hoa nutriscore."""
        ket_qua = df.copy()
        thieu_an = set(self._lay("gia_tri_thieu_an"))
        for cot in ket_qua.columns:
            la_cot_chu = pd.api.types.is_object_dtype(ket_qua[cot]) or pd.api.types.is_string_dtype(
                ket_qua[cot]
            )
            if la_cot_chu:
                ket_qua[cot] = ket_qua[cot].apply(
                    lambda gia_tri: (
                        np.nan
                        if isinstance(gia_tri, str) and gia_tri.strip() in thieu_an
                        else gia_tri
                    )
                )

        hang_hop_le = {str(hang).lower() for hang in self._lay("hang_nutriscore")}
        hang_chuan = ket_qua["nutriscore"].apply(
            lambda gia_tri: gia_tri.strip().lower() if isinstance(gia_tri, str) else np.nan
        )
        ket_qua["nutriscore"] = hang_chuan.where(hang_chuan.isin(hang_hop_le), np.nan)
        return ket_qua

    def _buoc_5_chuan_hoa_chu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 5: Chuan hoa van ban (bo dau, chu thuong, xoa khoang trang) o cot_chu."""
        ket_qua = df.copy()
        for cot in self._lay("cot_chu"):
            ket_qua[cot] = ket_qua[cot].apply(self.chuan_chu)
        return ket_qua

    def _buoc_6_loc_khoang_dinh_duong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 6: Dua chi so dinh duong nam ngoai khoang_hop_le ve NaN."""
        ket_qua = df.copy()
        for cot, gioi_han in self._lay("khoang_hop_le").items():
            thap, cao = float(gioi_han[0]), float(gioi_han[1])
            chi_so = pd.to_numeric(ket_qua[cot], errors="coerce")
            ket_qua[cot] = chi_so.where((chi_so >= thap) & (chi_so <= cao), np.nan)
        return ket_qua

    def _tinh_gia_chuan(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
        """Tao cot nhom_do, gia_chuan va tra ve chuoi khoi_luong_an_toan."""
        ket_qua = df.copy()
        bang_don_vi = self._lay("don_vi_nhom_do")
        don_vi_sach = ket_qua["don_vi_khoi_luong"].apply(
            lambda gia_tri: gia_tri.strip().lower() if isinstance(gia_tri, str) else np.nan
        )
        khoi_luong_hop_le = ket_qua["khoi_luong"].notna() & (ket_qua["khoi_luong"] > 0)
        nhom_do = don_vi_sach.map(bang_don_vi)
        ket_qua["nhom_do"] = nhom_do.where(khoi_luong_hop_le, np.nan)

        co_the_tinh_khoi_luong = ket_qua["nhom_do"].notna() & khoi_luong_hop_le
        khoi_luong_an_toan = ket_qua["khoi_luong"].where(co_the_tinh_khoi_luong, np.nan)
        ket_qua["gia_chuan"] = ket_qua["gia"] / khoi_luong_an_toan * 1000.0
        return ket_qua, khoi_luong_an_toan

    def _tinh_chi_phi_dinh_duong(
        self, df: pd.DataFrame, khoi_luong_an_toan: pd.Series
    ) -> pd.DataFrame:
        """Tao 3 cot chi phi dinh duong sau khi ap nguong toi thieu."""
        ket_qua = df.copy()
        cau_hinh_dinh_duong = [
            (
                "nang_luong_kcal_100g",
                "gia_100kcal",
                100.0,
                float(self._lay("nang_luong_toi_thieu")),
            ),
            ("protein_100g", "gia_10g_protein", 10.0, float(self._lay("protein_toi_thieu"))),
            ("duong_100g", "gia_10g_duong", 10.0, float(self._lay("duong_toi_thieu"))),
        ]
        for cot_nguon, cot_dich, he_so, nguong in cau_hinh_dinh_duong:
            chi_so_hop_le = ket_qua[cot_nguon].where(ket_qua[cot_nguon] >= nguong, np.nan)
            tong_chat = chi_so_hop_le * khoi_luong_an_toan / 100.0
            tong_hop_le = tong_chat.where(tong_chat > 0, np.nan)
            ket_qua[cot_dich] = ket_qua["gia"] / tong_hop_le * he_so
        return ket_qua

    def _gan_nhom_hang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tao cot nhom_hang tu nhan_danh_muc theo cap_danh_muc."""
        ket_qua = df.copy()
        cap_danh_muc = int(self._lay("cap_danh_muc"))
        if cap_danh_muc < 1:
            raise LoiLamSach("cap_danh_muc phai lon hon hoac bang 1 (cap 1 la the dau tien)")
        tien_to = str(self._lay("tien_to_danh_muc"))
        ket_qua["nhom_hang"] = ket_qua["nhan_danh_muc"].apply(
            lambda danh_sach: self._trich_nhom_hang(danh_sach, cap_danh_muc, tien_to)
        )
        return ket_qua

    def _danh_dau_ngoai_lai(self, df: pd.DataFrame) -> pd.DataFrame:
        """Danh dau ngoai_lai_gia bang StandardScaler theo tung nhom_do."""
        ket_qua = df.copy()
        nguong_ngoai_lai = float(self._lay("nguong_ngoai_lai"))
        ngoai_lai = pd.Series(False, index=ket_qua.index, dtype=bool)
        for nhom in sorted(ket_qua["nhom_do"].dropna().unique()):
            dong_nhom = (ket_qua["nhom_do"] == nhom) & ket_qua["gia_chuan"].notna()
            if dong_nhom.sum() >= 2:
                gia_tri = ket_qua.loc[dong_nhom, ["gia_chuan"]].to_numpy(dtype=float)
                diem_chuan = StandardScaler().fit_transform(gia_tri).ravel()
                ngoai_lai.loc[dong_nhom] = np.abs(diem_chuan) > nguong_ngoai_lai
        ket_qua["ngoai_lai_gia"] = ngoai_lai
        return ket_qua

    def _buoc_7_tao_cot_dan_xuat(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 7: Tao 7 cot dan xuat va danh dau ngoai lai gia theo tung nhom_do."""
        ket_qua, khoi_luong_an_toan = self._tinh_gia_chuan(df)
        ket_qua = self._tinh_chi_phi_dinh_duong(ket_qua, khoi_luong_an_toan)
        ket_qua = self._gan_nhom_hang(ket_qua)
        return self._danh_dau_ngoai_lai(ket_qua)

    def _buoc_8_dien_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 8: Dien thieu bang pipeline sklearn cho cot_dien_thieu."""
        ket_qua = df.copy()
        cot_dien_thieu = list(self._lay("cot_dien_thieu"))
        cot_co_du_lieu = [cot for cot in cot_dien_thieu if ket_qua[cot].notna().any()]
        if cot_co_du_lieu and len(ket_qua) > 0:
            ket_qua[cot_co_du_lieu] = clone(self._chuan_bi).fit_transform(ket_qua[cot_co_du_lieu])
        return ket_qua

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien quy trinh 8 buoc lam sach tren bang noi.

        Tham so:
            df: bang du lieu sau buoc nap.

        Tra ve:
            Bang du lieu da lam sach, giu nguyen chi muc goc va co them cac cot dan xuat.

        Ngoai le:
            LoiLamSach: khi bang dau vao thieu cot bat buoc hoac cau hinh thieu khoa.
        """
        self._kiem_tra_cot(df)
        self._nhat_ky = []
        cac_buoc = [
            ("bo_trung", self._buoc_1_bo_trung),
            ("loc_dieu_kien", self._buoc_2_loc_dieu_kien),
            ("ep_kieu_va_loc_gia", self._buoc_3_ep_kieu_va_loc_gia),
            ("chuan_thieu_va_nutriscore", self._buoc_4_chuan_thieu_va_nutriscore),
            ("chuan_hoa_chu", self._buoc_5_chuan_hoa_chu),
            ("loc_khoang_dinh_duong", self._buoc_6_loc_khoang_dinh_duong),
            ("tao_cot_dan_xuat", self._buoc_7_tao_cot_dan_xuat),
            ("dien_thieu_pipeline", self._buoc_8_dien_thieu),
        ]
        ket_qua = df.copy()
        for ten_buoc, ham_buoc in cac_buoc:
            ket_qua = ham_buoc(ket_qua)
            self._ghi_buoc(ten_buoc, ket_qua)
        return ket_qua

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tinh bon chi so thong ke chat luong du lieu truoc va sau khi lam sach.

        Tham so:
            truoc: bang du lieu goc truoc khi lam sach.
            sau: bang du lieu da qua ham lam_sach.

        Tra ve:
            Tu dien gom 4 khoa so nguyen: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            LoiLamSach: khi bang du lieu thieu cot can thiet hoac cau hinh thieu khoa.
        """
        self._kiem_tra_cot(truoc)
        thieu_an = set(self._lay("gia_tri_thieu_an"))

        so_thieu_an = 0
        for cot in truoc.columns:
            la_cot_chu = pd.api.types.is_object_dtype(truoc[cot]) or pd.api.types.is_string_dtype(
                truoc[cot]
            )
            if la_cot_chu:
                mat_na = truoc[cot].apply(
                    lambda gia_tri: isinstance(gia_tri, str) and gia_tri.strip() in thieu_an
                )
                so_thieu_an += int(mat_na.astype(bool).sum())

        khoa_trung = list(self._lay("khoa_trung"))
        trung_id = truoc.duplicated(subset=["id_gia"], keep="first")
        giu_sau_id = truoc[~trung_id]
        if khoa_trung:
            trung_khoa = giu_sau_id.duplicated(subset=khoa_trung, keep="first")
            so_trung = int(trung_id.sum() + trung_khoa.sum())
        else:
            so_trung = int(trung_id.sum())

        kieu_sai = 0
        ngay_ep = pd.to_datetime(truoc["ngay"], errors="coerce")
        kieu_sai += int((truoc["ngay"].notna() & ngay_ep.isna()).sum())
        for cot_so in ("gia", "khoi_luong"):
            so_ep = pd.to_numeric(truoc[cot_so], errors="coerce")
            kieu_sai += int((truoc[cot_so].notna() & so_ep.isna()).sum())

        giam_khac_nhau = 0
        for cot in self._lay("cot_chu"):
            goc = truoc[cot].dropna()
            mat_na = goc.apply(
                lambda gia_tri: isinstance(gia_tri, str) and gia_tri.strip() in thieu_an
            )
            goc = goc[~mat_na.astype(bool)]
            truoc_n = int(goc.nunique())
            sau_n = int(goc.apply(self.chuan_chu).nunique())
            giam_khac_nhau += max(0, truoc_n - sau_n)

        return {
            "gia_tri_thieu": int(so_thieu_an),
            "ban_ghi_trung": int(so_trung),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": int(giam_khac_nhau),
        }


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang noi gia va san pham theo cau hinh mac dinh.

    Tham so:
        df: bang du lieu sau buoc nap.

    Tra ve:
        Bang du lieu da lam sach, giu nguyen chi muc goc.

    Ngoai le:
        LoiLamSach: khi bang dau vao thieu cot bat buoc.
    """
    return BoLamSach.tu_cau_hinh(CauHinh.mac_dinh()).lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tinh thong ke so o thieu an, ban ghi trung, kieu sai va chuan hoa chu.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom 4 khoa so nguyen thong ke qua trinh lam sach.

    Ngoai le:
        LoiLamSach: khi bang du lieu thieu cot bat buoc.
    """
    return BoLamSach.tu_cau_hinh(CauHinh.mac_dinh()).thong_ke(truoc, sau)
