"""Nap hai nguon (Open Prices dang JSON, Open Food Facts dang CSV) va noi theo ma vach."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import LoiHopNhat, LoiNapDuLieu, NguonDuLieu

logger = logging.getLogger(__name__)


class NguonGia(NguonDuLieu):
    """Doc cac trang JSON cua Open Prices trong mot thu muc va lam phang thanh bang.

    Tham so:
        thu_muc: thu muc chua cac tep trang_*.json (tim ca trong thu muc con).
        ten_nguon: ten de doc cua nguon, dung khi ghi nhat ky.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, thu_muc: str | Path, ten_nguon: str = "open prices") -> None:
        """Khoi tao nguon gia voi thu muc chua cac trang JSON.

        Tham so:
            thu_muc: thu muc chua cac tep trang_*.json.
            ten_nguon: ten de doc cua nguon.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        super().__init__(ten_nguon)
        self._thu_muc = Path(thu_muc)

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh, thu_muc_raw: str | Path) -> NguonGia:
        """Dung nguon gia tu cau hinh: thu muc lay tu muc nguon.gia.

        Tham so:
            cau_hinh: cau hinh da kiem tra cua do an.
            thu_muc_raw: thu muc chua du lieu tho.

        Tra ve:
            Doi tuong NguonGia tro toi thu muc gia trong thu_muc_raw.

        Ngoai le:
            Khong co.
        """
        muc = cau_hinh.nguon("gia")
        return cls(Path(thu_muc_raw) / muc["duong_dan"], str(muc["ten"]))

    @staticmethod
    def lam_phang(ban_ghi: dict[str, Any]) -> dict[str, Any]:
        """Bien mot ban ghi gia long nhau thanh mot dong phang (khong lay truong owner).

        Tham so:
            ban_ghi: mot phan tu trong danh sach items cua trang JSON.

        Tra ve:
            Tu dien cac cot cua bang gia; truong thieu duoc dat la None.

        Ngoai le:
            Khong co.
        """
        san_pham = ban_ghi.get("product") or {}
        vi_tri = ban_ghi.get("location") or {}
        return {
            "id_gia": ban_ghi.get("id"),
            "id_cua_hang": ban_ghi.get("location_id"),
            "id_bang_chung": ban_ghi.get("proof_id"),
            "ngay": ban_ghi.get("date"),
            "loai": ban_ghi.get("type"),
            "ma_vach": ban_ghi.get("product_code"),
            "gia": ban_ghi.get("price"),
            "tien_te": ban_ghi.get("currency"),
            "don_vi_gia": ban_ghi.get("price_per"),
            "giam_gia": ban_ghi.get("price_is_discounted"),
            "gia_goc": ban_ghi.get("price_without_discount"),
            "ten_nguoi_nhap": ban_ghi.get("product_name"),
            "ten_sp": san_pham.get("product_name"),
            "thuong_hieu": san_pham.get("brands"),
            "nhan_danh_muc": san_pham.get("categories_tags"),
            "nutriscore": san_pham.get("nutriscore_grade"),
            "nova": san_pham.get("nova_group"),
            "khoi_luong": san_pham.get("product_quantity"),
            "don_vi_khoi_luong": san_pham.get("product_quantity_unit"),
            "loai_cua_hang": vi_tri.get("type"),
            "ten_cua_hang": vi_tri.get("osm_name"),
            "chuoi": vi_tri.get("osm_brand"),
            "thanh_pho": vi_tri.get("osm_address_city"),
            "quoc_gia": vi_tri.get("osm_address_country_code"),
        }

    def _doc_tho(self) -> pd.DataFrame:
        """Doc moi tep trang_*.json (theo thu tu ten) va tra ve bang gia.

        Tham so:
            Khong co.

        Tra ve:
            Bang gia, moi dong la mot luot ghi gia.

        Ngoai le:
            LoiNapDuLieu: khi thieu thu muc, khong co tep trang hoac JSON khong hop le.
        """
        if not self._thu_muc.is_dir():
            raise LoiNapDuLieu(f"Khong tim thay thu muc gia: {self._thu_muc}")
        cac_tep = sorted(self._thu_muc.rglob("trang_*.json"))
        if not cac_tep:
            raise LoiNapDuLieu(f"Thu muc gia khong co tep trang_*.json: {self._thu_muc}")
        dong: list[dict[str, Any]] = []
        for tep in cac_tep:
            try:
                danh_sach = json.loads(tep.read_text(encoding="utf-8"))["items"]
            except (json.JSONDecodeError, UnicodeDecodeError, KeyError, TypeError) as loi:
                raise LoiNapDuLieu(f"Tep JSON khong hop le: {tep}") from loi
            for ban_ghi in danh_sach:
                dong.append(self.lam_phang(ban_ghi))
        bang = pd.DataFrame(dong, columns=list(self.lam_phang({})))
        logger.info("Doc %s: %d tep", self.ten_nguon, len(cac_tep))
        return bang


class NguonSanPham(NguonDuLieu):
    """Doc tep CSV Open Food Facts da loc; cot khoa luon duoc doc dang chuoi.

    Tham so:
        tep_csv: duong dan tep CSV.
        cot_khoa: ten cot ma vach chuan trong tep.
        ten_nguon: ten de doc cua nguon, dung khi ghi nhat ky.
        doi_ten: ten cot goc trong tep CSV -> ten cot cua do an.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(
        self,
        tep_csv: str | Path,
        cot_khoa: str = "ma_vach_chuan",
        ten_nguon: str = "open food facts",
        doi_ten: dict[str, str] | None = None,
    ) -> None:
        """Khoi tao nguon san pham voi duong dan tep CSV va ten cot khoa.

        Tham so:
            tep_csv: duong dan tep CSV.
            cot_khoa: ten cot ma vach chuan trong tep.
            ten_nguon: ten de doc cua nguon.
            doi_ten: ten cot goc trong tep CSV -> ten cot cua do an;
                cot khong co trong tep bi bo qua.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        super().__init__(ten_nguon)
        self._tep = Path(tep_csv)
        self._cot_khoa = cot_khoa
        self._doi_ten = dict(doi_ten or {})

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh, thu_muc_raw: str | Path) -> NguonSanPham:
        """Dung nguon san pham tu cau hinh: ten tep lay tu muc nguon.san_pham.

        Tham so:
            cau_hinh: cau hinh da kiem tra cua do an.
            thu_muc_raw: thu muc chua du lieu tho.

        Tra ve:
            Doi tuong NguonSanPham tro toi tep CSV trong thu_muc_raw.

        Ngoai le:
            Khong co.
        """
        muc = cau_hinh.nguon("san_pham")
        return cls(
            Path(thu_muc_raw) / muc["duong_dan"],
            cau_hinh.cot_khoa,
            str(muc["ten"]),
            muc.get("ten_cot"),
        )

    def _doc_tho(self) -> pd.DataFrame:
        """Doc tep CSV va tra ve bang san pham.

        Tham so:
            Khong co.

        Tra ve:
            Bang san pham, moi dong la mot ma vach.

        Ngoai le:
            LoiNapDuLieu: khi thieu tep, khong doc duoc CSV hoac thieu cot khoa.
        """
        if not self._tep.is_file():
            raise LoiNapDuLieu(f"Khong tim thay tep san pham: {self._tep}")
        try:
            bang = pd.read_csv(
                self._tep, dtype={self._cot_khoa: str}, encoding="utf-8-sig", low_memory=False
            )
        except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as loi:
            raise LoiNapDuLieu(f"Khong doc duoc tep san pham: {self._tep}") from loi
        if self._cot_khoa not in bang.columns:
            raise LoiNapDuLieu(f"Tep san pham thieu cot khoa '{self._cot_khoa}': {self._tep}")
        bang = bang.rename(columns=self._doi_ten)
        return bang


class BoNoiBang:
    """Noi bang gia voi bang san pham theo ma vach, giu nguyen so dong cua bang gia.

    Tham so:
        cot_ma_vach: ten cot ma vach tho ben bang gia.
        cot_khoa: ten cot khoa chuan, co san ben bang san pham va duoc tao ben bang gia.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, cot_ma_vach: str = "ma_vach", cot_khoa: str = "ma_vach_chuan") -> None:
        """Khoi tao bo noi voi ten cot ma vach tho va cot khoa chuan.

        Tham so:
            cot_ma_vach: ten cot ma vach tho ben bang gia.
            cot_khoa: ten cot khoa chuan.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._cot_ma_vach = cot_ma_vach
        self._cot_khoa = cot_khoa
        self._ti_le_khop = 0.0

    @property
    def ti_le_khop(self) -> float:
        """Ti le dong gia khop duoc san pham o lan noi gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Ti le tu 0 den 1 (0 neu chua noi hoac bang gia rong).

        Ngoai le:
            Khong co.
        """
        return self._ti_le_khop

    @staticmethod
    def chuan_ma_vach(ma_vach: pd.Series) -> pd.Series:
        """Bo khoang trang va cac so 0 o dau cua ma vach; chuoi rong thanh NaN.

        Tham so:
            ma_vach: cot ma vach tho.

        Tra ve:
            Cot ma vach da chuan hoa (kieu chuoi).

        Ngoai le:
            Khong co.
        """
        ma = ma_vach.astype("string").str.strip().str.lstrip("0")
        return ma.mask(ma == "")

    def noi(self, gia: pd.DataFrame, san_pham: pd.DataFrame) -> pd.DataFrame:
        """Noi trai bang gia voi bang san pham theo ma vach chuan.

        Tham so:
            gia: bang gia (moi dong mot luot ghi gia).
            san_pham: bang san pham.

        Tra ve:
            Bang gia kem cac cot san pham; so dong va chi muc bang bang gia.

        Ngoai le:
            LoiHopNhat: khi thieu cot ma vach, quan he khong phai many_to_one, hoac so dong doi.
        """
        if self._cot_ma_vach not in gia.columns:
            raise LoiHopNhat(f"Bang gia thieu cot ma vach '{self._cot_ma_vach}'")
        if self._cot_khoa not in san_pham.columns:
            raise LoiHopNhat(f"Bang san pham thieu cot khoa '{self._cot_khoa}'")
        gia = gia.copy()
        gia[self._cot_khoa] = self.chuan_ma_vach(gia[self._cot_ma_vach])
        san_pham = san_pham.copy()
        san_pham[self._cot_khoa] = self.chuan_ma_vach(san_pham[self._cot_khoa])
        san_pham = san_pham[san_pham[self._cot_khoa].notna()]
        so_dong_san_pham = len(san_pham)
        san_pham = san_pham.drop_duplicates(self._cot_khoa, keep="last")
        logger.info("Bang san pham: %d dong, bo trung con %d dong", so_dong_san_pham, len(san_pham))
        try:
            ket_qua = gia.merge(
                san_pham, on=self._cot_khoa, how="left", validate="many_to_one", indicator=True
            )
        except pd.errors.MergeError as loi:
            raise LoiHopNhat("Phep noi khong phai many_to_one") from loi
        if len(ket_qua) != len(gia):
            raise LoiHopNhat(f"Phep noi lam doi so dong: {len(gia)} -> {len(ket_qua)}")
        ket_qua.index = gia.index
        self._ti_le_khop = float((ket_qua["_merge"] == "both").mean()) if len(ket_qua) else 0.0
        ket_qua = ket_qua.drop(columns="_merge")
        logger.info("Noi bang: %d dong, ti le khop ma vach %.3f", len(ket_qua), self._ti_le_khop)
        return ket_qua


class BoNap:
    """Doc nguon gia va nguon san pham roi noi thanh mot bang theo ma vach.

    Tham so:
        nguon_gia: nguon tra ve bang gia (bat ky lop con nao cua NguonDuLieu).
        nguon_san_pham: nguon tra ve bang san pham (bat ky lop con nao cua NguonDuLieu).
        bo_noi: bo noi hai bang theo ma vach.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(
        self, nguon_gia: NguonDuLieu, nguon_san_pham: NguonDuLieu, bo_noi: BoNoiBang
    ) -> None:
        """Khoi tao bo nap voi hai nguon va bo noi.

        Tham so:
            nguon_gia: nguon tra ve bang gia.
            nguon_san_pham: nguon tra ve bang san pham.
            bo_noi: bo noi hai bang theo ma vach.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self._nguon_gia = nguon_gia
        self._nguon_san_pham = nguon_san_pham
        self._bo_noi = bo_noi

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh, thu_muc_raw: str | Path) -> BoNap:
        """Dung bo nap tu cau hinh: nguon gia JSON, nguon san pham CSV, cot khoa chuan.

        Tham so:
            cau_hinh: cau hinh da kiem tra cua do an.
            thu_muc_raw: thu muc chua du lieu tho.

        Tra ve:
            Doi tuong BoNap san sang goi nap().

        Ngoai le:
            Khong co.
        """
        return cls(
            NguonGia.tu_cau_hinh(cau_hinh, thu_muc_raw),
            NguonSanPham.tu_cau_hinh(cau_hinh, thu_muc_raw),
            BoNoiBang(cot_khoa=cau_hinh.cot_khoa),
        )

    def nap(self) -> pd.DataFrame:
        """Doc hai nguon roi noi bang gia voi bang san pham (khong ghi tep).

        Tham so:
            Khong co.

        Tra ve:
            Bang gia da noi voi san pham; so dong bang so dong cua nguon gia.

        Ngoai le:
            LoiNapDuLieu: khi khong doc duoc mot trong hai nguon.
            LoiHopNhat: khi phep noi khong hop le.
        """
        gia = self._nguon_gia.doc()
        san_pham = self._nguon_san_pham.doc()
        logger.info("Nguon da doc: %r; %r", self._nguon_gia, self._nguon_san_pham)
        bang = self._bo_noi.noi(gia, san_pham)
        logger.info(
            "Nap du lieu xong: %d dong gia + %d dong san pham -> %d dong, ti le khop %.3f",
            len(self._nguon_gia),
            len(self._nguon_san_pham),
            len(bang),
            self._bo_noi.ti_le_khop,
        )
        return bang


def nap_theo_cau_hinh(duong_dan: str | Path, cau_hinh: CauHinh) -> pd.DataFrame:
    """Nap hai nguon trong thu muc du lieu tho theo cau hinh cho truoc (khong ghi tep).

    Tham so:
        duong_dan: thu muc chua du lieu tho (ten tep con lay tu cau hinh).
        cau_hinh: cau hinh da kiem tra.

    Tra ve:
        Bang gia da noi voi san pham theo ma vach.

    Ngoai le:
        LoiNapDuLieu: khi khong doc duoc mot trong hai nguon.
        LoiHopNhat: khi phep noi khong hop le.
    """
    return BoNap.tu_cau_hinh(cau_hinh, duong_dan).nap()


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap hai nguon trong thu muc du lieu tho theo cau hinh mac dinh (khong ghi tep).

    Tham so:
        duong_dan: thu muc chua du lieu tho (ten tep con lay tu cau hinh mac dinh).

    Tra ve:
        Bang gia da noi voi san pham theo ma vach.

    Ngoai le:
        LoiNapDuLieu: khi khong doc duoc mot trong hai nguon.
        LoiHopNhat: khi phep noi khong hop le.
        LoiCauHinh: khi khong tim thay hoac khong hop le cau_hinh.yaml.
    """
    return nap_theo_cau_hinh(duong_dan, CauHinh.mac_dinh())
