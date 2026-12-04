"""Tao cac bieu do truc quan va phan tich cac chi so"""

from __future__ import annotations
from pathlib import Path
from typing import Any

import logging
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gia_dinh_duong.phan_tich import BoPhanTich
from gia_dinh_duong.cau_hinh import CauHinh

class BieuDo:
    """Tao cac bieu do phan tich tu du lieu da duoc lam sach va chuan hoa
    
    Tham so:
        phan_tich: du lieu sau khi phan tich tu BoPhanTich.
        cau_hinh_bieu_do: cac dieu chinh mac dinh cho bieu do.
    
    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, phan_tich: BoPhanTich, cau_hinh_bieu_do: dict[str, Any]) -> None:
        """Khoi tao BieuDo voi du lieu tu BoPhanTich va cau hinh thiet lap truoc.
        
        Tham so:
            phan_tich: du lieu sau khi phan tich tu BoPhanTich.
            cau_hinh_bieu_do: cac dieu chinh mac dinh cho bieu do.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self.phan_tich = phan_tich
        self.cau_hinh_bieu_do = cau_hinh_bieu_do


    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> BieuDo: ...     # BoPhanTich.tu_cau_hinh + cau_hinh.muc("bieu_do")

    def ve(self, df: pd.DataFrame, thu_muc_ra: Path) -> list[Path]: ...
    # đầu hàm: plt.switch_backend("Agg"), tạo thu_muc_ra nếu chưa có, gọi 9 phương thức _ve_...


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """... (docstring đủ khuôn)"""
    return BieuDo.tu_cau_hinh(CauHinh.mac_dinh()).ve(df, Path(thu_muc_ra))