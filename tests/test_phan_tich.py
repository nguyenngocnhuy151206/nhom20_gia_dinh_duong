import pytest
import pandas as pd
import numpy as np
from unittest.mock import MagicMock
from gia_dinh_duong.phan_tich import BoUocLuong, BoPhanTich
from gia_dinh_duong.lop_co_so import LoiPhanTich

from gia_dinh_duong.cau_hinh import THU_MUC_GOC, CauHinh

class CauHinhGiaLap:
    """Lớp cấu hình giả lập để phục vụ kiểm thử."""
    def __init__(self, data):
        self._data = data

    def muc(self, ten):
        return self._data[ten]

def test_bo_uoc_luong_khoi_tao_hop_le():
    """Kiểm tra khởi tạo BoUocLuong với tham số hợp lệ."""
    uoc_luong = BoUocLuong(so_lan=50, hat_giong=123)
    assert uoc_luong.so_lan == 50
    assert uoc_luong.hat_giong == 123

def test_bo_uoc_luong_so_lan_khong_hop_le():
    """Kiểm tra ngoại lệ khi so_lan <= 0."""
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=0, hat_giong=42)
    with pytest.raises(LoiPhanTich):
        BoUocLuong(so_lan=-10, hat_giong=42)

def test_ty_so_hang_dieu_kien_rong():
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42)
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_hang([], [4, 5, 6])
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_hang([1, 2, 3], [])

def test_ty_so_gia_thieu_cot():
    """Kiểm tra ngoại lệ khi thiếu cột trong phương thức ty_so_gia."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42)
    df = pd.DataFrame({"gia": [100, 200], "nhom_a": ["X", "Y"]})
    
    # Thiếu cột 'nhom_b' trong danh sách 'theo'
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_gia(df, cot_gia="gia", theo=["nhom_a", "nhom_b"])

def test_ty_so_gia_tham_so_rong():
    """Kiểm tra ngoại lệ khi cot_gia hoặc danh sách theo bị rỗng."""
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42)
    df = pd.DataFrame({"gia": [100, 200], "nhom": ["X", "Y"]})
    
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_gia(df, cot_gia="", theo=["nhom"])
    with pytest.raises(LoiPhanTich):
        uoc_luong.ty_so_gia(df, cot_gia="gia", theo=[])

def test_bo_phan_tich_thieu_cot():
    """Kiểm tra BoPhanTich ném ngoại lệ khi DataFrame thiếu cột so với cấu hình."""
    config_data = {
        "phan_tich": {
            "mau_toi_thieu": 2,
            "so_dong_toi_thieu": 2,
            "cot_hang": "hang",
            "cot_gia": "gia",
            "cot_nhom_do": "nhom_do",
            "cot_nhom_hang": "nhom_hang",
            "thuoc_do": ["duong"],
            "hang_thap": "A",
            "hang_cao": "E",
            "hang_hop_le": ["A", "E"]
        }
    }
    cau_hinh = CauHinhGiaLap(config_data)
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42)
    
    bo_pt = BoPhanTich(uoc_luong=uoc_luong, cau_hinh=cau_hinh)
    df_thieu = pd.DataFrame({"cot_sai": [1, 2, 3]})
    
    with pytest.raises(LoiPhanTich):
        bo_pt.tra_loi_cau_hoi(df_thieu)

def test_bo_phan_tich_df_rong():
    """Kiểm tra BoPhanTich ném ngoại lệ khi DataFrame truyền vào bị rỗng."""
    config_data = {
        "phan_tich": {
            "mau_toi_thieu": 2,
            "so_dong_toi_thieu": 2,
            "cot_hang": "hang",
            "cot_gia": "gia",
            "cot_nhom_do": "nhom_do",
            "cot_nhom_hang": "nhom_hang",
            "thuoc_do": ["duong"],
            "hang_thap": "A",
            "hang_cao": "E",
            "hang_hop_le": ["A", "E"]
        }
    }
    cau_hinh = CauHinhGiaLap(config_data)
    uoc_luong = BoUocLuong(so_lan=10, hat_giong=42)
    
    bo_pt = BoPhanTich(uoc_luong=uoc_luong, cau_hinh=cau_hinh)
    df_rong = pd.DataFrame(columns=["hang", "gia", "nhom_do", "nhom_hang", "duong"])
    
    with pytest.raises(LoiPhanTich):
        bo_pt.tra_loi_cau_hoi(df_rong)