"""Kiem thu bo phan tich (khong dung mang, khong doc data/)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gia_dinh_duong.cau_hinh import CauHinh
from gia_dinh_duong.lam_sach import lam_sach
from gia_dinh_duong.lop_co_so import LoiPhanTich
from gia_dinh_duong.nap import nap_du_lieu
from gia_dinh_duong.phan_tich import BoPhanTich, BoUocLuong, tong_hop, tra_loi_cau_hoi

MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _bang_mau() -> pd.DataFrame:
    """Tao bang sach gia lap nho: moi dong mot san pham, 3 nhom thuc pham.

    Nhom "Milk and yogurt" va "Breakfast cereals" moi nhom co 3 san pham A va 3 san pham E;
    nhom "Sweets" chi co 1 san pham A nen khong du nguong 3. Them 1 san pham hang B
    va 1 san pham khong co nhom; ca hai khong duoc dung khi tinh ty so E/A.

    Tham so:
        Khong co.

    Tra ve:
        DataFrame gom cac cot ma tra_loi_cau_hoi can.

    Ngoai le:
        Khong co.
    """
    # fmt: off
    return pd.DataFrame(
        {
            "ma_vach_chuan": [str(100 + i) for i in range(17)],
            "id_gia": list(range(1, 18)),
            "sp_nutriscore": ["a"] * 3 + ["e"] * 3 + ["a"] * 3 + ["e"] * 3
            + ["a"] + ["e"] * 3 + ["b"],
            "nhom_hang": ["Milk and yogurt"] * 6 + ["Breakfast cereals"] * 6
            + ["Sweets"] * 4 + [np.nan],
            "gia_100kcal": [0.6, 0.8, 1.0, 0.3, 0.4, 0.5, 0.2, 0.25, 0.3, 0.15, 0.2, 0.25,
                            0.9, 0.3, 0.3, 0.3, 0.5],
            "gia_10g_protein": [0.5, 0.6, 0.7, 1.0, 1.2, 1.4, 0.6, 0.7, 0.8, 1.0, 1.1, 1.2,
                                1.0, 2.0, 2.0, 2.0, 0.9],
            "gia_10g_duong": [0.8, 1.0, 1.2, 0.3, 0.4, 0.5, 1.4, 1.6, 1.8, 0.2, 0.3, 0.4,
                              2.0, 0.1, 0.1, 0.1, 0.7],
        },
        index=range(201, 218),
    )
    # fmt: on


def _muc_phan_tich(**doi: Any) -> dict[str, Any]:
    """Doc muc phan_tich tu cau_hinh.yaml roi ghi de mot so khoa cho test.

    Mac dinh ha so_sp_toi_thieu xuong 3 va so_lan_bootstrap xuong 200 de test nho, chay nhanh.

    Tham so:
        **doi: cac khoa can ghi de (vi du so_sp_toi_thieu=2).

    Tra ve:
        Tu dien muc phan_tich da ghi de.

    Ngoai le:
        Khong co.
    """
    muc = dict(CauHinh.mac_dinh().muc("phan_tich"))
    muc.update({"so_sp_toi_thieu": 3, "so_lan_bootstrap": 200})
    muc.update(doi)
    return muc


class _CauHinhGia:
    """Cau hinh gia lap: muc lam_sach lay tu cau hinh that, muc phan_tich cho truoc.

    Tham so:
        muc_phan_tich: tu dien muc phan_tich dung cho test.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, muc_phan_tich: dict[str, Any]) -> None:
        """Luu cac muc cau hinh va seed.

        Tham so:
            muc_phan_tich: tu dien muc phan_tich dung cho test.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        that = CauHinh.mac_dinh()
        self._cac_muc = {"lam_sach": that.muc("lam_sach"), "phan_tich": muc_phan_tich}
        self.seed = that.seed

    def muc(self, ten: str) -> dict[str, Any]:
        """Tra ve muc cau hinh theo ten.

        Tham so:
            ten: "lam_sach" hoac "phan_tich".

        Tra ve:
            Tu dien muc tuong ung.

        Ngoai le:
            KeyError: khi ten khong phai hai muc tren.
        """
        return self._cac_muc[ten]


def _bo_phan_tich(**doi: Any) -> BoPhanTich:
    """Tao BoPhanTich tu cau hinh gia lap (nguong 3, 200 vong bootstrap).

    Tham so:
        **doi: cac khoa muc phan_tich can ghi de them.

    Tra ve:
        Doi tuong BoPhanTich.

    Ngoai le:
        Khong co.
    """
    return BoPhanTich.tu_cau_hinh(_CauHinhGia(_muc_phan_tich(**doi)))


# ---------- BoUocLuong ----------


def test_uoc_luong_ty_so_nhom_tinh_tay() -> None:
    """Kiem tra ty_so_nhom bang trung vi E chia trung vi A tinh tay.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    a = np.array([1.0, 2.0, 3.0])
    e = np.array([2.0, 4.0, 9.0])
    # trung vi a = 2, trung vi e = 4
    assert BoUocLuong.ty_so_nhom(a, e) == pytest.approx(2.0)


def test_uoc_luong_tham_so_khong_hop_le() -> None:
    """Kiem tra BoUocLuong nem LoiPhanTich khi so_lan <= 0 hoac do_tin_cay ngoai (0, 1).

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=0, hat_giong=1, do_tin_cay=0.95)
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=-1, hat_giong=1, do_tin_cay=0.95)
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=10, hat_giong=1, do_tin_cay=0.0)
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=10, hat_giong=1, do_tin_cay=1.0)


@pytest.mark.parametrize("khoa", ["so_lan_bootstrap", "do_tin_cay"])
def test_tu_cau_hinh_thieu_khoa_uoc_luong(khoa: str) -> None:
    """Kiem tra BoPhanTich.tu_cau_hinh nem LoiPhanTich khi muc phan_tich thieu khoa bootstrap.

    Tham so:
        khoa: ten khoa bi bo khoi muc phan_tich.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    muc = _muc_phan_tich()
    del muc[khoa]
    with pytest.raises(LoiPhanTich, match=khoa):
        BoPhanTich.tu_cau_hinh(_CauHinhGia(muc))


# ---------- tong_hop ----------


def test_tong_hop_bang_thuong() -> None:
    """Kiem tra tong_hop dem dung so dong va trung vi cua moi nhom.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = tong_hop(_bang_mau(), ["nhom_hang"])
    assert len(ket_qua) == 4
    assert ket_qua["so_dong"].sum() == 17
    sua = ket_qua[ket_qua["nhom_hang"] == "Milk and yogurt"].iloc[0]
    assert sua["so_dong"] == 6
    # trung vi cua [0.3, 0.4, 0.5, 0.6, 0.8, 1.0]
    assert sua["trung_vi_gia_100kcal"] == pytest.approx(0.55)


def test_tong_hop_bang_rong() -> None:
    """Kiem tra ca bien: bang rong thi tra bang rong, khong bao loi.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = tong_hop(_bang_mau().iloc[0:0], ["nhom_hang"])
    assert len(ket_qua) == 0
    assert "so_dong" in ket_qua.columns


def test_tong_hop_thieu_cot() -> None:
    """Kiem tra ca bien: cot trong theo khong co trong df thi nem LoiPhanTich.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiPhanTich):
        tong_hop(_bang_mau(), ["cot_khong_co"])
    with pytest.raises(LoiPhanTich):
        tong_hop(_bang_mau(), [])


def test_tong_hop_cot_toan_gia_tri_thieu() -> None:
    """Kiem tra ca bien: cot so toan NaN thi trung vi la NaN, so_dong van dung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    df = _bang_mau()
    df["gia_10g_duong"] = np.nan
    ket_qua = tong_hop(df, ["nhom_hang"])
    assert ket_qua["trung_vi_gia_10g_duong"].isna().all()
    assert sorted(ket_qua["so_dong"].tolist()) == [1, 4, 6, 6]


def test_tong_hop_khong_co_cot_so() -> None:
    """Kiem tra bang khong co cot so nao thi ket qua chi gom cot nhom va so_dong.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = tong_hop(_bang_mau()[["nhom_hang", "sp_nutriscore"]], ["nhom_hang"])
    assert list(ket_qua.columns) == ["nhom_hang", "so_dong"]
    assert ket_qua["so_dong"].sum() == 17


# ---------- gop_san_pham ----------


def test_gop_san_pham_trung_vi_cac_luot_ghi() -> None:
    """Kiem tra gop_san_pham lay trung vi cac luot ghi, hang dau tien khac thieu va dem so luot.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    df = pd.DataFrame(
        {
            "ma_vach_chuan": ["1", "1", "1", "2"],
            "id_gia": [1, 2, 3, 4],
            "sp_nutriscore": [np.nan, "a", "a", "e"],
            "nhom_hang": ["Sweets"] * 4,
            "gia_100kcal": [1.0, 3.0, np.nan, 0.5],
            "gia_10g_protein": [2.0, 2.0, 5.0, 1.0],
            "gia_10g_duong": [np.nan, np.nan, np.nan, 0.2],
        }
    )
    bang_sp = _bo_phan_tich().gop_san_pham(df)
    assert list(bang_sp["ma_vach_chuan"]) == ["1", "2"]
    sp_1 = bang_sp.iloc[0]
    assert sp_1["so_luot_gia"] == 3
    assert sp_1["sp_nutriscore"] == "a"  # bo qua NaN o luot dau
    assert sp_1["gia_100kcal"] == pytest.approx(2.0)  # trung vi cua 1.0 va 3.0, bo NaN
    assert sp_1["gia_10g_protein"] == pytest.approx(2.0)  # trung vi cua 2.0, 2.0, 5.0
    assert pd.isna(sp_1["gia_10g_duong"])  # moi luot deu NaN


def test_gop_san_pham_thieu_cot() -> None:
    """Kiem tra ca bien: bang thieu cot thuoc do thi gop_san_pham nem LoiPhanTich.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiPhanTich, match="gia_10g_duong"):
        _bo_phan_tich().gop_san_pham(_bang_mau().drop(columns="gia_10g_duong"))


# ---------- tra_loi_cau_hoi ----------


def test_tra_loi_cau_hoi_bang_thuong() -> None:
    """Kiem tra ty so E/A tren bang mau khop so tinh tay va du cac khoa ket qua.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = _bo_phan_tich().tra_loi_cau_hoi(_bang_mau())
    # (Milk and yogurt, Breakfast cereals) -> trung vi cua 2 ty so
    mong_doi = {
        "100kcal": (0.4 / 0.8 + 0.2 / 0.25) / 2,
        "10g_protein": (1.2 / 0.6 + 1.1 / 0.7) / 2,
        "10g_duong": (0.4 / 1.0 + 0.3 / 1.6) / 2,
    }
    for ten, ty_so in mong_doi.items():
        assert ket_qua[f"ty_so_{ten}"] == pytest.approx(ty_so)
        assert ket_qua[f"ty_so_{ten}_duoi"] <= ket_qua[f"ty_so_{ten}"]
        assert ket_qua[f"ty_so_{ten}"] <= ket_qua[f"ty_so_{ten}_tren"]
    bang = ket_qua["bang_theo_nhom"]
    assert set(bang["nhom_hang"]) == {"Breakfast cereals", "Milk and yogurt"}
    assert len(bang) == 2 * len(mong_doi)


def test_tra_loi_cau_hoi_tep_mau() -> None:
    """Kiem tra chuoi nap -> lam sach -> phan tich tren tests/du_lieu_mau.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    sach = lam_sach(nap_du_lieu(MAU))
    ket_qua = _bo_phan_tich().tra_loi_cau_hoi(sach)
    cac_nhom = ["Breakfast cereals", "Milk and yogurt"]
    assert set(ket_qua["bang_theo_nhom"]["nhom_hang"]) == set(cac_nhom)
    # tinh lai doc lap: trung vi moi san pham, roi trung vi E / trung vi A cua tung nhom
    cot_gia = ["gia_100kcal", "gia_10g_protein", "gia_10g_duong"]
    sp = sach.groupby("ma_vach_chuan").agg(
        {"nhom_hang": "first", "sp_nutriscore": "first", **{cot: "median" for cot in cot_gia}}
    )
    for cot in cot_gia:
        giua = sp.groupby(["nhom_hang", "sp_nutriscore"])[cot].median()
        ty_so = [giua[nhom, "e"] / giua[nhom, "a"] for nhom in cac_nhom]
        assert ket_qua[f"ty_so_{cot.removeprefix('gia_')}"] == pytest.approx(np.median(ty_so))


def test_tra_loi_cau_hoi_nhom_dung_bang_nguong() -> None:
    """Kiem tra ca bien: nhom co so san pham dung bang so_sp_toi_thieu van duoc giu.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = _bo_phan_tich(so_sp_toi_thieu=3).tra_loi_cau_hoi(_bang_mau())
    bang = ket_qua["bang_theo_nhom"]
    assert set(bang["nhom_hang"]) == {"Breakfast cereals", "Milk and yogurt"}
    assert (bang["so_sp_a"] == 3).all()
    assert (bang["so_sp_e"] == 3).all()
    with pytest.raises(LoiPhanTich):
        _bo_phan_tich(so_sp_toi_thieu=4).tra_loi_cau_hoi(_bang_mau())


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Kiem tra ca bien: bang rong thi nem LoiPhanTich.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiPhanTich, match="rong"):
        _bo_phan_tich().tra_loi_cau_hoi(_bang_mau().iloc[0:0])


def test_tra_loi_cau_hoi_thieu_cot() -> None:
    """Kiem tra ca bien: thieu cot bat buoc thi nem LoiPhanTich.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    for cot in ["nhom_hang", "gia_100kcal"]:
        with pytest.raises(LoiPhanTich, match=cot):
            _bo_phan_tich().tra_loi_cau_hoi(_bang_mau().drop(columns=cot))


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu() -> None:
    """Kiem tra ca bien: mot cot thuoc do toan NaN thi khong co nhom du nguong, nem LoiPhanTich.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    df = _bang_mau()
    df["gia_10g_duong"] = np.nan
    with pytest.raises(LoiPhanTich, match="10g_duong"):
        _bo_phan_tich().tra_loi_cau_hoi(df)


def test_tra_loi_cau_hoi_cung_seed_cung_ket_qua() -> None:
    """Kiem tra goi hai lan tren cung bang cho cung ty so va khoang tin cay.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bo = _bo_phan_tich()
    lan_1 = bo.tra_loi_cau_hoi(_bang_mau())
    lan_2 = bo.tra_loi_cau_hoi(_bang_mau())
    pd.testing.assert_frame_equal(lan_1.pop("bang_theo_nhom"), lan_2.pop("bang_theo_nhom"))
    assert lan_1 == lan_2


def test_tra_loi_cau_hoi_khong_sua_df() -> None:
    """Kiem tra tra_loi_cau_hoi khong sua bang dau vao.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    df = _bang_mau()
    ban_sao = df.copy(deep=True)
    _bo_phan_tich().tra_loi_cau_hoi(df)
    pd.testing.assert_frame_equal(df, ban_sao)


def test_tra_loi_cau_hoi_mac_dinh_khong_du_nguong() -> None:
    """Kiem tra ham tra_loi_cau_hoi (cau hinh mac dinh, nguong 10) nem LoiPhanTich tren bang mau.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiPhanTich):
        tra_loi_cau_hoi(_bang_mau())


@pytest.mark.parametrize("hang", [["a", "z"], ["a"], ["a", "b", "e"]])
def test_tra_loi_cau_hoi_hang_so_sanh_khong_hop_le(hang: list[str]) -> None:
    """Kiem tra hang_so_sanh co hang la hoac khong dung 2 hang thi nem LoiPhanTich.

    Tham so:
        hang: gia tri hang_so_sanh khong hop le.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiPhanTich, match="hang_so_sanh"):
        _bo_phan_tich(hang_so_sanh=hang).tra_loi_cau_hoi(_bang_mau())
