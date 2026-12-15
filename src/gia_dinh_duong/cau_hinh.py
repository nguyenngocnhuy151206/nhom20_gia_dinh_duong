"""Doc va kiem tra tep cau_hinh.yaml."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinh

TEN_TEP_MAC_DINH = "cau_hinh.yaml"
THU_MUC_GOC = Path(__file__).resolve().parents[2]
KHOA_BAT_BUOC = ("nhom", "thanh_vien", "cau_hoi", "seed", "thu_muc", "nguon", "noi")
KHOA_THU_MUC = ("raw", "interim", "processed", "ket_qua")
KHOA_NOI = ("cot_khoa",)
TEN_NGUON = ("gia", "san_pham")
KHOA_NGUON = ("ten", "loai", "duong_dan")
LOAI_HOP_LE = {"gia": "json", "san_pham": "csv"}


def _khoa_thieu(muc: Any, khoa: tuple[str, ...]) -> list[str]:
    """Liet ke cac khoa con thieu trong mot muc; muc khong phai tu dien thi thieu het."""
    if not isinstance(muc, dict):
        return list(khoa)
    return [k for k in khoa if k not in muc]


class CauHinh:
    """Cau hinh da kiem tra cua do an, doc tu mot tep YAML.

    Tham so:
        du_lieu: tu dien noi dung cau hinh (ket qua doc tep YAML).
        thu_muc_goc: thu muc dung de tinh cac duong dan tuong doi.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiCauHinh: khi thieu khoa bat buoc hoac gia tri sai kieu.
    """

    def __init__(self, du_lieu: dict[str, Any], thu_muc_goc: Path) -> None:
        """Luu cau hinh va kiem tra ngay; nem LoiCauHinh neu cau hinh khong hop le.

        Tham so:
            du_lieu: tu dien noi dung cau hinh (ket qua doc tep YAML).
            thu_muc_goc: thu muc dung de tinh cac duong dan tuong doi.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiCauHinh: khi thieu khoa bat buoc hoac gia tri sai kieu.
        """
        self._du_lieu = du_lieu
        self._thu_muc_goc = thu_muc_goc
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> CauHinh:
        """Doc cau hinh tu mot tep YAML.

        Tham so:
            duong_dan: duong dan toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh; cac duong dan tuong doi tinh tu thu muc chua tep.

        Ngoai le:
            LoiCauHinh: khi thieu tep, tep khong phai YAML hop le hoac noi dung sai.
        """
        tep = Path(duong_dan)
        if not tep.is_file():
            raise LoiCauHinh(f"Khong tim thay tep cau hinh: {tep}")
        try:
            du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8-sig"))
        except (yaml.YAMLError, UnicodeDecodeError) as loi:
            raise LoiCauHinh(
                f"Tep cau hinh khong doc duoc (YAML hong hoac sai bang ma): {tep}"
            ) from loi
        if not isinstance(du_lieu, dict):
            raise LoiCauHinh(f"Tep cau hinh phai la mot tu dien o cap ngoai cung: {tep}")
        return cls(du_lieu, tep.resolve().parent)

    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Tim cau_hinh.yaml o thu muc hien tai, roi o thu muc goc cua kho.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh doc tu tep tim thay dau tien.

        Ngoai le:
            LoiCauHinh: khi khong tim thay tep o ca hai noi hoac tep khong hop le.
        """
        for thu_muc in (Path.cwd(), THU_MUC_GOC):
            tep = thu_muc / TEN_TEP_MAC_DINH
            if tep.is_file():
                return cls.tu_tep(tep)
        raise LoiCauHinh(f"Khong tim thay {TEN_TEP_MAC_DINH} o thu muc hien tai hoac {THU_MUC_GOC}")

    def _kiem_tra(self) -> None:
        """Kiem tra khoa bat buoc va kieu gia tri; nem LoiCauHinh neu sai."""
        thieu = [khoa for khoa in KHOA_BAT_BUOC if khoa not in self._du_lieu]
        if thieu:
            raise LoiCauHinh(f"Cau hinh thieu khoa: {', '.join(thieu)}")
        thanh_vien = self._du_lieu["thanh_vien"]
        if not isinstance(thanh_vien, list) or not thanh_vien:
            raise LoiCauHinh("'thanh_vien' phai la danh sach MSSV khong rong")
        seed = self._du_lieu["seed"]
        if not isinstance(seed, int) or isinstance(seed, bool):
            raise LoiCauHinh("'seed' phai la so nguyen")
        for ten_muc, khoa in (("thu_muc", KHOA_THU_MUC), ("noi", KHOA_NOI), ("nguon", TEN_NGUON)):
            thieu = _khoa_thieu(self._du_lieu[ten_muc], khoa)
            if thieu:
                raise LoiCauHinh(f"Muc '{ten_muc}' thieu khoa: {', '.join(thieu)}")
        for ten in KHOA_THU_MUC:
            if not isinstance(self._du_lieu["thu_muc"][ten], str):
                raise LoiCauHinh(f"'thu_muc.{ten}' phai la chuoi duong dan")
        for ten in TEN_NGUON:
            thieu = _khoa_thieu(self._du_lieu["nguon"][ten], KHOA_NGUON)
            if thieu:
                raise LoiCauHinh(f"Muc 'nguon.{ten}' thieu khoa: {', '.join(thieu)}")
            loai = self._du_lieu["nguon"][ten]["loai"]
            if loai != LOAI_HOP_LE[ten]:
                raise LoiCauHinh(
                    f"Muc 'nguon.{ten}.loai' phai la '{LOAI_HOP_LE[ten]}', nhan '{loai}'"
                )
            if not isinstance(self._du_lieu["nguon"][ten]["duong_dan"], str):
                raise LoiCauHinh(f"'nguon.{ten}.duong_dan' phai la chuoi duong dan")

    def muc(self, ten: str) -> dict[str, Any]:
        """Tra ve mot muc tu do cua cau hinh (vi du 'lam_sach', 'phan_tich').

        Tham so:
            ten: ten muc o cap ngoai cung cua tep YAML.

        Tra ve:
            Tu dien noi dung cua muc.

        Ngoai le:
            LoiCauHinh: khi muc khong ton tai hoac khong phai tu dien.
        """
        muc = self._du_lieu.get(ten)
        if not isinstance(muc, dict):
            raise LoiCauHinh(f"Cau hinh thieu muc '{ten}'")
        return dict(muc)

    def thong_tin_nhom(self) -> dict[str, Any]:
        """Thong tin dinh danh nhom de ghi vao tom_tat.json.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien gom ba khoa nhom (chuoi), thanh_vien (danh sach MSSV), cau_hoi (chuoi).

        Ngoai le:
            Khong co.
        """
        return {
            "nhom": str(self._du_lieu["nhom"]),
            "thanh_vien": [str(mssv) for mssv in self._du_lieu["thanh_vien"]],
            "cau_hoi": str(self._du_lieu["cau_hoi"]),
        }

    @property
    def seed(self) -> int:
        """Hat giong co dinh cho moi buoc ngau nhien.

        Tham so:
            Khong co.

        Tra ve:
            Hat giong dang so nguyen.

        Ngoai le:
            Khong co.
        """
        return int(self._du_lieu["seed"])

    @property
    def cot_khoa(self) -> str:
        """Ten cot khoa dung de noi hai nguon.

        Tham so:
            Khong co.

        Tra ve:
            Ten cot.

        Ngoai le:
            Khong co.
        """
        return str(self._du_lieu["noi"]["cot_khoa"])

    def thu_muc(self, ten: str) -> Path:
        """Duong dan thu muc 'raw', 'interim', 'processed' hoac 'ket_qua'.

        Tham so:
            ten: mot trong cac khoa cua muc thu_muc.

        Tra ve:
            Duong dan, tinh tu thu muc chua tep cau hinh.

        Ngoai le:
            LoiCauHinh: khi ten khong co trong muc thu_muc.
        """
        if ten not in KHOA_THU_MUC:
            raise LoiCauHinh(f"Thu muc khong co trong cau hinh: {ten}")
        return self._thu_muc_goc / str(self._du_lieu["thu_muc"][ten])

    def nguon(self, ten: str) -> dict[str, Any]:
        """Mo ta mot nguon du lieu: ten, loai, duong_dan (tuong doi voi thu muc raw).

        Tham so:
            ten: 'gia' hoac 'san_pham'.

        Tra ve:
            Tu dien gom cac khoa ten, loai, duong_dan.

        Ngoai le:
            LoiCauHinh: khi ten khong phai 'gia' hoac 'san_pham'.
        """
        if ten not in TEN_NGUON:
            raise LoiCauHinh(f"Nguon khong co trong cau hinh: {ten}")
        return dict(self._du_lieu["nguon"][ten])
