"""Kiem thu phan nap du lieu va cac lop nen."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gia_dinh_duong.cau_hinh import CauHinh
from gia_dinh_duong.lop_co_so import (
    LoiBieuDo,
    LoiCauHinh,
    LoiDoAn,
    LoiHopNhat,
    LoiLamSach,
    LoiNapDuLieu,
    LoiPhanTich,
    NguonDuLieu,
)
from gia_dinh_duong.nap import BoNap, BoNoiBang, NguonGia, NguonSanPham, nap_du_lieu

MAU = Path(__file__).resolve().parent / "du_lieu_mau"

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


def test_tu_tep_yaml_hop_le_trong_thu_muc_tam(tmp_path: Path) -> None:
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


def test_tu_tep_tep_khong_ton_tai(tmp_path: Path) -> None:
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


def test_tu_tep_thieu_khoa_bat_buoc(tmp_path: Path) -> None:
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


def test_tu_tep_yaml_khong_phai_tu_dien(tmp_path: Path) -> None:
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


def test_tu_tep_loai_nguon_sai(tmp_path: Path) -> None:
    """Kiem tra loai cua nguon khong khop voi lop doc thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    noi_dung = YAML_HOP_LE.replace("loai: json", "loai: csv")
    with pytest.raises(LoiCauHinh, match="nguon.gia.loai"):
        CauHinh.tu_tep(_viet_yaml(tmp_path, noi_dung))


def test_tu_tep_thu_muc_rong(tmp_path: Path) -> None:
    """Kiem tra gia tri thu muc de trong (None) thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    noi_dung = YAML_HOP_LE.replace("ket_qua: kq", "ket_qua: null")
    with pytest.raises(LoiCauHinh, match="thu_muc.ket_qua"):
        CauHinh.tu_tep(_viet_yaml(tmp_path, noi_dung))


def test_tu_tep_duong_dan_nguon_rong(tmp_path: Path) -> None:
    """Kiem tra duong_dan cua nguon de trong (None) thi nem LoiCauHinh.

    Tham so:
        tmp_path: thu muc tam do pytest cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    noi_dung = YAML_HOP_LE.replace("duong_dan: sp.csv", "duong_dan: null")
    with pytest.raises(LoiCauHinh, match="nguon.san_pham.duong_dan"):
        CauHinh.tu_tep(_viet_yaml(tmp_path, noi_dung))


def test_muc_va_thu_muc_khong_ton_tai(tmp_path: Path) -> None:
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

    def _doc_tho(self) -> pd.DataFrame:
        """Tra ve ban sao cua bang da cho."""
        return self._bang.copy()


def test_loi_do_an_moi_loi_con_ke_thua() -> None:
    """Kiem tra moi lop loi cua do an deu ke thua LoiDoAn.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    for lop in (
        LoiCauHinh,
        LoiNapDuLieu,
        LoiLamSach,
        LoiHopNhat,
        LoiPhanTich,
        LoiBieuDo,
    ):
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


def test_nguon_du_lieu_len_va_repr_sau_khi_doc() -> None:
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


def test_nguon_du_lieu_bang_rong() -> None:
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


def test_lam_phang_khong_lay_owner() -> None:
    """Kiem tra lam_phang bo truong owner va lay dung cac truong khac.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    dong = NguonGia.lam_phang({"id": 1, "owner": "an_danh", "product": {"brands": "X"}})
    assert "owner" not in dong
    assert dong["id_gia"] == 1
    assert dong["thuong_hieu"] == "X"


def test_lam_phang_ban_ghi_rong() -> None:
    """Kiem tra lam_phang voi ban ghi rong tra ve du 24 cot, gia tri deu la None.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    dong = NguonGia.lam_phang({})
    assert len(dong) == 24
    assert all(gia_tri is None for gia_tri in dong.values())


def test_nguon_gia_doc_du_so_dong() -> None:
    """Kiem tra NguonGia doc du so dong, so cot va khong co cot owner.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    nguon = NguonGia(MAU / "gia_eur")
    bang = nguon.doc()
    assert len(bang) == 54
    assert len(nguon) == 54
    assert bang.shape[1] == 24
    assert "owner" not in bang.columns


def test_nguon_gia_thieu_thu_muc(tmp_path: Path) -> None:
    """Kiem tra NguonGia nem LoiNapDuLieu khi thu muc gia khong ton tai.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiNapDuLieu, match="thu muc"):
        NguonGia(tmp_path / "khong_co").doc()


def test_nguon_gia_thu_muc_khong_co_tep_json(tmp_path: Path) -> None:
    """Kiem tra NguonGia nem LoiNapDuLieu khi thu muc khong co tep trang_*.json.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiNapDuLieu, match="trang_"):
        NguonGia(tmp_path).doc()


def test_nguon_gia_json_hong(tmp_path: Path) -> None:
    """Kiem tra NguonGia nem LoiNapDuLieu khi tep JSON khong hop le.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    (tmp_path / "trang_0001.json").write_text("{khong phai json", encoding="utf-8")
    with pytest.raises(LoiNapDuLieu, match="khong hop le"):
        NguonGia(tmp_path).doc()


def test_nguon_gia_json_sai_bang_ma(tmp_path: Path) -> None:
    """Kiem tra NguonGia nem LoiNapDuLieu khi tep JSON khong phai UTF-8.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    (tmp_path / "trang_0001.json").write_bytes(b"\xff\xfe\x00{")
    with pytest.raises(LoiNapDuLieu, match="khong hop le"):
        NguonGia(tmp_path).doc()


def test_nguon_san_pham_giu_so_0_o_dau_ma_vach() -> None:
    """Kiem tra NguonSanPham doc cot khoa dang chuoi, khong mat so 0 o dau.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = NguonSanPham(MAU / "off_san_pham_loc.csv").doc()
    assert "0000000000017" in set(bang["ma_vach_chuan"].dropna())


def test_nguon_san_pham_thieu_tep(tmp_path: Path) -> None:
    """Kiem tra NguonSanPham nem LoiNapDuLieu khi khong co tep CSV.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiNapDuLieu, match="tep san pham"):
        NguonSanPham(tmp_path / "khong_co.csv").doc()


def test_nguon_san_pham_thieu_cot_khoa(tmp_path: Path) -> None:
    """Kiem tra NguonSanPham nem LoiNapDuLieu khi tep CSV thieu cot khoa.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    tep = tmp_path / "off.csv"
    tep.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(LoiNapDuLieu, match="cot khoa"):
        NguonSanPham(tep).doc()


def test_nguon_san_pham_doc_duoc_tep_co_bom(tmp_path: Path) -> None:
    """Kiem tra tep CSV co BOM (Excel hay chen vao) van doc dung ten cot dau tien.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    tep = tmp_path / "off_bom.csv"
    tep.write_text("ma_vach_chuan,product_name\n0123,sua chua\n", encoding="utf-8-sig")
    bang = NguonSanPham(tep, doi_ten={"product_name": "sp_ten"}).doc()
    assert bang.columns[0] == "ma_vach_chuan"
    assert bang["ma_vach_chuan"].iloc[0] == "0123"
    assert "sp_ten" in bang.columns


def test_chuan_ma_vach_bo_so_0_va_khoang_trang() -> None:
    """Kiem tra chuan_ma_vach bo khoang trang, so 0 o dau va doi chuoi rong thanh NaN.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    ket_qua = BoNoiBang.chuan_ma_vach(pd.Series([" 00123 ", "456", "000", "", None]))
    assert ket_qua.iloc[0] == "123"
    assert ket_qua.iloc[1] == "456"
    assert ket_qua.iloc[2:].isna().all()


def test_noi_ma_vach_so_0_dau_van_khop() -> None:
    """Kiem tra ma vach co so 0 o dau van khop voi san pham sau khi chuan hoa.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    gia = pd.DataFrame({"ma_vach": ["0123", "123"], "gia": [1.0, 2.0]})
    san_pham = pd.DataFrame({"ma_vach_chuan": ["123"], "dam": [5.0]})
    ket_qua = BoNoiBang().noi(gia, san_pham)
    assert ket_qua["dam"].tolist() == [5.0, 5.0]


def test_noi_giu_so_dong_va_chi_so() -> None:
    """Kiem tra phep noi giu nguyen so dong, chi muc va tinh dung ti le khop.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    gia = pd.DataFrame({"ma_vach": ["1", "2", "3"], "gia": [1.0, 2.0, 3.0]}, index=[7, 8, 9])
    san_pham = pd.DataFrame({"ma_vach_chuan": ["1", "3"], "dam": [5.0, 6.0]})
    bo_noi = BoNoiBang()
    ket_qua = bo_noi.noi(gia, san_pham)
    assert len(ket_qua) == len(gia)
    assert ket_qua.index.tolist() == [7, 8, 9]
    assert bo_noi.ti_le_khop == pytest.approx(2 / 3)


def test_noi_khoa_nan_khong_khop_voi_nhau() -> None:
    """Kiem tra khoa NaN o hai ben khong bi khop nham voi nhau.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    gia = pd.DataFrame({"ma_vach": [None, "1"], "gia": [1.0, 2.0]})
    san_pham = pd.DataFrame({"ma_vach_chuan": [None, "1"], "dam": [9.0, 5.0]})
    ket_qua = BoNoiBang().noi(gia, san_pham)
    assert pd.isna(ket_qua["dam"].iloc[0])
    assert ket_qua["dam"].iloc[1] == 5.0


def test_noi_bang_san_pham_trung_ma_vach_giu_ban_cuoi() -> None:
    """Kiem tra khi bang san pham trung ma vach thi giu ban ghi cuoi cung.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    gia = pd.DataFrame({"ma_vach": ["1"], "gia": [1.0]})
    san_pham = pd.DataFrame({"ma_vach_chuan": ["1", "1"], "dam": [5.0, 6.0]})
    ket_qua = BoNoiBang().noi(gia, san_pham)
    assert len(ket_qua) == 1
    assert ket_qua["dam"].iloc[0] == 6.0


def test_noi_thieu_cot_nem_loi_hop_nhat() -> None:
    """Kiem tra phep noi nem LoiHopNhat khi bang gia hoac bang san pham thieu cot.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    san_pham = pd.DataFrame({"ma_vach_chuan": ["1"]})
    with pytest.raises(LoiHopNhat):
        BoNoiBang().noi(pd.DataFrame({"gia": [1.0]}), san_pham)
    with pytest.raises(LoiHopNhat):
        BoNoiBang().noi(pd.DataFrame({"ma_vach": ["1"]}), pd.DataFrame({"dam": [1.0]}))


def test_noi_bang_gia_rong() -> None:
    """Kiem tra phep noi voi bang gia rong tra ve bang rong va ti le khop bang 0.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    gia = pd.DataFrame({"ma_vach": pd.Series([], dtype="object")})
    san_pham = pd.DataFrame({"ma_vach_chuan": ["1"], "dam": [5.0]})
    bo_noi = BoNoiBang()
    ket_qua = bo_noi.noi(gia, san_pham)
    assert len(ket_qua) == 0
    assert bo_noi.ti_le_khop == 0.0


def test_bo_nap_nhan_nguon_bat_ky() -> None:
    """Kiem tra BoNap nhan bat ky lop con nao cua NguonDuLieu (o day la NguonLap).

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    gia = pd.DataFrame({"ma_vach": ["0123", "456", "789"], "gia": [1.0, 2.0, 3.0]})
    san_pham = pd.DataFrame({"ma_vach_chuan": ["123", "456"], "ten_sp": ["x", "y"]})
    nguon_gia, nguon_sp = NguonLap(gia), NguonLap(san_pham)
    bo_noi = BoNoiBang()
    bang = BoNap(nguon_gia, nguon_sp, bo_noi).nap()
    assert len(bang) == len(nguon_gia) == 3
    assert len(nguon_sp) == 2
    assert bang["ten_sp"].iloc[:2].tolist() == ["x", "y"]
    assert bo_noi.ti_le_khop == pytest.approx(2 / 3)


def test_bo_nap_nguon_gia_thieu_cot_ma_vach() -> None:
    """Kiem tra BoNap nem LoiHopNhat khi bang cua nguon gia thieu cot ma vach.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    nguon_gia = NguonLap(pd.DataFrame({"gia": [1.0]}))
    nguon_sp = NguonLap(pd.DataFrame({"ma_vach_chuan": ["1"]}))
    with pytest.raises(LoiHopNhat):
        BoNap(nguon_gia, nguon_sp, BoNoiBang()).nap()


def test_nap_du_lieu_mau_giu_so_dong_bang_gia() -> None:
    """Kiem tra nap_du_lieu tren du lieu mau giu so dong bang gia va noi dung san pham.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    bang = nap_du_lieu(MAU)
    assert len(bang) == 54
    assert bang["ma_vach_chuan"].notna().sum() == 53
    assert bang["sp_nutriscore"].notna().sum() == 52
    assert "nang_luong_kcal_100g" in bang.columns
    assert "energy-kcal_100g" not in bang.columns


def test_nap_du_lieu_thieu_thu_muc(tmp_path: Path) -> None:
    """Kiem tra nap_du_lieu nem LoiNapDuLieu khi thu muc du lieu khong co tep nao.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu(tmp_path)


def test_nguon_san_pham_doi_ten_cot() -> None:
    """Kiem tra doi_ten doi ten cot goc, giu cot khoa va bo qua cot khong co trong tep.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    doi_ten = {"product_name": "sp_ten", "khong_co_trong_tep": "bi_bo_qua"}
    bang = NguonSanPham(MAU / "off_san_pham_loc.csv", doi_ten=doi_ten).doc()
    assert "sp_ten" in bang.columns
    assert "product_name" not in bang.columns
    assert "ma_vach_chuan" in bang.columns
    assert "bi_bo_qua" not in bang.columns
