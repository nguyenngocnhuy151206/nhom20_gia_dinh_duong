"""Kiem thu cac bieu do ket qua tu bang da duoc lam sach va luu thanh tep .png trong thu muc tam."""

import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gia_dinh_duong.bieu_do import BieuDo, ve_bieu_do
from gia_dinh_duong.cau_hinh import CauHinh
from gia_dinh_duong.lop_co_so import LoiBieuDo


class _CauHinhGia:
    """Boc CauHinh that, ha nguong de chay tren bang mau nho.

    Tham so:
        that: doi tuong CauHinh that.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, that: CauHinh) -> None:
        """Doc cau hinh that roi ha so_sp_toi_thieu va so_lan_bootstrap.

        Tham so:
            that: doi tuong CauHinh that.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._that = that
        self.seed = that.seed

    def muc(self, ten: str) -> dict[str, Any]:
        """Tra ve muc cau hinh; muc phan_tich duoc ha nguong cho test.

        Tham so:
            ten: ten muc cau hinh.

        Tra ve:
            Ban sao cua muc, voi phan_tich da ha nguong.

        Ngoai le:
            Khong co.
        """
        muc = dict(self._that.muc(ten))
        if ten == "phan_tich":
            muc["so_sp_toi_thieu"] = 3
            muc["so_lan_bootstrap"] = 100
        return muc


@pytest.fixture()
def cau_hinh_gia(monkeypatch: pytest.MonkeyPatch) -> _CauHinhGia:
    """Dung cau hinh gia va thay CauHinh.mac_dinh bang no trong tung test."""
    gia = _CauHinhGia(CauHinh.mac_dinh())  # lay ban that TRUOC khi thay
    monkeypatch.setattr(CauHinh, "mac_dinh", staticmethod(lambda: gia))
    return gia


@pytest.fixture(autouse=True)
def dung_backend_agg() -> None:
    """Dung backend Agg de goi truc tiep ham ve khong mo cua so."""
    plt.switch_backend("Agg")


@pytest.fixture()
def bieu_do(cau_hinh_gia: _CauHinhGia) -> BieuDo:
    """Dung BieuDo tu cau hinh gia da ha nguong va so vong bootstrap."""
    return BieuDo.tu_cau_hinh(cau_hinh_gia)


# ______Tao bang mau__________
def tao_bang_sach(so_moi_hang: int = 4) -> pd.DataFrame:
    """Dung bang sach gia: 2 nhom x 3 hang, moi san pham 2 luot ghi gia.

    Tham so:
        so_moi_hang: so san pham tao trong bang du lieu mau.

    Tra ve:
        pd.DataFrame: bang du lieu mau da lam sach.

    Ngoai le:
        Khong co.
    """
    dong = []
    ma_vach = 0
    for nhom, he_so in [("Milk", 1.0), ("Biscuits", 2.0)]:
        for hang, gia_kcal, gia_protein in [("a", 1.0, 2.0), ("c", 1.5, 2.0), ("e", 2.0, 1.0)]:
            for _ in range(so_moi_hang):
                ma_vach += 1
                for luot in range(2):
                    dong.append(
                        {
                            "ma_vach_chuan": f"{ma_vach:013d}",
                            "id_gia": f"{ma_vach}-{luot}",
                            "sp_nutriscore": hang,
                            "nhom_hang": nhom,
                            "gia_100kcal": gia_kcal * he_so,
                            "gia_10g_protein": gia_protein * he_so,
                            "gia_10g_duong": 1.0 * he_so,
                            "nang_luong_kcal_100g": 100.0 * (1 + "ace".index(hang)),
                            "protein_100g": 5.0,
                            "duong_100g": 10.0,
                        }
                    )
    return pd.DataFrame(dong)


# _______Test cac ham__________


def test_tao_hinh_bang_rong(bieu_do: BieuDo) -> None:
    """Kiem tra tao_hinh nem LoiBieuDo khi bang rong.

    Tham so:
        bieu_do: doi tuong BieuDo dung cau hinh gia.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiBieuDo, match="rong"):
        bieu_do.tao_hinh(tao_bang_sach().iloc[0:0])


def test_ve_bieu_do_bang_thuong(cau_hinh_gia: _CauHinhGia, tmp_path: Path) -> None:
    """Ve tren bang sach gia cho 6 bieu do .png deu ton tai.

    Tham so:
        cau_hinh_gia: doi tuong _CauHinhGia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cac_tep = ve_bieu_do(tao_bang_sach(), tmp_path / "hinh")
    assert len(cac_tep) == 6
    assert all(tep.exists() and tep.suffix == ".png" for tep in cac_tep)


def test_ve_bieu_do_tao_thu_muc_moi(cau_hinh_gia: _CauHinhGia, tmp_path: Path) -> None:
    """Kiem tra bieu do co duoc luu ben trong thu muc chua duoc tao.

    Tham so:
        cau_hinh_gia: doi tuong _CauHinhGia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    thu_muc = tmp_path / "hinh_moi"
    assert not thu_muc.exists()
    cac_tep = ve_bieu_do(tao_bang_sach(), thu_muc)
    ten_hinh = cau_hinh_gia.muc("bieu_do")["ten_hinh"]
    assert len(cac_tep) == 6
    assert [tep.name for tep in cac_tep] == list(ten_hinh.values())
    assert all(tep.exists() and tep.parent == thu_muc for tep in cac_tep)
    assert thu_muc.is_dir()
    assert [p.name for p in tmp_path.iterdir()] == ["hinh_moi"]


def test_ve_bieu_do_bang_rong(cau_hinh_gia: _CauHinhGia, tmp_path: Path) -> None:
    """Kiem tra ve bieu do voi bang rong.

    Tham so:
        cau_hinh_gia: doi tuong _CauHinhGia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiBieuDo):
        ve_bieu_do(tao_bang_sach().iloc[0:0], tmp_path)


def test_ve_bieu_do_thieu_cot(cau_hinh_gia: _CauHinhGia, tmp_path: Path) -> None:
    """Kiem tra ve bieu do voi bang thieu cot.

    Tham so:
        cau_hinh_gia: doi tuong _CauHinhGia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiBieuDo, match="protein_100g"):
        ve_bieu_do(tao_bang_sach().drop(columns="protein_100g"), tmp_path)


def test_ve_bieu_do_chi_phi_toan_nan(cau_hinh_gia: _CauHinhGia, tmp_path: Path) -> None:
    """Kiem tra bieu do chi phi nhung toan NaN.

    Tham so:
        cau_hinh_gia: doi tuong _CauHinhGia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiBieuDo):
        ve_bieu_do(tao_bang_sach().assign(gia_100kcal=float("nan")), tmp_path / "hinh")


def test_ve_bieu_do_du_lieu_qua_it(cau_hinh_gia: _CauHinhGia, tmp_path: Path) -> None:
    """Moi hang chi co 1 san pham thi ve_bieu_do nem LoiBieuDo.

    Tham so:
        cau_hinh_gia: doi tuong _CauHinhGia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiBieuDo):
        ve_bieu_do(tao_bang_sach(so_moi_hang=1), tmp_path / "hinh")


def test_so_lieu_pheu_dem_tay(bieu_do: BieuDo) -> None:
    """Kiem thu truc tiep ham noi bo _so_lieu_pheu tren bang du lieu nho.

    Tham so:
        bieu_do: doi tuong BieuDo dung cau hinh gia.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    df = pd.DataFrame({"ma_vach_chuan": ["1", "1", "2", "3", "4", "5"]})  # 6 luot
    bang_sp = pd.DataFrame(
        {
            "ma_vach_chuan": ["1", "2", "3", "4", "5"],
            "sp_nutriscore": ["a", "e", "e", "c", None],
            "nhom_hang": ["Milk", "Milk", None, "Biscuits", "Biscuits"],
        }
    )
    bang_theo_nhom = pd.DataFrame({"thuoc_do": ["100kcal"], "so_sp_a": [1], "so_sp_e": [1]})
    pheu = bieu_do._so_lieu_pheu(df, bang_sp, bang_theo_nhom)
    assert pheu["so_luong"].tolist() == [6, 5, 4, 2, 2, 0, 0]


def test_so_lieu_h2_tong_moi_hang_100(bieu_do: BieuDo, cau_hinh_gia: _CauHinhGia) -> None:
    """Kiem thu truc tiep ham noi bo _so_lieu_h2_co_cau.

    Tham so:
        bieu_do: doi tuong BieuDo dung cau hinh gia.
        cau_hinh_gia: doi tuong _CauHinhGia.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang_sp = pd.DataFrame(
        {
            "ma_vach_chuan": ["1", "2", "3", "4", "5", "6", "7", "8"],
            "sp_nutriscore": ["a", "a", "e", "c", "e", "e", None, "a"],
            "nhom_hang": ["Milk"] * 4 + ["Biscuits"] * 2 + ["Milk", None],
        }
    )
    bang_theo_nhom = pd.DataFrame({"nhom_hang": ["Milk"]})
    bang = bieu_do._so_lieu_h2_co_cau(bang_sp, bang_theo_nhom)
    # sap theo ty trong hang E giam dan: Biscuits 100% E, Milk 25% E
    assert list(bang.index) == ["Biscuits", "Milk"]
    assert list(bang.columns) == cau_hinh_gia.muc("lam_sach")["hang_nutriscore"]
    assert bang.sum(axis=1).tolist() == pytest.approx([100.0, 100.0])
    assert bang.loc["Milk", "a"] == pytest.approx(50.0)
    assert bang.loc["Milk", "c"] == pytest.approx(25.0)
    assert bang.loc["Milk", "e"] == pytest.approx(25.0)
    assert bang.loc["Milk", "b"] == 0.0
    assert bang.loc["Biscuits", "e"] == pytest.approx(100.0)


def test_h5_diem_ngoai_khoang_tin_cay(bieu_do: BieuDo) -> None:
    """Kiem thu truc tiep _h5_ty_so_e_tren_a: diem nam ngoai khoang tin cay.

    Ca bien nay khong tao duoc tu du lieu that qua ham cong khai nen goi ham noi bo.

    Tham so:
        bieu_do: doi tuong BieuDo dung cau hinh gia.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = {}
    for ten in bieu_do._thuoc_do:
        ket_qua.update({f"ty_so_{ten}": 1.0, f"ty_so_{ten}_duoi": 0.4, f"ty_so_{ten}_tren": 0.8})
    fig = bieu_do._h5_ty_so_e_tren_a(ket_qua)
    assert fig.axes[0].get_yscale() == "log"
    plt.close(fig)


def test_luu_hinh_thu_muc_la_tep(bieu_do: BieuDo, tmp_path: Path) -> None:
    """Kiem thu truc tiep ham noi bo _luu_hinh.

    Tham so:
        bieu_do: doi tuong BieuDo dung cau hinh gia.
        tmp_path: thu muc tam de luu hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    tep = tmp_path / "la_tep"
    tep.touch()
    fig = plt.figure()
    try:
        with pytest.raises(LoiBieuDo):
            bieu_do._luu_hinh(fig, "h.png", tep)
    finally:
        plt.close(fig)


def test_tao_hinh_tra_du_sau_hinh(bieu_do: BieuDo) -> None:
    """Kiem thu ham tao_hinh co tra ve du 6 hinh.

    Tham so:
        bieu_do: doi tuong BieuDo dung cau hinh gia.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cac_hinh = bieu_do.tao_hinh(tao_bang_sach())
    assert list(cac_hinh) == list(BieuDo._KHOA_HINH)
    assert all(isinstance(fig, plt.Figure) for fig in cac_hinh.values())
    for fig in cac_hinh.values():
        plt.close(fig)
