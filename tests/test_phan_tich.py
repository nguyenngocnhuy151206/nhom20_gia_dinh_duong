import pytest
import pandas as pd
import numpy as np
from gia_dinh_duong.phan_tich import BoUocLuong, BoPhanTich
from gia_dinh_duong.lop_co_so import LoiPhanTich

CAU_HINH_PHAN_TICH = {
    "mau_toi_thieu": 2,
    "so_dong_toi_thieu": 2,
    "cot_hang": "hang",
    "cot_gia": "gia",
    "cot_nhom_do": "nhom_do",
    "cot_nhom_hang": "nhom_hang",
    "thuoc_do": ["duong"],
    "hang_thap": "E",
    "hang_cao": "A",
    "hang_hop_le": ["A", "E"],
}


class CauHinhGiaLap:
    """Lop cau hinh gia lap de phuc vu kiem thu."""

    def __init__(self, data):
        self._data = data

    def muc(self, ten):
        return self._data[ten]

    @property
    def seed(self):
        return self._data["seed"]


def tao_bo_phan_tich():
    cau_hinh = CauHinhGiaLap({"phan_tich": dict(CAU_HINH_PHAN_TICH)})
    return BoPhanTich(uoc_luong=BoUocLuong(so_lan=50, hat_giong=42, mau_toi_thieu=2), cau_hinh=cau_hinh)


def test_bo_uoc_luong_khoi_tao_hop_le():
    """Kiem tra khoi tao BoUocLuong voi tham so hop le."""
    uoc_luong = BoUocLuong(so_lan=50, hat_giong=123, mau_toi_thieu=2)
    assert uoc_luong.so_lan == 50
    assert uoc_luong.hat_giong == 123


def test_bo_uoc_luong_so_lan_khong_hop_le():
    """Kiem tra ngoai le khi so_lan <= 0."""
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=0, hat_giong=42, mau_toi_thieu=2)
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=-10, hat_giong=42, mau_toi_thieu=2)


def test_ty_so_hang_dieu_kien_rong():
    """Kiem tra ngoai le khi mot trong hai list rong."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42, mau_toi_thieu=2)
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_hang([], [4, 5, 6])
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_hang([1, 2, 3], [])


def test_ty_so_hang_du_mau():
    """Ty so diem bang trung vi E chia trung vi A va nam trong khoang tin cay."""
    uoc_luong = BoUocLuong(so_lan=500, hat_giong=42, mau_toi_thieu=2)
    a = list(range(1, 101))
    e = list(range(101, 201))
    kq = uoc_luong.ty_so_hang(a, e)
    assert kq["ty_so"] == pytest.approx(np.median(e) / np.median(a))
    assert kq["duoi"] < kq["ty_so"] < kq["tren"]


def test_ty_so_hang_it_mau_tra_none():
    """Nhom it hon mau_toi_thieu thi khong tinh, tra ve None."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42, mau_toi_thieu=2)
    kq = uoc_luong.ty_so_hang([1], [2, 3, 4])
    assert kq == {"ty_so": None, "duoi": None, "tren": None}


def test_ty_so_hang_trung_vi_a_bang_0():
    """Trung vi A bang 0 thi khong chia, tra ve None."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42, mau_toi_thieu=2)
    kq = uoc_luong.ty_so_hang([0, 0, 0], [1, 2, 3])
    assert kq["ty_so"] is None


def test_ty_so_gia_thieu_cot():
    """Kiem tra ngoai le khi thieu cot trong phuong thuc ty_so_gia."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42, mau_toi_thieu=2)
    df = pd.DataFrame({"gia": [100, 200], "nhom_a": ["X", "Y"]})

    # Thiếu cột 'nhom_b' trong danh sách 'theo'
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_gia(df, cot_gia="gia", theo=["nhom_a", "nhom_b"])


def test_ty_so_gia_tham_so_rong():
    """Kiem tra ngoai le khi cot_gia hoac danh sach theo bi rong."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42, mau_toi_thieu=2)
    df = pd.DataFrame({"gia": [100, 200], "nhom": ["X", "Y"]})

    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_gia(df, cot_gia="", theo=["nhom"])
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_gia(df, cot_gia="gia", theo=[])


def test_ty_so_gia_tinh_dung():
    """Chi so gia = gia / trung vi gia cua nhom, và khong sua df goc."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42, mau_toi_thieu=2)
    df = pd.DataFrame({"gia": [10, 20, 30, 5], "nhom": ["X", "X", "X", "Y"]})
    kq = uoc_luong.ty_so_gia(df, cot_gia="gia", theo=["nhom"])
    assert kq["chi_so_gia"].tolist() == pytest.approx([0.5, 1.0, 1.5, 1.0])
    assert "chi_so_gia" not in df.columns


def test_bo_phan_tich_thieu_cot():
    """Kiem tra BoPhanTich nem ngoai le khi DataFrame thieu cot so voi cau hinh."""
    bo_pt = tao_bo_phan_tich()
    df_thieu = pd.DataFrame({"cot_sai": [1, 2, 3]})

    with pytest.raises(LoiPhanTich):
        bo_pt.tra_loi_cau_hoi(df_thieu)


def test_bo_phan_tich_df_rong():
    """Kiem tra BoPhanTich nem ngoai le khi DataFrame truyen vao bi rong."""
    bo_pt = tao_bo_phan_tich()
    df_rong = pd.DataFrame(columns=["hang", "gia", "nhom_do", "nhom_hang", "duong"])

    with pytest.raises(LoiPhanTich):
        bo_pt.tra_loi_cau_hoi(df_rong)


def test_bo_phan_tich_tra_ve_du_khoa():
    """Du lieu hop le tra ve du cac khoa và ty so E/A dúng."""
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "hang": ["a", "A", "A", "A", "E", "e", "E", "E", "C"],
        "gia": [10, 12, 11, 13, 20, 24, 22, 26, 99],
        "nhom_do": ["x"] * 9,
        "nhom_hang": ["g"] * 9,
        "duong": [1, 2, 3, 4, 4, 6, 8, 10, 50],
    })
    kq = bo_pt.tra_loi_cau_hoi(df)

    for khoa in ("ty_so_duong", "ty_so_duong_duoi", "ty_so_duong_tren",
                 "so_dong_phan_tich", "bang_theo_hang"):
        assert khoa in kq
    # Trung vị A = 2.5, trung vị E = 7.0
    assert kq["ty_so_duong"] == pytest.approx(7.0 / 2.5)
    # Hàng C không hợp lệ nên bị loại
    assert kq["so_dong_phan_tich"] == 8
    assert isinstance(kq["bang_theo_hang"], pd.DataFrame)
    assert set(kq["bang_theo_hang"]["hang"]) == {"A", "E"}


def test_bo_phan_tich_mau_duoi_nguong_tra_none():
    """Hang E chi co 1 mau (duoi mau_toi_thieu) thi ty so la None, khong nem loi."""
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "hang": ["A", "A", "A", "E"],
        "gia": [10, 12, 11, 20],
        "nhom_do": ["x"] * 4,
        "nhom_hang": ["g"] * 4,
        "duong": [1, 2, 3, 9],
    })
    kq = bo_pt.tra_loi_cau_hoi(df)

    assert kq["ty_so_duong"] is None
    assert kq["ty_so_duong_duoi"] is None
    assert kq["ty_so_duong_tren"] is None
    assert kq["so_dong_phan_tich"] == 4
