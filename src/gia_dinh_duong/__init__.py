"""Goi gia_dinh_duong: so sanh chi phi dinh duong theo Nutri-Score o Phap nam 2025.

Xuat sau ham cong khai cua muc 5.2.
"""

from gia_dinh_duong.bieu_do import ve_bieu_do
from gia_dinh_duong.lam_sach import lam_sach, thong_ke_lam_sach
from gia_dinh_duong.nap import nap_du_lieu
from gia_dinh_duong.phan_tich import tong_hop, tra_loi_cau_hoi

__all__ = [
    "lam_sach",
    "nap_du_lieu",
    "thong_ke_lam_sach",
    "tong_hop",
    "tra_loi_cau_hoi",
    "ve_bieu_do",
]
