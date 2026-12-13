"""Cac lop nen cua do an: ngoai le tu dinh nghia va lop truu tuong nguon du lieu."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod

import pandas as pd

logger = logging.getLogger(__name__)


class LoiDoAn(Exception):
    """Lop goc cua moi loi do an nay chu dong nem ra.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class LoiCauHinh(LoiDoAn):
    """Tep cau hinh thieu, sai dinh dang hoac co gia tri khong hop le.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class LoiNapDuLieu(LoiDoAn):
    """Khong doc duoc mot nguon du lieu (thieu tep, thieu cot, file JSON hong).

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class LoiHopNhat(LoiDoAn):
    """Phep noi hai nguon lam doi so dong hoac vi pham quan he khoa.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class LoiLamSach(LoiDoAn):
    """Du lieu dau vao thieu cot bat buoc hoac khong hop le de lam sach.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class LoiPhanTich(LoiDoAn):
    """Du lieu khong du hoac khong hop le de phan tich.

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class LoiBieuDo(LoiDoAn):
    """Khong ve hoac khong luu duoc bieu do (du lieu khong du, thieu cot, loi ghi tep).

    Tham so:
        Khong co.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    ...


class NguonDuLieu(ABC):
    """Nguon du lieu truu tuong: moi nguon cu the biet cach doc ra mot DataFrame.

    Lop cha lo phan chung (ghi nhat ky, nho so dong); lop con chi viet _doc_tho.

    Tham so:
        ten_nguon: ten de doc cua nguon, dung khi ghi nhat ky.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, ten_nguon: str) -> None:
        """Khoi tao nguon voi ten de doc; so dong da doc ban dau la 0.

        Tham so:
            ten_nguon: ten de doc cua nguon, dung khi ghi nhat ky.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._ten_nguon = ten_nguon
        self._so_dong = 0

    @property
    def ten_nguon(self) -> str:
        """Ten de doc cua nguon, dung khi ghi nhat ky va tom_tat.json.

        Tham so:
            Khong co.

        Tra ve:
            Ten nguon dang chuoi.

        Ngoai le:
            Khong co.
        """
        return self._ten_nguon

    def doc(self) -> pd.DataFrame:
        """Doc toan bo nguon, ghi nhat ky va nho so dong (khong ghi tep nao).

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu cua nguon, moi dong la mot ban ghi.

        Ngoai le:
            LoiNapDuLieu: khi khong doc duoc nguon.
        """
        bang = self._doc_tho()
        self._so_dong = len(bang)
        logger.info("Doc %s: %d dong, %d cot", self._ten_nguon, len(bang), bang.shape[1])
        return bang

    @abstractmethod
    def _doc_tho(self) -> pd.DataFrame:
        """Phan rieng cua tung nguon: doc du lieu goc va tra ve mot DataFrame.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu cua nguon, moi dong la mot ban ghi.

        Ngoai le:
            LoiNapDuLieu: khi khong doc duoc nguon.
        """
        ...

    def __len__(self) -> int:
        """So dong cua lan doc gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So dong da doc (0 neu chua doc).

        Ngoai le:
            Khong co.
        """
        return self._so_dong

    def __repr__(self) -> str:
        """Chuoi mo ta nguon gom ten lop, ten nguon va so dong da doc.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi dang NguonGia(ten='...', so_dong=...).

        Ngoai le:
            Khong co.
        """
        return f"{type(self).__name__}(ten={self._ten_nguon!r}, so_dong={self._so_dong})"
