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
from gia_dinh_duong.nap import nap_du_lieu

MAU = Path(__file__).resolve().parent / "du_lieu_mau"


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
            "don_vi_gia": [np.nan, np.nan, "UNIT", np.nan, np.nan],
            "ma_vach_chuan": ["12345", "12345", "67890", "11111", "22222"],
            "quoc_gia": ["FR", "FR", "FR", "FR", "FR"],
            "gia": [2.5, 2.5, 4.0, 0.0, 3.0],
            "khoi_luong": [500.0, 500.0, 1000.0, 250.0, 500.0],
            "don_vi_khoi_luong": ["g", "g", "ml", "g", "g"],
            "sp_nutriscore": ["A", "A", "unknown", "e", "b"],
            "sp_pnns_1": [
                "Milk and dairy products",
                "Milk and dairy products",
                "Beverages",
                "Sugary snacks",
                "Fruits and vegetables",
            ],
            "sp_pnns_2": [
                "Milk and yogurt",
                "Milk and yogurt",
                "Waters and flavored waters",
                "Biscuits and cakes",
                "Fruits",
            ],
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
    """Kiem tra ca thuong: bo trung, giu chi muc goc, cot dan xuat,
        hang Nutri-Score va nhom hang dung.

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
    cot_hang = _muc_lam_sach()["cot_hang"]
    assert ket_qua.loc[101, cot_hang] == "a"
    assert ket_qua.loc[101, "nhom_hang"] == "Milk and yogurt"
    # dong 103: 4 EUR cho 1000 ml; duong 0 nen khong tinh duoc gia_10g_duong
    assert ket_qua.loc[103, "nhom_do"] == "lit"
    assert ket_qua.loc[103, "gia_chuan"] == pytest.approx(4.0)
    assert pd.isna(ket_qua.loc[103, "gia_10g_duong"])
    assert pd.isna(ket_qua.loc[103, cot_hang])  # "unknown" thanh NaN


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
    """Kiem tra ca bien: bo dong CATEGORY, thieu ma vach, sai quoc gia, gia khong hop le, KILOGRAM.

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
        {"don_vi_gia": "KILOGRAM"},
    ]
    for thu_tu, ghi_de in enumerate(cac_ghi_de, start=1):
        # moi dong co ma vach rieng de khong bi bo o buoc bo trung
        thay_the = {"id_gia": 300 + thu_tu, "ma_vach_chuan": f"sp{thu_tu}", **ghi_de}
        cac_dong.append(mot.assign(**thay_the).set_axis([300 + thu_tu]))
    ket_qua = lam_sach(pd.concat(cac_dong))
    assert list(ket_qua.index) == [101]


def test_lam_sach_ngay_sai_dinh_dang_bi_loai() -> None:
    """Kiem tra ngay khong dung dang %Y-%m-%d bi loai o buoc 3 va duoc dem vao kieu_sai.

    Ngay "02/03/2025" doc duoc theo hai nghia (2/3 hoac 3/2); khai format thi dong nay
    thanh NaT va bi loai thay vi bi doan sai.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[103, "ngay"] = "02/03/2025"
    ket_qua = lam_sach(bang)
    assert list(ket_qua.index) == [101]
    assert thong_ke_lam_sach(bang, ket_qua)["kieu_sai"] == 1


@pytest.mark.parametrize("cot", ["gia", "ma_vach_chuan", "don_vi_gia"])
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
    dong_gia_cao = mot.assign(id_gia=9999, ma_vach_chuan="dat", gia=5000.0).set_axis([9999])
    ket_qua = lam_sach(pd.concat([*cac_dong, dong_gia_cao]))
    assert len(ket_qua) == 31
    assert bool(ket_qua.loc[9999, "ngoai_lai_gia"]) is True
    assert int(ket_qua["ngoai_lai_gia"].sum()) == 1


def test_lam_sach_ngoai_lai_nhom_nho_khong_gan_co() -> None:
    """Kiem tra ca bien: nhom it hon nhom_toi_thieu_ngoai_lai dong thi khong gan co, du gia rat cao.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    so_dong = int(_muc_lam_sach()["nhom_toi_thieu_ngoai_lai"]) - 2
    mot = _bang_mau().iloc[[0]]
    cac_dong = [
        mot.assign(id_gia=1000 + i, ma_vach_chuan=f"sp{i}", gia=2.5 + 0.01 * i).set_axis([2000 + i])
        for i in range(so_dong)
    ]
    dong_gia_cao = mot.assign(id_gia=9999, ma_vach_chuan="dat", gia=5000.0).set_axis([9999])
    ket_qua = lam_sach(pd.concat([*cac_dong, dong_gia_cao]))
    assert not ket_qua["ngoai_lai_gia"].any()


def test_lam_sach_ngoai_lai_tinh_trong_tung_nhom_hang() -> None:
    """Kiem tra gia cao binh thuong cua mot nhom hang khong bi so voi nhom hang re hon.

    Neu tinh chung, 10 dong nhom dat (1/16 so dong, gia gap 100 lan) se co diem z > 3;
    tinh rieng tung nhom thi khong dong nao bi gan co.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cot_nguon = _muc_lam_sach()["cot_nhom_hang_nguon"]
    mot = _bang_mau().iloc[[0]]
    nhom_re = [
        mot.assign(id_gia=1000 + i, ma_vach_chuan=f"re{i}", gia=2.5 + 0.01 * (i % 10)).set_axis(
            [2000 + i]
        )
        for i in range(150)
    ]
    nhom_dat = [
        mot.assign(id_gia=5000 + i, ma_vach_chuan=f"dat{i}", gia=250.0 + i)
        .assign(**{cot_nguon: "Nhom dat"})
        .set_axis([6000 + i])
        for i in range(10)
    ]
    ket_qua = lam_sach(pd.concat([*nhom_re, *nhom_dat]))
    assert len(ket_qua) == 160
    assert not ket_qua["ngoai_lai_gia"].any()


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Kiem tra ca bien: cot duong va cot nhom toan NaN thi khong loi, cot dan xuat la NaN.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cot_nguon = _muc_lam_sach()["cot_nhom_hang_nguon"]
    bang = _bang_mau()
    bang["duong_100g"] = np.nan
    bang[cot_nguon] = np.nan
    ket_qua = lam_sach(bang)
    assert list(ket_qua.index) == [101, 103]
    assert ket_qua["gia_10g_duong"].isna().all()
    assert ket_qua["nhom_hang"].isna().all()
    assert not ket_qua["ngoai_lai_gia"].any()
    assert ket_qua.loc[101, "gia_100kcal"] == pytest.approx(0.5)


def test_lam_sach_nhom_hang_lay_tu_cot_pnns() -> None:
    """Kiem tra nhom_hang chep tu cot_nhom_hang_nguon; 'unknown' thanh NaN.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cot_nguon = _muc_lam_sach()["cot_nhom_hang_nguon"]
    bang = _bang_mau()
    bang.loc[103, cot_nguon] = "unknown"
    ket_qua = lam_sach(bang)
    assert ket_qua.loc[101, "nhom_hang"] == bang.loc[101, cot_nguon]
    assert pd.isna(ket_qua.loc[103, "nhom_hang"])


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
    assert float(lam_sach(bang).loc[101, cot_gia]) > 0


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
    cot_hang = _muc_lam_sach()["cot_hang"]
    bang = _bang_mau()
    bang.loc[101, cot_hang] = "z"
    bang.loc[103, cot_hang] = " E "
    ket_qua = lam_sach(bang)
    assert pd.isna(ket_qua.loc[101, cot_hang])
    assert ket_qua.loc[103, cot_hang] == "e"


@pytest.mark.parametrize(
    "khoa",
    [
        "nang_luong_toi_thieu",
        "protein_toi_thieu",
        "duong_toi_thieu",
        "quoc_gia",
        "cot_hang",
        "cot_nhom_hang_nguon",
        "nhom_toi_thieu_ngoai_lai",
        "don_vi_gia_loai",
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


def test_lam_sach_loai_don_vi_gia_kilogram() -> None:
    """Kiem tra dong don_vi_gia KILOGRAM bi bo; dong UNIT hoac khong ghi don vi gia duoc giu.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[101, "don_vi_gia"] = "KILOGRAM"
    assert list(lam_sach(bang).index) == [103]  # 103 co don_vi_gia la UNIT
    bang.loc[101, "don_vi_gia"] = np.nan
    assert list(lam_sach(bang).index) == [101, 103]


def test_lam_sach_khoi_luong_khong_duong_thanh_nan() -> None:
    """Kiem tra khoi_luong bang 0 hoac am thanh NaN nhung dong van con trong bang.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = _bang_mau()
    bang.loc[101, "khoi_luong"] = 0.0
    bang.loc[103, "khoi_luong"] = -5.0
    ket_qua = lam_sach(bang)
    assert list(ket_qua.index) == [101, 103]
    assert ket_qua["khoi_luong"].isna().all()
    assert ket_qua["gia_chuan"].isna().all()


def test_lam_sach_nhom_hang_thieu() -> None:
    """Kiem tra ca bien: cot nhom nguon la NaN hoac chuoi rong thi nhom_hang la NaN, dong van giu.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cot_nguon = _muc_lam_sach()["cot_nhom_hang_nguon"]
    bang = _bang_mau()
    bang.loc[101, cot_nguon] = np.nan
    bang.loc[103, cot_nguon] = ""
    ket_qua = lam_sach(bang)
    assert list(ket_qua.index) == [101, 103]
    assert ket_qua["nhom_hang"].isna().all()


def test_lam_sach_nhom_hang_doi_cot_nguon_cau_hinh() -> None:
    """Kiem tra cot_nhom_hang_nguon duoc doc tu cau hinh, khong viet cung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    muc = {**_muc_lam_sach(), "cot_nhom_hang_nguon": "sp_pnns_1"}
    ket_qua = BoLamSach.tu_cau_hinh(_CauHinhGia(muc)).lam_sach(_bang_mau())
    assert ket_qua.loc[101, "nhom_hang"] == "Milk and dairy products"


def test_lam_sach_khoa_trung_rong() -> None:
    """Kiem tra ca bien: khoa_trung rong thi chi bo trung theo id_gia.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    muc = {**_muc_lam_sach(), "khoa_trung": []}
    truoc = _bang_mau()
    mot = truoc.iloc[[0]]
    truoc = pd.concat([truoc, mot.assign(id_gia=99).set_axis([999])])  # trung bo khoa, khac id_gia
    ket_qua = BoLamSach.tu_cau_hinh(_CauHinhGia(muc)).lam_sach(truoc)
    assert list(ket_qua.index) == [101, 103, 999]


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
    thong_ke = thong_ke_lam_sach(truoc, lam_sach(truoc))
    assert set(thong_ke.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(gia_tri, int) for gia_tri in thong_ke.values())
    assert thong_ke["ban_ghi_trung"] == 1
    assert thong_ke["gia_tri_thieu"] == 1
    assert thong_ke["danh_muc_chuan_hoa"] == 2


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


@pytest.mark.parametrize("cot", ["gia", "ma_vach_chuan", "don_vi_gia"])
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


def test_thong_ke_lam_sach_sau_khong_thuoc_truoc() -> None:
    """Kiem tra thong_ke_lam_sach nem LoiLamSach khi bang sau co dong khong thuoc bang truoc.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    truoc = _bang_mau()
    sau_la = lam_sach(truoc).set_axis([9001, 9002])
    with pytest.raises(LoiLamSach, match="khong thuoc"):
        thong_ke_lam_sach(truoc, sau_la)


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


def test_thong_ke_lam_sach_khoa_trung_rong() -> None:
    """Kiem tra ca bien: khoa_trung rong thi ban_ghi_trung chi dem theo id_gia.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    muc = {**_muc_lam_sach(), "khoa_trung": []}
    truoc = _bang_mau()
    truoc = pd.concat([truoc, truoc.iloc[[0]].assign(id_gia=99).set_axis([999])])
    bo_lam_sach = BoLamSach.tu_cau_hinh(_CauHinhGia(muc))
    thong_ke = bo_lam_sach.thong_ke(truoc, bo_lam_sach.lam_sach(truoc))
    assert thong_ke["ban_ghi_trung"] == 1  # chi dong id_gia = 1 lap lai


def test_thong_ke_lam_sach_bat_bien_tep_mau() -> None:
    """Kiem tra bat bien: thong_ke_lam_sach tren tep mau khop so lieu tinh tay.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    truoc = nap_du_lieu(MAU)
    sau = lam_sach(truoc)
    # Tinh tay tren tests/du_lieu_mau (54 luot ghi gia):
    # gia_tri_thieu = 3: hang "unknown" cua nuoc ngot (1 luot);
    #   pnns_1 va pnns_2 "unknown" cua compote (1 luot, 2 o)
    # ban_ghi_trung = 2: luot id 1 lap lai; mot luot khac id nhung trung bo khoa voi luot id 4
    # kieu_sai = 2: gia "1,2" va ngay "2025-13-01"
    # danh_muc_chuan_hoa = 3: "Marque D", "MARQUE D", "  Marque D " gop con 1 (giam 2);
    #   "Chaine 1", "chaine 1 " gop con 1 (giam 1)
    assert thong_ke_lam_sach(truoc, sau) == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 2,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 3,
    }
    # 54 -> bo trung con 52 -> loc dieu kien con 48 (CATEGORY, khong quoc gia, Bi, KILOGRAM)
    # -> ep kieu con 46 (ngay sai, gia bang 0)
    assert len(sau) == 46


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


def test_nhat_ky_so_dong_giam_dan() -> None:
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
    so_dong = [so_dong_buoc for _, so_dong_buoc in bo_lam_sach.nhat_ky]
    assert so_dong[0] == 4  # sau bo trung (id_gia trung 1 dong)
    assert so_dong[-1] == 2
    assert so_dong == sorted(so_dong, reverse=True)
