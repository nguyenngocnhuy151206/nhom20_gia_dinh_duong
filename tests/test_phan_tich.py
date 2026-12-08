import numpy as np
import pandas as pd
import pytest

from gia_dinh_duong import phan_tich as pt_mod
from gia_dinh_duong.lop_co_so import LoiPhanTich
from gia_dinh_duong.phan_tich import BoPhanTich, BoUocLuong

CAU_HINH_PHAN_TICH = {
    "so_lan": 50,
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
    """Cau hinh gia lap: muc() tra ve mot muc, [] tra ve gia tri le (vd seed)."""

    def __init__(self, data):
        self._data = data

    def muc(self, ten):
        return self._data[ten]

    def __getitem__(self, ten):
        return self._data[ten]


def tao_cau_hinh():
    return CauHinhGiaLap({"phan_tich": dict(CAU_HINH_PHAN_TICH), "seed": 42})


def tao_bo_phan_tich(so_lan=50):
    return BoPhanTich(
        uoc_luong=BoUocLuong(so_lan=so_lan, hat_giong=42), cau_hinh=tao_cau_hinh()
    )


def df_mau_9_dong():
    """9 dong, 1 nhom, hang C la hang khong hop le. Trung vi nhom = 4."""
    return pd.DataFrame({
        "hang": ["a", "A", "A", "A", "E", "e", "E", "E", "C"],
        "gia": [10, 12, 11, 13, 20, 24, 22, 26, 99],
        "nhom_do": ["x"] * 9,
        "nhom_hang": ["g"] * 9,
        "duong": [1, 2, 3, 4, 4, 6, 8, 10, 50],
    })


# ====================== BoUocLuong: khoi tao ======================

def test_bo_uoc_luong_khoi_tao_hop_le():
    uoc_luong = BoUocLuong(so_lan=50, hat_giong=123)
    assert uoc_luong.so_lan == 50
    assert uoc_luong.hat_giong == 123


def test_bo_uoc_luong_so_lan_khong_hop_le():
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=0, hat_giong=42)
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=-10, hat_giong=42)


def test_bo_uoc_luong_so_lan_khong_phai_so_nguyen():
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=10.5, hat_giong=42)


# ====================== BoUocLuong.ty_so_hang ======================

def test_ty_so_hang_du_mau():
    uoc_luong = BoUocLuong(so_lan=500, hat_giong=42)
    a = list(range(1, 101))
    e = list(range(101, 201))
    kq = uoc_luong.ty_so_hang(a, e)
    assert kq["ty_so"] == pytest.approx(np.median(e) / np.median(a))
    assert kq["duoi"] < kq["ty_so"] < kq["tren"]


def test_ty_so_hang_bo_qua_nan():
    uoc_luong = BoUocLuong(so_lan=20, hat_giong=42)
    kq = uoc_luong.ty_so_hang([1, 2, 3, np.nan], [2, 4, 6])
    assert kq["ty_so"] == pytest.approx(4.0 / 2.0)


def test_ty_so_hang_cung_seed_cung_ket_qua():
    a = [1, 2, 3, 4, 5, 6]
    e = [3, 5, 7, 9, 11, 13]
    kq1 = BoUocLuong(so_lan=100, hat_giong=7).ty_so_hang(a, e)
    kq2 = BoUocLuong(so_lan=100, hat_giong=7).ty_so_hang(a, e)
    assert kq1 == kq2

# ====================== BoPhanTich.tong_hop ======================

def test_tong_hop_thuong():
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({"nhom": ["X", "X", "Y"], "gia": [10.0, 20.0, 5.0]})
    kq = bo_pt.tong_hop(df, ["nhom"])
    assert kq.loc["X", "so_dong"] == 2
    assert kq.loc["X", "trung_vi_gia"] == pytest.approx(15.0)
    assert kq.loc["Y", "so_dong"] == 1


def test_tong_hop_nhieu_cot_nhom():
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "a": ["X", "X", "X", "Y"],
        "b": ["p", "p", "q", "p"],
        "gia": [1.0, 3.0, 5.0, 7.0],
    })
    kq = bo_pt.tong_hop(df, ["a", "b"])
    assert len(kq) == 3
    assert kq.loc[("X", "p"), "trung_vi_gia"] == pytest.approx(2.0)


def test_tong_hop_thieu_cot():
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({"nhom": ["X"], "gia": [10.0]})
    with pytest.raises(LoiPhanTich):
        bo_pt.tong_hop(df, ["khong_co"])

# ====================== BoPhanTich.tao_bang_chi_so ======================

def test_tao_bang_chi_so_chuan_hoa_hang_chu_thuong():
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "hang": ["a", "e", "a"],
        "nhom_do": ["x"] * 3,
        "nhom_hang": ["g"] * 3,
        "duong": [1, 3, 2],
    })
    kq = bo_pt.tao_bang_chi_so(df, ["duong"], ["nhom_do", "nhom_hang"])
    assert set(kq["bang_theo_hang"]["hang"]) == {"A", "E"}


def test_tao_bang_chi_so_loai_nhom_nho():
    """Nhom h chi co 1 dong (< so_dong_toi_thieu) nen bi loai."""
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "hang": ["A", "E", "A", "E", "A"],
        "nhom_do": ["x"] * 5,
        "nhom_hang": ["g", "g", "g", "g", "h"],
        "duong": [10, 30, 20, 40, 5],
    })
    kq = bo_pt.tao_bang_chi_so(df, ["duong"], ["nhom_do", "nhom_hang"])
    assert kq["so_dong_phan_tich"] == 4
    assert kq["bang_theo_hang"]["chi_so_duong"].tolist() == pytest.approx(
        [0.4, 1.2, 0.8, 1.6]
    )

def test_tao_bang_chi_so_nhieu_thuoc_do_giu_du_cot():
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "hang": ["A", "E", "A"],
        "nhom_do": ["x"] * 3,
        "nhom_hang": ["g"] * 3,
        "duong": [1, 3, 2],
        "protein": [10, 30, 20],
    })
    kq = bo_pt.tao_bang_chi_so(df, ["duong", "protein"], ["nhom_do", "nhom_hang"])
    bang = kq["bang_theo_hang"]
    assert "chi_so_duong" in bang.columns
    assert "chi_so_protein" in bang.columns


def test_tao_bang_chi_so_khong_sua_df_goc():
    bo_pt = tao_bo_phan_tich()
    df = df_mau_9_dong()
    truoc = df.copy()
    bo_pt.tao_bang_chi_so(df, ["duong"], ["nhom_do", "nhom_hang"])
    pd.testing.assert_frame_equal(df, truoc)

def test_tao_bang_chi_so_bang_rong():
    """Bang rong: khong nem loi, tra bang rong va so_dong_phan_tich = 0."""
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame(columns=["hang", "nhom_do", "nhom_hang", "duong"])
    kq = bo_pt.tao_bang_chi_so(df, ["duong"], ["nhom_do", "nhom_hang"])
    assert kq["so_dong_phan_tich"] == 0
    assert kq["bang_theo_hang"].empty


# ====================== BoPhanTich.tinh_ty_so_EA ======================

def test_tinh_ty_so_ea_thuong():
    bo_pt = tao_bo_phan_tich(so_lan=200)
    bang = pd.DataFrame({
        "hang": ["A"] * 4 + ["E"] * 4,
        "chi_so_duong": [1, 2, 3, 4, 4, 6, 8, 10],
    })
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong"])
    assert kq["ty_so_duong"] == pytest.approx(7.0 / 2.5)
    assert kq["ty_so_duong_duoi"] is not None
    assert kq["ty_so_duong_tren"] is not None
    assert kq["ty_so_duong_duoi"] <= kq["ty_so_duong_tren"]


def test_tinh_ty_so_ea_bo_qua_nan():
    """Dong NaN khong tinh vao so mau: A chi con 1 mau hop le (< 2) nen tra None."""
    bo_pt = tao_bo_phan_tich()
    bang = pd.DataFrame({
        "hang": ["A", "A", "E", "E", "E"],
        "chi_so_duong": [1.0, np.nan, 2.0, 3.0, 4.0],
    })
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong"])
    assert kq["ty_so_duong"] is None


def test_tinh_ty_so_ea_mau_duoi_nguong():
    bo_pt = tao_bo_phan_tich()
    bang = pd.DataFrame({"hang": ["A", "A", "A", "E"], "chi_so_duong": [1, 2, 3, 9]})
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong"])
    assert kq == {"ty_so_duong": None, "ty_so_duong_duoi": None, "ty_so_duong_tren": None}


def test_tinh_ty_so_ea_nhieu_thuoc_do_moi_thuoc_do_mot_bo_khoa():
    bo_pt = tao_bo_phan_tich()
    bang = pd.DataFrame({
        "hang": ["A", "A", "A", "E", "E"],
        "chi_so_duong": [1, 2, 3, 4, 6],
        "chi_so_protein": [1, 2, 3, np.nan, 6],
    })
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong", "protein"])
    assert kq["ty_so_duong"] == pytest.approx(5.0 / 2.0)
    assert kq["ty_so_protein"] is None
    for khoa in ("ty_so_protein_duoi", "ty_so_protein_tren"):
        assert khoa in kq


def test_tinh_ty_so_ea_thieu_cot_chi_so():
    """Thieu cot chi_so_<thuoc do>: tra None cho thuoc do do, khong nem loi."""
    bo_pt = tao_bo_phan_tich()
    bang = pd.DataFrame({"hang": ["A", "E"], "duong": [1, 2]})
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong"])
    assert kq == {"ty_so_duong": None, "ty_so_duong_duoi": None, "ty_so_duong_tren": None}


def test_tinh_ty_so_ea_bang_rong():
    """Bang rong: tra None, khong nem loi."""
    bo_pt = tao_bo_phan_tich()
    bang = pd.DataFrame(columns=["hang", "chi_so_duong"])
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong"])
    assert kq == {"ty_so_duong": None, "ty_so_duong_duoi": None, "ty_so_duong_tren": None}


# ====================== BoPhanTich.tra_loi_cau_hoi ======================

def test_tra_loi_cau_hoi_tra_ve_du_khoa():
    bo_pt = tao_bo_phan_tich()
    kq = bo_pt.tra_loi_cau_hoi(df_mau_9_dong())
    for khoa in ("ty_so_duong", "ty_so_duong_duoi", "ty_so_duong_tren",
                 "so_dong_phan_tich", "bang_theo_hang"):
        assert khoa in kq
    assert isinstance(kq["bang_theo_hang"], pd.DataFrame)

def test_tra_loi_cau_hoi_khong_sua_df_goc():
    bo_pt = tao_bo_phan_tich()
    df = df_mau_9_dong()
    truoc = df.copy()
    bo_pt.tra_loi_cau_hoi(df)
    pd.testing.assert_frame_equal(df, truoc)


def test_tra_loi_cau_hoi_mau_duoi_nguong_tra_none():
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


def test_tra_loi_cau_hoi_khong_co_hang_e():
    bo_pt = tao_bo_phan_tich()
    df = pd.DataFrame({
        "hang": ["A", "A", "A"],
        "gia": [1, 2, 3],
        "nhom_do": ["x"] * 3,
        "nhom_hang": ["g"] * 3,
        "duong": [1, 2, 3],
    })
    kq = bo_pt.tra_loi_cau_hoi(df)
    assert kq["ty_so_duong"] is None


def test_tra_loi_cau_hoi_thieu_cot():
    bo_pt = tao_bo_phan_tich()
    df_thieu = pd.DataFrame({"cot_sai": [1, 2, 3]})
    with pytest.raises(LoiPhanTich):
        bo_pt.tra_loi_cau_hoi(df_thieu)

# ====================== BoPhanTich.tu_cau_hinh ======================

def test_tu_cau_hinh_tao_dung_uoc_luong():
    bo_pt = BoPhanTich.tu_cau_hinh(tao_cau_hinh())
    assert isinstance(bo_pt, BoPhanTich)
    kq = bo_pt.tra_loi_cau_hoi(df_mau_9_dong())
    assert kq["ty_so_duong"] == pytest.approx(7.0 / 2.5)


# ====================== Ham bao cong khai (muc 5.2) ======================

@pytest.fixture
def cau_hinh_mac_dinh(monkeypatch):
    gia_lap = tao_cau_hinh()
    monkeypatch.setattr(pt_mod.CauHinh, "mac_dinh", staticmethod(lambda: gia_lap))


def test_ham_tong_hop_thuong(cau_hinh_mac_dinh):
    df = pd.DataFrame({"nhom": ["X", "X", "Y"], "gia": [10.0, 20.0, 5.0]})
    kq = pt_mod.tong_hop(df, ["nhom"])
    assert kq.loc["X", "so_dong"] == 2


def test_ham_tong_hop_thieu_cot(cau_hinh_mac_dinh):
    df = pd.DataFrame({"nhom": ["X"], "gia": [10.0]})
    with pytest.raises(LoiPhanTich):
        pt_mod.tong_hop(df, ["khong_co"])


def test_ham_tra_loi_cau_hoi_thuong(cau_hinh_mac_dinh):
    kq = pt_mod.tra_loi_cau_hoi(df_mau_9_dong())
    assert kq["ty_so_duong"] == pytest.approx(7.0 / 2.5)


# ========================= Tinh ty so EA==================================
def test_tinh_ty_so_ea_hang_chu_thuong():
    """Hang chu thuong van duoc nhan dien; E/A = 6 / 2."""
    bo_pt = tao_bo_phan_tich()
    bang = pd.DataFrame({"hang": ["a", "a", "e", "e"], "chi_so_duong": [1, 3, 4, 8]})
    kq = bo_pt.tinh_ty_so_EA(bang, ["duong"])
    assert kq["ty_so_duong"] == pytest.approx(3.0)