"""Kiem thu bo lam sach (khong dung mang, khong doc data/)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gia_dinh_duong.cau_hinh import CauHinh
from gia_dinh_duong.lam_sach import BoLamSach, lam_sach, thong_ke_lam_sach
from gia_dinh_duong.lop_co_so import LoiDoAn, LoiLamSach


def _bang_mau() -> pd.DataFrame:
    """Tao bang du lieu gia lap nho de kiem thu lam sach.

    Tham so:
        Khong co.

    Tra ve:
        DataFrame mau gom cac cot bat buoc.

    Ngoai le:
        Khong co.
    """
    return pd.DataFrame(
        {
            "id_gia": [1, 1, 2, 3, 4],
            "id_cua_hang": [10, 10, 11, 12, 13],
            "ngay": ["2025-03-01", "2025-03-01", "2025-03-02", "2025-03-03", "2025-03-04"],
            "loai": ["PRODUCT", "PRODUCT", "PRODUCT", "PRODUCT", "CATEGORY"],
            "ma_vach_chuan": ["12345", "12345", "67890", "11111", "22222"],
            "quoc_gia": ["FR", "FR", "FR", "FR", "FR"],
            "gia": [2.5, 2.5, 4.0, 0.0, 3.0],
            "khoi_luong": [500.0, 500.0, 1000.0, 250.0, 500.0],
            "don_vi_khoi_luong": ["g", "g", "ml", "g", "g"],
            "nutriscore": ["A", "A", "unknown", "e", "b"],
            "thuong_hieu": ["  Danone ", "  Danone ", "DANONE", "Nestlé", "Lidl"],
            "chuoi": ["Carrefour", "Carrefour", "carrefour ", "Auchan", "Lidl"],
            "nhan_danh_muc": [
                ["en:dairies", "en:yogurts"],
                ["en:dairies", "en:yogurts"],
                ["en:beverages"],
                ["en:snacks", "en:biscuits"],
                ["en:fruits"],
            ],
            "nang_luong_kcal_100g": [100.0, 100.0, 50.0, 450.0, 60.0],
            "chat_beo_100g": [3.0, 3.0, np.nan, 20.0, 0.5],
            "chat_beo_bao_hoa_100g": [2.0, 2.0, 0.0, 10.0, 0.1],
            "carbohydrate_100g": [12.0, 12.0, 10.0, 60.0, 14.0],
            "duong_100g": [10.0, 10.0, 0.0, 30.0, 12.0],
            "protein_100g": [4.0, 4.0, 0.0, 6.0, 1.0],
            "muoi_100g": [0.1, 0.1, 0.05, 0.8, 0.01],
        },
        index=[101, 102, 103, 104, 105],
    )


def test_lop_loi_ke_thua() -> None:
    """Kiem tra LoiLamSach la lop con cua LoiDoAn.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    assert issubclass(LoiLamSach, LoiDoAn)


def test_khong_sua_bang_goc_va_bat_bien() -> None:
    """Kiem tra lam_sach khong sua df dau vao, giu index va cho ket qua giong nhau khi goi 2 lan.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    goc = _bang_mau()
    ban_sao = goc.copy(deep=True)
    ket_qua_1 = lam_sach(goc)
    ket_qua_2 = lam_sach(goc)

    assert goc.equals(ban_sao)
    assert ket_qua_1.equals(ket_qua_2)
    assert list(ket_qua_1.index) == [101, 103]
    assert pd.isna(ket_qua_1.loc[103, "gia_10g_duong"])
    assert ket_qua_1.loc[103, "nhom_hang"] == "en:beverages"
    assert ket_qua_1.loc[101, "nhom_hang"] == "en:yogurts"


def test_thong_ke_lam_sach_bon_khoa() -> None:
    """Kiem tra thong_ke_lam_sach tra ve dung bon khoa so nguyen.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    truoc = _bang_mau()
    sau = lam_sach(truoc)
    tk = thong_ke_lam_sach(truoc, sau)

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) for v in tk.values())
    assert tk["ban_ghi_trung"] == 1
    assert tk["gia_tri_thieu"] == 1
    assert tk["danh_muc_chuan_hoa"] == 2


def test_ca_bien_bang_rong_va_mot_dong() -> None:
    """Kiem tra ca bien voi bang rong va bang chi co mot dong hop le.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang_mot_dong = _bang_mau().iloc[[0]].copy()
    ket_qua_1 = lam_sach(bang_mot_dong)
    assert len(ket_qua_1) == 1
    assert bool(ket_qua_1["ngoai_lai_gia"].iloc[0]) is False

    bang_rong = _bang_mau().iloc[0:0].copy()
    ket_qua_rong = lam_sach(bang_rong)
    assert len(ket_qua_rong) == 0


def test_thieu_cot_nem_loi_lam_sach() -> None:
    """Kiem tra nem LoiLamSach khi bang dau vao thieu cot bat buoc.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bo_lam_sach = BoLamSach.tu_cau_hinh(CauHinh.mac_dinh())
    bang_thieu = _bang_mau().drop(columns=["gia"])
    with pytest.raises(LoiLamSach):
        bo_lam_sach.lam_sach(bang_thieu)
