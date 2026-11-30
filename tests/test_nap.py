"""Kiem thu phan nap du lieu va cac lop nen."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gia_dinh_duong.cau_hinh import CauHinh
from gia_dinh_duong.lop_co_so import (
    LoiCauHinh,
    LoiDoAn,
    LoiHopNhat,
    LoiNapDuLieu,
    LoiPhanTich,
    NguonDuLieu,
)

YAML_HOP_LE = """\
nhom: "20"
thanh_vien: ["1", "2"]
cau_hoi: "cau hoi thu"
seed: 7
thu_muc: {raw: du_lieu/raw, interim: du_lieu/trung_gian, processed: du_lieu/sach, ket_qua: kq}
nguon:
  gia: {ten: "gia", loai: json, duong_dan: gia_eur}
  san_pham: {ten: "sp", loai: csv, duong_dan: sp.csv}
noi:
  cot_khoa: ma_vach_chuan
lam_sach: {}
"""


def _viet_yaml(thu_muc: Path, noi_dung: str) -> Path:
    """Ghi noi dung vao cau_hinh.yaml trong thu_muc va tra ve duong dan tep."""
    tep = thu_muc / "cau_hinh.yaml"
    tep.write_text(noi_dung, encoding="utf-8")
    return tep


def test_tu_tep_doc_dung_tep_cau_hinh_that() -> None:
    """Kiem tra doc duoc cau_hinh.yaml that cua kho va cac gia tri chinh.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    tep = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    cau_hinh = CauHinh.tu_tep(tep)
    thong_tin = cau_hinh.thong_tin_nhom()
    assert thong_tin["nhom"] == "20"
    assert len(thong_tin["thanh_vien"]) == 4
    assert isinstance(cau_hinh.seed, int)
    assert cau_hinh.thu_muc("raw") == tep.parent / "data" / "raw"
    assert cau_hinh.nguon("san_pham")["duong_dan"] == "off_san_pham_loc.csv"


def test_doc_tep_hop_le_trong_thu_muc_tam(tmp_path: Path) -> None:
    """Kiem tra duong dan thu muc tinh tu thu muc chua tep cau hinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cau_hinh = CauHinh.tu_tep(_viet_yaml(tmp_path, YAML_HOP_LE))
    assert cau_hinh.cot_khoa == "ma_vach_chuan"
    assert cau_hinh.seed == 7
    assert cau_hinh.thu_muc("ket_qua") == tmp_path.resolve() / "kq"
    assert cau_hinh.muc("lam_sach") == {}


def test_tep_khong_ton_tai_nem_loi_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra ca bien: tep cau hinh khong ton tai thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiCauHinh):
        CauHinh.tu_tep(tmp_path / "khong_co.yaml")


def test_thieu_khoa_nem_loi_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra cau hinh thieu khoa bat buoc thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiCauHinh, match="thieu khoa"):
        CauHinh.tu_tep(_viet_yaml(tmp_path, 'nhom: "20"\n'))


def test_yaml_khong_phai_tu_dien_nem_loi_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra ca bien: noi dung YAML la danh sach thay vi tu dien thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiCauHinh):
        CauHinh.tu_tep(_viet_yaml(tmp_path, "- a\n- b\n"))


def test_muc_va_thu_muc_khong_ton_tai_nem_loi_cau_hinh(tmp_path: Path) -> None:
    """Kiem tra hoi muc hoac thu muc khong co trong cau hinh thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    cau_hinh = CauHinh.tu_tep(_viet_yaml(tmp_path, YAML_HOP_LE))
    with pytest.raises(LoiCauHinh):
        cau_hinh.muc("khong_co")
    with pytest.raises(LoiCauHinh):
        cau_hinh.thu_muc("khong_co")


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
