"""Kiem thu bo lam sach (khong dung mang, khong doc data/)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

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


def _muc_lam_sach() -> dict[str, Any]:
    """Doc muc lam_sach tu cau_hinh.yaml de test khong cung gia tri nguong.

    Tham so:
        Khong co.

    Tra ve:
        Tu dien muc lam_sach tu cau hinh mac dinh.

    Ngoai le:
        Khong co.
    """
    return CauHinh.mac_dinh().muc("lam_sach")


class _CauHinhGia:
    """Cau hinh gia lap chi tra ve mot muc lam_sach cho truoc.

    Tham so:
        muc: tu dien muc lam_sach.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, muc: dict[str, Any]) -> None:
        """Luu muc lam_sach.

        Tham so:
            muc: tu dien muc lam_sach.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._muc = muc

    def muc(self, ten: str) -> dict[str, Any]:
        """Tra ve muc lam_sach da luu, bat ke ten muc.

        Tham so:
            ten: ten muc (bo qua).

        Tra ve:
            Tu dien muc lam_sach.

        Ngoai le:
            Khong co.
        """
        return self._muc


def test_loi_lam_sach_ke_thua_loi_do_an() -> None:
    """Kiem tra LoiLamSach la lop con cua LoiDoAn.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    assert issubclass(LoiLamSach, LoiDoAn)


# ---------- lam_sach ----------


def test_lam_sach_bang_thuong() -> None:
    """Kiem tra ca thuong: bo trung, giu chi muc goc, cot dan xuat va nutriscore dung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = lam_sach(_bang_mau())
    assert list(ket_qua.index) == [101, 103]
    # dong 101: 2.5 EUR cho 500 g; 500 kcal, 20 g protein, 50 g duong trong goi
    assert ket_qua.loc[101, "nhom_do"] == "kg"
    assert ket_qua.loc[101, "gia_chuan"] == pytest.approx(5.0)
    assert ket_qua.loc[101, "gia_100kcal"] == pytest.approx(0.5)
    assert ket_qua.loc[101, "gia_10g_protein"] == pytest.approx(1.25)
    assert ket_qua.loc[101, "gia_10g_duong"] == pytest.approx(0.5)
    assert ket_qua.loc[101, "nutriscore"] == "a"
    # dong 103: 4 EUR cho 1000 ml; duong 0 nen khong tinh duoc gia_10g_duong
    assert ket_qua.loc[103, "nhom_do"] == "lit"
    assert ket_qua.loc[103, "gia_chuan"] == pytest.approx(4.0)
    assert pd.isna(ket_qua.loc[103, "gia_10g_duong"])
    assert pd.isna(ket_qua.loc[103, "nutriscore"])  # "unknown" thanh NaN


def test_lam_sach_bang_rong_va_mot_dong() -> None:
    """Kiem tra ca bien: bang rong ra bang rong; bang mot dong khong bi danh dau ngoai lai.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    rong = lam_sach(_bang_mau().iloc[0:0].copy())
    assert len(rong) == 0
    assert "gia_chuan" in rong.columns

    mot = lam_sach(_bang_mau().iloc[[0]].copy())
    assert len(mot) == 1
    assert bool(mot["ngoai_lai_gia"].iloc[0]) is False


def test_lam_sach_dong_khong_hop_le() -> None:
    """Kiem tra ca bien: bo dong CATEGORY, thieu ma vach, sai quoc gia va gia khong hop le.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    mot = _bang_mau().iloc[[0]]
    cac_dong = [mot]
    cac_ghi_de = [
        {"loai": "CATEGORY"},
        {"ma_vach_chuan": None},
        {"quoc_gia": "DE"},
        {"gia": 0.0},
        {"gia": -1.0},
        {"gia": None},
    ]
    for thu_tu, ghi_de in enumerate(cac_ghi_de, start=1):
        # moi dong co ma vach rieng de khong bi bo o buoc bo trung
        thay_the = {"id_gia": 300 + thu_tu, "ma_vach_chuan": f"sp{thu_tu}", **ghi_de}
        cac_dong.append(mot.assign(**thay_the).set_axis([300 + thu_tu]))
    ket_qua = lam_sach(pd.concat(cac_dong))
    assert list(ket_qua.index) == [101]


@pytest.mark.parametrize("cot", ["gia", "ma_vach_chuan"])
def test_lam_sach_thieu_cot(cot: str) -> None:
    """Kiem tra lam_sach nem LoiLamSach khi bang dau vao thieu cot bat buoc.

    Tham so:
        cot: ten cot bi bo khoi bang dau vao.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiLamSach):
        lam_sach(_bang_mau().drop(columns=[cot]))


def test_lam_sach_bat_bien() -> None:
    """Kiem tra bat bien: khong sua bang dau vao va goi hai lan cho ket qua giong het nhau.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    goc = _bang_mau()
    ban_sao = goc.copy(deep=True)
    lan_mot = lam_sach(goc)
    assert goc.equals(ban_sao)
    assert lan_mot.equals(lam_sach(goc))


def test_lam_sach_chi_so_ngoai_khoang() -> None:
    """Kiem tra chi so dinh duong ngoai khoang hop le thanh NaN, keo theo gia tuong ung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[101, "nang_luong_kcal_100g"] = 14746.0
    ket_qua = lam_sach(bang)
    assert pd.isna(ket_qua.loc[101, "nang_luong_kcal_100g"])
    assert pd.isna(ket_qua.loc[101, "gia_100kcal"])
    assert ket_qua.loc[101, "protein_100g"] == pytest.approx(4.0)


def test_lam_sach_ngoai_lai_chi_danh_dau() -> None:
    """Kiem tra gia rat cao bi danh dau ngoai_lai_gia True nhung dong van con trong bang.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    mot = _bang_mau().iloc[[0]]
    cac_dong = [
        mot.assign(id_gia=1000 + i, ma_vach_chuan=f"sp{i}", gia=2.5 + 0.01 * i).set_axis([2000 + i])
        for i in range(30)
    ]
    dat = mot.assign(id_gia=9999, ma_vach_chuan="dat", gia=5000.0).set_axis([9999])
    ket_qua = lam_sach(pd.concat([*cac_dong, dat]))
    assert len(ket_qua) == 31
    assert bool(ket_qua.loc[9999, "ngoai_lai_gia"]) is True
    assert int(ket_qua["ngoai_lai_gia"].sum()) == 1


def test_lam_sach_dien_thieu_trung_vi() -> None:
    """Kiem tra cot phu duoc dien bang trung vi, cot cau hoi (nutriscore) khong duoc dien.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[103, "nutriscore"] = None
    ket_qua = lam_sach(bang)
    assert ket_qua.loc[103, "chat_beo_100g"] == pytest.approx(3.0)
    assert pd.isna(ket_qua.loc[103, "nutriscore"])


def test_lam_sach_nhom_hang_theo_cap_danh_muc() -> None:
    """Kiem tra nhom_hang lay the `en:` o cap_danh_muc (dem tu 1, doc tu cau hinh).

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cap = int(_muc_lam_sach()["cap_danh_muc"])
    bang = _bang_mau()
    bang.at[101, "nhan_danh_muc"] = [f"en:the{thu_tu}" for thu_tu in range(1, cap + 3)]
    assert lam_sach(bang).loc[101, "nhom_hang"] == f"en:the{cap}"


def test_lam_sach_nhom_hang_danh_sach_ngan_hon_cap() -> None:
    """Kiem tra ca bien: danh sach the ngan hon cap_danh_muc thi lay the `en:` cuoi.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cap = int(_muc_lam_sach()["cap_danh_muc"])
    bang = _bang_mau()
    bang.at[101, "nhan_danh_muc"] = [f"en:the{thu_tu}" for thu_tu in range(1, cap)] or ["en:the1"]
    ngan = bang.at[101, "nhan_danh_muc"]
    assert lam_sach(bang).loc[101, "nhom_hang"] == ngan[-1]


def test_lam_sach_nhom_hang_bo_qua_the_khong_phai_en() -> None:
    """Kiem tra ca bien: the khong phai `en:` bi bo qua; khong con the `en:` nao thi la NaN.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cap = int(_muc_lam_sach()["cap_danh_muc"])
    the_en = ["en:beverages", "en:waters"]
    bang = _bang_mau()
    bang.at[101, "nhan_danh_muc"] = ["fr:boissons", "fr:eaux"]
    bang.at[103, "nhan_danh_muc"] = ["fr:boissons", *the_en]
    ket_qua = lam_sach(bang)
    assert pd.isna(ket_qua.loc[101, "nhom_hang"])
    assert ket_qua.loc[103, "nhom_hang"] == the_en[min(cap, len(the_en)) - 1]


def test_lam_sach_nang_luong_duoi_nguong() -> None:
    """Kiem tra gia_100kcal la NaN khi nang luong duoi nang_luong_toi_thieu, bang nguong thi tinh.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    nguong = float(_muc_lam_sach()["nang_luong_toi_thieu"])
    bang = _bang_mau()
    bang.loc[101, "nang_luong_kcal_100g"] = nguong - 0.01
    duoi = lam_sach(bang)
    assert pd.isna(duoi.loc[101, "gia_100kcal"])
    # chi cot gia bi NaN, chi so nang luong goc van duoc giu
    assert duoi.loc[101, "nang_luong_kcal_100g"] == pytest.approx(nguong - 0.01)
    bang.loc[101, "nang_luong_kcal_100g"] = nguong
    assert lam_sach(bang).loc[101, "gia_100kcal"] > 0


@pytest.mark.parametrize(
    ("cot_nguon", "cot_gia", "khoa_nguong"),
    [
        ("protein_100g", "gia_10g_protein", "protein_toi_thieu"),
        ("duong_100g", "gia_10g_duong", "duong_toi_thieu"),
    ],
)
def test_lam_sach_protein_va_duong_duoi_nguong(
    cot_nguon: str, cot_gia: str, khoa_nguong: str
) -> None:
    """Kiem tra gia dinh duong la NaN khi duoi nguong toi thieu, bang nguong thi tinh.

    Tham so:
        cot_nguon: ten cot ham luong dinh duong.
        cot_gia: ten cot chi phi tuong ung.
        khoa_nguong: ten khoa nguong toi thieu trong cau hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    nguong = float(_muc_lam_sach()[khoa_nguong])
    bang = _bang_mau()
    bang.loc[101, cot_nguon] = nguong - 0.01
    duoi = lam_sach(bang)
    assert pd.isna(duoi.loc[101, cot_gia])
    assert duoi.loc[101, cot_nguon] == pytest.approx(nguong - 0.01)

    bang.loc[101, cot_nguon] = nguong
    assert lam_sach(bang).loc[101, cot_gia] > 0


def test_lam_sach_khoi_luong_bang_0_hoac_don_vi_la() -> None:
    """Kiem tra ca bien: khoi luong 0 hoac don vi khac g/ml khong bo dong, chi cot dan xuat la NaN.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[101, "khoi_luong"] = 0.0
    bang.loc[103, "don_vi_khoi_luong"] = "mmol/l"
    ket_qua = lam_sach(bang)
    assert list(ket_qua.index) == [101, 103]
    for dong in (101, 103):
        assert pd.isna(ket_qua.loc[dong, "nhom_do"])
        assert pd.isna(ket_qua.loc[dong, "gia_chuan"])
        assert pd.isna(ket_qua.loc[dong, "gia_100kcal"])


def test_lam_sach_chuan_hoa_chu_thuong_hieu_va_chuoi() -> None:
    """Kiem tra thuong_hieu va chuoi duoc bo dau, chu thuong, gop khoang trang sau khi lam sach.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = lam_sach(_bang_mau())
    assert ket_qua.loc[101, "thuong_hieu"] == "danone"
    assert ket_qua.loc[103, "thuong_hieu"] == "danone"
    assert ket_qua.loc[103, "chuoi"] == "carrefour"


def test_lam_sach_nutriscore_ngoai_hang_hop_le() -> None:
    """Kiem tra hang ngoai a-e thanh NaN, hang viet hoa hoac thua khoang trang duoc chuan hoa.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[101, "nutriscore"] = "z"
    bang.loc[103, "nutriscore"] = " E "
    ket_qua = lam_sach(bang)
    assert pd.isna(ket_qua.loc[101, "nutriscore"])
    assert ket_qua.loc[103, "nutriscore"] == "e"


def test_lam_sach_dien_thieu_dung_trung_vi() -> None:
    """Kiem tra o thieu duoc dien bang trung vi (khong phai trung binh) cua cot.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    mot = _bang_mau().iloc[[0]]
    gia_tri = [1.0, 2.0, 9.0, np.nan]
    cac_dong = [
        mot.assign(id_gia=500 + i, ma_vach_chuan=f"sp{i}", chat_beo_100g=v).set_axis([500 + i])
        for i, v in enumerate(gia_tri)
    ]
    ket_qua = lam_sach(pd.concat(cac_dong))
    assert ket_qua.loc[503, "chat_beo_100g"] == pytest.approx(2.0)


def test_lam_sach_cot_dien_thieu_toan_nan() -> None:
    """Kiem tra ca bien: cot can dien thieu ma toan NaN thi giu nguyen NaN, khong gay loi.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang["muoi_100g"] = np.nan
    ket_qua = lam_sach(bang)
    assert ket_qua["muoi_100g"].isna().all()


@pytest.mark.parametrize(
    "khoa",
    [
        "nang_luong_toi_thieu",
        "protein_toi_thieu",
        "duong_toi_thieu",
        "quoc_gia",
        "cap_danh_muc",
    ],
)
def test_lam_sach_thieu_khoa_cau_hinh(khoa: str) -> None:
    """Kiem tra lam_sach nem LoiLamSach khi muc lam_sach thieu mot khoa cau hinh.

    Tham so:
        khoa: ten khoa bi bo khoi cau hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    muc = dict(_muc_lam_sach())
    del muc[khoa]
    with pytest.raises(LoiLamSach):
        BoLamSach.tu_cau_hinh(_CauHinhGia(muc)).lam_sach(_bang_mau())


def test_lam_sach_cap_danh_muc_khong_hop_le() -> None:
    """Kiem tra ca bien: cap_danh_muc nho hon 1 thi nem LoiLamSach.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    muc = {**_muc_lam_sach(), "cap_danh_muc": 0}
    with pytest.raises(LoiLamSach):
        BoLamSach.tu_cau_hinh(_CauHinhGia(muc)).lam_sach(_bang_mau())


# ---------- thong_ke_lam_sach ----------


def test_thong_ke_lam_sach_bang_thuong() -> None:
    """Kiem tra ca thuong: thong_ke_lam_sach tra ve dung bon khoa so nguyen va gia tri dung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    truoc = _bang_mau()
    tk = thong_ke_lam_sach(truoc, lam_sach(truoc))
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


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Kiem tra ca bien: thong_ke_lam_sach tren bang rong tra ve bon so 0.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    rong = _bang_mau().iloc[0:0]
    assert thong_ke_lam_sach(rong, rong) == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


@pytest.mark.parametrize("cot", ["gia", "ma_vach_chuan"])
def test_thong_ke_lam_sach_thieu_cot(cot: str) -> None:
    """Kiem tra thong_ke_lam_sach nem LoiLamSach khi bang thieu cot bat buoc.

    Tham so:
        cot: ten cot bi bo khoi bang dau vao.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang_thieu = _bang_mau().drop(columns=[cot])
    with pytest.raises(LoiLamSach):
        thong_ke_lam_sach(bang_thieu, bang_thieu)


def test_thong_ke_lam_sach_trung_theo_bo_khoa() -> None:
    """Kiem tra hai dong khac id_gia nhung cung bo khoa duoc dem la mot ban ghi trung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    mot = _bang_mau().iloc[[0]]
    truoc = pd.concat([mot, mot.assign(id_gia=99).set_axis([999])])
    sau = lam_sach(truoc)
    assert thong_ke_lam_sach(truoc, sau)["ban_ghi_trung"] == 1
    assert len(sau) == 1


def test_thong_ke_lam_sach_dem_kieu_sai() -> None:
    """Kiem tra kieu_sai dem o co gia tri nhung khong ep duoc ve kieu ngay hoac so.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    truoc = _bang_mau().astype({"gia": object})
    truoc.loc[101, "gia"] = "abc"
    truoc.loc[103, "ngay"] = "khong-phai-ngay"
    assert thong_ke_lam_sach(truoc, truoc)["kieu_sai"] == 2


# ---------- cac thanh phan phu ----------


def test_chuan_chu_co_dau_va_khong_phai_chuoi() -> None:
    """Kiem tra chuan_chu bo dau, doi chu thuong, gop khoang trang va giu nguyen gia tri khac.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    assert BoLamSach.chuan_chu("  Nestlé   ĐÀ ") == "nestle da"
    assert BoLamSach.chuan_chu(None) is None
    assert BoLamSach.chuan_chu(5) == 5
    assert np.isnan(BoLamSach.chuan_chu(np.nan))


def test_bo_lam_sach_nhat_ky() -> None:
    """Kiem tra nhat_ky co du buoc, so dong giam dan dung (5 dong vao, 2 dong ra).

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bo_lam_sach = BoLamSach.tu_cau_hinh(CauHinh.mac_dinh())
    bo_lam_sach.lam_sach(_bang_mau())
    so_dong = [n for _, n in bo_lam_sach.nhat_ky]
    assert so_dong[0] == 4  # sau bo trung (id_gia trung 1 dong)
    assert so_dong[-1] == 2
    assert so_dong == sorted(so_dong, reverse=True)
