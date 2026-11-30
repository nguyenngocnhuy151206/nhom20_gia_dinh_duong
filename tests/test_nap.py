"""Kiem thu phan nap du lieu va cac lop nen."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gia_dinh_duong.lop_co_so import (
    LoiCauHinh,
    LoiDoAn,
    LoiHopNhat,
    LoiNapDuLieu,
    LoiPhanTich,
    NguonDuLieu,
)


class NguonLap(NguonDuLieu):
    """Nguon lap dung de kiem thu NguonDuLieu, tra ve dung bang duoc cho truoc.

    Tham so:
        bang: bang du lieu se tra ve khi goi doc().

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, bang: pd.DataFrame) -> None:
        """Khoi tao nguon lap voi bang cho truoc.

        Tham so:
            bang: bang du lieu se tra ve khi goi doc().

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        super().__init__("nguon lap")
        self._bang = bang

    def doc(self) -> pd.DataFrame:
        """Tra ve bang da cho va ghi nhan so dong.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu cua nguon lap.

        Ngoai le:
            Khong co.
        """
        return self._ghi_nhan(self._bang)


def test_loi_con_deu_ke_thua_loi_do_an() -> None:
    """Kiem tra moi lop loi cua do an deu ke thua LoiDoAn.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    for lop in (LoiCauHinh, LoiNapDuLieu, LoiHopNhat, LoiPhanTich):
        assert issubclass(lop, LoiDoAn)


def test_nguon_du_lieu_khong_tao_truc_tiep() -> None:
    """Kiem tra lop truu tuong NguonDuLieu khong the tao truc tiep.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(TypeError):
        NguonDuLieu("x")


def test_len_va_repr_sau_khi_doc() -> None:
    """Kiem tra so dong va chuoi mo ta cap nhat sau khi doc.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    nguon = NguonLap(pd.DataFrame({"a": [1, 2, 3]}))
    assert len(nguon) == 0
    nguon.doc()
    assert len(nguon) == 3
    assert nguon.ten_nguon == "nguon lap"
    assert "NguonLap" in repr(nguon)
    assert "so_dong=3" in repr(nguon)


def test_bang_rong_cho_so_dong_bang_khong() -> None:
    """Kiem tra ca bien: doc bang rong thi so dong la 0.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    nguon = NguonLap(pd.DataFrame())
    assert len(nguon.doc()) == 0
    assert len(nguon) == 0
