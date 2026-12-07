"""Phan tich du lieu"""

import logging
import numpy as np
import pandas as pd
from .cau_hinh import CauHinh
from .lop_co_so import LoiPhanTich

logger = logging.getLogger(__name__)

NGUONG_MAU = CauHinh.muc("phan_tich")["mau_toi_thieu"]
NGUONG_SO_DONG = CauHinh.muc("phan_tich")["so_dong_toi_thieu"]

class BoUocLuong:
    """Bo uoc luong tinh ty so cua trung vi hang E chia trung vi hang A
    theo mot chi sovoi khoang tin cay 95% bang bootstrap
    Tham so:
        cau_hinh: doi tuong cau hinh cua do an.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    def __init__(self, so_lan: int, hat_giong: int) -> None:
        """Khoi tao bo uoc luong voi so lan lap va seed.

        Tham so:
            so_lan: so lan lap.
            hat_giong: seed de chon mau.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiPhanTich: khi so_lan khong phai so nguyen duong.
        """
        if so_lan <= 0:
            raise LoiPhanTich(f"so_lan am: {so_lan}")
        self._so_lan = so_lan
        self._hat_giong = hat_giong
    def ty_so(self, a: list, e: list) -> dict:
        """Tinh ty so trung vi hang E chia hang A theo thuoc do

        Tham so:
            a: list cac ban ghi nhom A theo mot thuoc do
            e: list cac ban ghi nhom E theo mot thuoc do
        Tra ve:
            dict {"ty_so": _, "ty_so_duoi": _, "ty_so_tren": _}
        Ngoai le:
            Khong co.
        """
        if len(a) or len(b):
            raise LoiPhanTich("Khong nhan list rong")
        array_a = np.asarray(a, dtype=float)
        array_e = np.asarray(e, dtype=float)
        array_a, array_e = array_a[np.isfinite(a)], array_e[np.isfinite(e)]
        if len(a) < NGUONG_MAU or len(e) < NGUONG_MAU:
            return {"ty_so": None, "duoi": None, "tren": None}
        diem = float(np.median(array_e)) / float(np.median(array_a))
        rng = np.random.default_rng(self.hat_giong)
        boot_a = rng.integers(0, len(a), size=(self.so_lan, len(a)))
        boot_e = rng.integers(0, len(e), size=(self.so_lan, len(e)))
        ty_le = np.empty(self.so_lan)
        for i in range(self.so_lan):
            trung_vi_a = np.median(array_a[boot_a[i]])
            trung_vi_e = np.median(array_a[boot_e[i]])
            ty_le[i] = trung_vi_e / trung_vi_a if trung_vi_a > 0 else np.nan
        duoi, tren = np.nanpercentile(ty_le, [2.5, 97.5])
        return {"ty_so": diem, "duoi": float(duoi), "tren": float(tren)}
    @property
    def so_lan(self) -> int:
        """So lan lap bootstrap.
            Tham so:
                Khong co.

            Tra ve:
                so lan lap.
    
            Ngoai le:
                Khong co."""
        return self._so_lan
    @property
    def hat_giong(self) -> int:
        """Hat giong gieo ngau nhien.
            Tham so:
                Khong co.

            Tra ve:
                Hat giong.
    
            Ngoai le:
                Khong co."""
        return self._hat_giong

class BoPhanTich:
    """Gom nhom, tinh chi so gia va tra loi cau hoi phan tich."""

    def __init__(self, uoc_luong: BoUocLuong, cau_hinh: CauHinh) -> None:
        """Khoi tao bo phan tich voi bo uoc luong va cau hinh.

        Tham so:
            uoc_luong: bo uoc luong bootstrap dung de tinh ty so E/A.
            cau_hinh: cau hinh chua nguong, ten cot va cac quy tac phan tich.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._uoc_luong = uoc_luong
        self._cau_hinh = cau_hinh
    
    



