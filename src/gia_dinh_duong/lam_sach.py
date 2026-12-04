"""Lam sach du lieu bang noi gia va san pham truoc khi phan tich."""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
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
        self._cau_hinh = cau_hinh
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
        muc = cau_hinh.muc("lam_sach")
        cot_dien_thieu = list(muc.get("cot_dien_thieu", []))
        bo_chuyen = ColumnTransformer(
            transformers=[
                ("dien_thieu", SimpleImputer(strategy="median"), cot_dien_thieu),
            ],
            remainder="passthrough",
            verbose_feature_names_out=False,
        )
        chuan_bi = Pipeline(steps=[("chuan_bi", bo_chuyen)])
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
    def chuan_chu(x: Any) -> Any:
        """Bo dau tieng Viet/Phap, dua ve chu thuong va xoa khoang trang thua.

        Tham so:
            x: gia tri dau vao can chuan hoa.

        Tra ve:
            Chuoi da chuan hoa neu x la chuoi, nguoc lai giu nguyen x.

        Ngoai le:
            Khong co.
        """
        if not isinstance(x, str):
            return x
        van_ban = x.replace("đ", "d").replace("Đ", "D")
        van_ban = unicodedata.normalize("NFD", van_ban)
        van_ban = "".join(ky_tu for ky_tu in van_ban if unicodedata.category(ky_tu) != "Mn")
        van_ban = unicodedata.normalize("NFC", van_ban).lower()
        return re.sub(r"\s+", " ", van_ban).strip()

    def _kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra cac cot bat buoc phai co trong bang dau vao."""
        khoa_trung = list(self._muc.get("khoa_trung", []))
        cot_chu = list(self._muc.get("cot_chu", []))
        cot_dien_thieu = list(self._muc.get("cot_dien_thieu", []))
        cot_khoang = list(self._muc.get("khoang_hop_le", {}).keys())
        cot_bat_buoc = {
            "id_gia",
            "loai",
            "ma_vach_chuan",
            "quoc_gia",
            "ngay",
            "gia",
            "khoi_luong",
            "don_vi_khoi_luong",
            "nutriscore",
            "nhan_danh_muc",
            "nang_luong_kcal_100g",
            "protein_100g",
            "duong_100g",
            *khoa_trung,
            *cot_chu,
            *cot_dien_thieu,
            *cot_khoang,
        }
        thieu = sorted(cot_bat_buoc - set(df.columns))
        if thieu:
            raise LoiLamSach(f"Bang du lieu thieu cac cot bat buoc: {thieu}")

    def _ghi_buoc(self, ten_buoc: str, df: pd.DataFrame) -> None:
        """Luu so dong sau moi buoc vao nhat ky va ghi log."""
        so_dong = len(df)
        self._nhat_ky.append((ten_buoc, so_dong))
        logger.info("Buoc %s: con %d dong", ten_buoc, so_dong)

    def _trich_nhom_hang(self, nhan: Any, cap: int) -> Any:
        """Lay the danh muc o vi tri cap tu danh sach nhan_danh_muc."""
        if not isinstance(nhan, (list, tuple, np.ndarray)) or len(nhan) == 0:
            return np.nan
        ds_the = [str(the).strip() for the in nhan if pd.notna(the) and str(the).strip()]
        if not ds_the:
            return np.nan
        ds_en = [the for the in ds_the if the.startswith("en:")]
        nguon = ds_en if ds_en else ds_the
        vi_tri = min(max(cap, 0), len(nguon) - 1)
        return nguon[vi_tri]

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien quy trinh 8 buoc lam sach tren bang noi.

        Tham so:
            df: bang du lieu sau buoc nap.

        Tra ve:
            Bang du lieu da lam sach, giu nguyen chi muc goc va co them cac cot dan xuat.

        Ngoai le:
            LoiLamSach: khi bang dau vao thieu cot bat buoc.
        """
        self._kiem_tra_cot(df)
        self._nhat_ky = []
        ket_qua = df.copy()

        # Buoc 1: Bo ban ghi trung theo id_gia va bo khoa_trung
        khoa_trung = list(self._muc.get("khoa_trung", []))
        ket_qua = ket_qua.drop_duplicates(subset=["id_gia"], keep="first")
        if khoa_trung:
            ket_qua = ket_qua.drop_duplicates(subset=khoa_trung, keep="first")
        self._ghi_buoc("bo_trung", ket_qua)

        # Buoc 2: Loc loai san pham, ma vach chuan va quoc gia
        loai_giu = self._muc.get("loai_giu", "PRODUCT")
        quoc_gia = self._muc.get("quoc_gia", "FR")
        ma_vach_hop_le = ket_qua["ma_vach_chuan"].notna() & (
            ket_qua["ma_vach_chuan"].astype(str).str.strip() != ""
        )
        ket_qua = ket_qua[
            (ket_qua["loai"] == loai_giu) & ma_vach_hop_le & (ket_qua["quoc_gia"] == quoc_gia)
        ].copy()
        self._ghi_buoc("loc_dieu_kien", ket_qua)

        # Buoc 3: Ep kieu ngay, gia, khoi_luong va bo dong ngay/gia khong hop le
        ket_qua["ngay"] = pd.to_datetime(ket_qua["ngay"], errors="coerce")
        ket_qua["gia"] = pd.to_numeric(ket_qua["gia"], errors="coerce")
        ket_qua["khoi_luong"] = pd.to_numeric(ket_qua["khoi_luong"], errors="coerce")
        ket_qua = ket_qua[
            ket_qua["ngay"].notna() & ket_qua["gia"].notna() & (ket_qua["gia"] > 0)
        ].copy()
        self._ghi_buoc("ep_kieu_va_loc_gia", ket_qua)

        # Buoc 4: Thay gia tri thieu an va chuan hoa nutriscore
        thieu_an = set(self._muc.get("gia_tri_thieu_an", []))
        for cot in ket_qua.columns:
            if pd.api.types.is_object_dtype(ket_qua[cot]) or pd.api.types.is_string_dtype(
                ket_qua[cot]
            ):
                ket_qua[cot] = ket_qua[cot].apply(
                    lambda v: np.nan if isinstance(v, str) and v.strip() in thieu_an else v
                )

        hang_hop_le = {
            str(h).lower() for h in self._muc.get("hang_nutriscore", ["a", "b", "c", "d", "e"])
        }
        nutri_chuan = ket_qua["nutriscore"].apply(
            lambda v: v.strip().lower() if isinstance(v, str) else np.nan
        )
        ket_qua["nutriscore"] = nutri_chuan.where(nutri_chuan.isin(hang_hop_le), np.nan)
        self._ghi_buoc("chuan_thieu_va_nutriscore", ket_qua)

        # Buoc 5: Chuan hoa chu o cot_chu
        cot_chu = list(self._muc.get("cot_chu", []))
        for cot in cot_chu:
            ket_qua[cot] = ket_qua[cot].apply(self.chuan_chu)
        self._ghi_buoc("chuan_hoa_chu", ket_qua)

        # Buoc 6: Dua chi so dinh duong ngoai khoang_hop_le ve NaN
        khoang_hop_le = self._muc.get("khoang_hop_le", {})
        for cot, gioi_han in khoang_hop_le.items():
            thap, cao = float(gioi_han[0]), float(gioi_han[1])
            so = pd.to_numeric(ket_qua[cot], errors="coerce")
            ket_qua[cot] = so.where((so >= thap) & (so <= cao), np.nan)
        self._ghi_buoc("loc_khoang_dinh_duong", ket_qua)

        # Buoc 7: Tao cac cot dan xuat
        don_vi_map = self._muc.get("don_vi_nhom_do", {"g": "kg", "ml": "lit"})
        don_vi_sach = ket_qua["don_vi_khoi_luong"].apply(
            lambda v: v.strip().lower() if isinstance(v, str) else np.nan
        )
        kl_hop_le = ket_qua["khoi_luong"].notna() & (ket_qua["khoi_luong"] > 0)
        nhom_do = don_vi_sach.map(don_vi_map)
        ket_qua["nhom_do"] = nhom_do.where(kl_hop_le, np.nan)

        co_the_tinh_kl = ket_qua["nhom_do"].notna() & kl_hop_le
        kl_an_toan = ket_qua["khoi_luong"].where(co_the_tinh_kl, np.nan)
        ket_qua["gia_chuan"] = ket_qua["gia"] / kl_an_toan * 1000.0

        cac_chi_so = [
            ("nang_luong_kcal_100g", "gia_100kcal", 100.0),
            ("protein_100g", "gia_10g_protein", 10.0),
            ("duong_100g", "gia_10g_duong", 10.0),
        ]
        for cot_nguon, cot_dich, he_so in cac_chi_so:
            tong_chat = ket_qua[cot_nguon] * kl_an_toan / 100.0
            tong_hop_le = tong_chat.where(tong_chat > 0, np.nan)
            ket_qua[cot_dich] = ket_qua["gia"] / tong_hop_le * he_so

        cap_danh_muc = int(self._muc.get("cap_danh_muc", 2))
        ket_qua["nhom_hang"] = ket_qua["nhan_danh_muc"].apply(
            lambda ds: self._trich_nhom_hang(ds, cap_danh_muc)
        )

        nguong_ngoai_lai = float(self._muc.get("nguong_ngoai_lai", 3.0))
        ngoai_lai = pd.Series(False, index=ket_qua.index, dtype=bool)
        for nhom in sorted(ket_qua["nhom_do"].dropna().unique()):
            mask = (ket_qua["nhom_do"] == nhom) & ket_qua["gia_chuan"].notna()
            if mask.sum() >= 2:
                gia_tri = ket_qua.loc[mask, ["gia_chuan"]].to_numpy(dtype=float)
                z_score = StandardScaler().fit_transform(gia_tri).ravel()
                ngoai_lai.loc[mask] = np.abs(z_score) > nguong_ngoai_lai
        ket_qua["ngoai_lai_gia"] = ngoai_lai
        self._ghi_buoc("tao_cot_dan_xuat", ket_qua)

        # Buoc 8: Dien thieu bang pipeline sklearn cho cot_dien_thieu
        cot_dien_thieu = list(self._muc.get("cot_dien_thieu", []))
        if cot_dien_thieu and len(ket_qua) > 0:
            cot_co_du_lieu = [c for c in cot_dien_thieu if ket_qua[c].notna().any()]
            if cot_co_du_lieu:
                bo_chuyen = ColumnTransformer(
                    transformers=[
                        ("dien_thieu", SimpleImputer(strategy="median"), cot_co_du_lieu),
                    ],
                    remainder="drop",
                )
                pipe = Pipeline(steps=[("chuan_bi", bo_chuyen)])
                ket_qua[cot_co_du_lieu] = pipe.fit_transform(ket_qua[cot_co_du_lieu])
        self._ghi_buoc("dien_thieu_pipeline", ket_qua)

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
            LoiLamSach: khi bang du lieu thieu cot can thiet de thong ke.
        """
        self._kiem_tra_cot(truoc)
        thieu_an = set(self._muc.get("gia_tri_thieu_an", []))

        so_thieu_an = 0
        for cot in truoc.columns:
            if pd.api.types.is_object_dtype(truoc[cot]) or pd.api.types.is_string_dtype(truoc[cot]):
                so_thieu_an += int(
                    truoc[cot].apply(lambda v: isinstance(v, str) and v.strip() in thieu_an).sum()
                )

        khoa_trung = list(self._muc.get("khoa_trung", []))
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

        cot_chu = list(self._muc.get("cot_chu", []))
        giam_khac_nhau = 0
        for cot in cot_chu:
            goc = truoc[cot].dropna()
            goc = goc[~goc.apply(lambda v: isinstance(v, str) and v.strip() in thieu_an)]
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
