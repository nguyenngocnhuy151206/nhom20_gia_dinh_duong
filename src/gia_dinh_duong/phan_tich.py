"""Phan tich ty so chi phi dinh duong cua san pham Nutri-Score E so voi A trong cung nhom."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import LoiPhanTich

logger = logging.getLogger(__name__)

NhomSoSanh = tuple[tuple[Any, ...], np.ndarray, np.ndarray]


class BoUocLuong:
    """Gop ty so E/A cua cac nhom bang trung vi va uoc luong khoang tin cay bang bootstrap.

    Tham so:
        so_lan: so vong bootstrap.
        hat_giong: hat giong cua bo sinh so ngau nhien.
        do_tin_cay: muc tin cay cua khoang, trong khoang (0, 1).

    Tra ve:
        Khong co.

    Ngoai le:
        LoiPhanTich: khi so_lan khong duong hoac do_tin_cay ngoai (0, 1).
    """

    def __init__(self, so_lan: int, hat_giong: int, do_tin_cay: float) -> None:
        """Khoi tao bo uoc luong va kiem tra tham so.

        Tham so:
            so_lan: so vong bootstrap.
            hat_giong: hat giong cua bo sinh so ngau nhien.
            do_tin_cay: muc tin cay cua khoang, trong khoang (0, 1).

        Tra ve:
            Khong co.

        Ngoai le:
            LoiPhanTich: khi tham so khong hop le.
        """
        if so_lan <= 0:
            raise LoiPhanTich(f"so_lan_bootstrap phai la so nguyen duong: {so_lan}")
        if not 0 < do_tin_cay < 1:
            raise LoiPhanTich(f"do_tin_cay phai nam trong (0, 1): {do_tin_cay}")
        self._so_lan = so_lan
        self._hat_giong = hat_giong
        self._do_tin_cay = do_tin_cay

    @staticmethod
    def ty_so_nhom(a: np.ndarray, e: np.ndarray) -> float:
        """Ty so cua mot nhom: trung vi gia hang E chia trung vi gia hang A.

        Tham so:
            a: mang gia cac san pham hang A cua nhom (khong co NaN).
            e: mang gia cac san pham hang E cua nhom (khong co NaN).

        Tra ve:
            Ty so trung vi E / trung vi A.

        Ngoai le:
            Khong co.
        """
        return float(np.median(e) / np.median(a))

    @staticmethod
    def gop(ty_so: np.ndarray) -> np.ndarray:
        """Gop ty so cac nhom theo truc 0 bang trung vi (moi nhom nang nhu nhau).

        Tham so:
            ty_so: mang 1 chieu (moi nhom mot so) hoac ma tran so_nhom x so_lan.

        Tra ve:
            Mot so (mang 0 chieu) voi dau vao 1 chieu, hoac mang do dai so_lan voi ma tran.

        Ngoai le:
            Khong co.
        """
        return np.median(ty_so, axis=0)

    def diem(self, cac_nhom: list[NhomSoSanh]) -> float:
        """Uoc luong diem: gop ty so cua cac nhom thanh mot con so.

        Tham so:
            cac_nhom: danh sach (khoa nhom, mang A, mang E) cua cac nhom du nguong.

        Tra ve:
            Ty so gop (so thuc Python).

        Ngoai le:
            LoiPhanTich: khi cac_nhom rong.
        """
        if not cac_nhom:
            raise LoiPhanTich("Khong co nhom nao de uoc luong ty so")
        ty_so = np.array([self.ty_so_nhom(a, e) for _, a, e in cac_nhom])
        return float(self.gop(ty_so))

    def uoc_luong(self, cac_nhom: list[NhomSoSanh]) -> dict[str, float]:
        """Uoc luong diem va khoang tin cay bootstrap lay mau lai trong tung nhom.

        Moi lan goi tao lai bo sinh so tu hat_giong, nen cung dau vao luon cho cung ket qua.
        Moi vong lay mau lai co hoan lai cac san pham A va E trong tung nhom (giu nguyen so
        san pham), tinh lai ty so tung nhom roi gop bang cung cach gop voi uoc luong diem.

        Tham so:
            cac_nhom: danh sach (khoa nhom, mang A, mang E) cua cac nhom du nguong.

        Tra ve:
            Tu dien {"ty_so", "duoi", "tren"}, gia tri la so thuc Python.

        Ngoai le:
            LoiPhanTich: khi cac_nhom rong.
        """
        ty_so_diem = self.diem(cac_nhom)
        rng = np.random.default_rng(self._hat_giong)
        mau = np.empty((len(cac_nhom), self._so_lan))
        for i, (_, a, e) in enumerate(cac_nhom):
            trung_vi_a = np.median(a[rng.integers(0, len(a), (self._so_lan, len(a)))], axis=1)
            trung_vi_e = np.median(e[rng.integers(0, len(e), (self._so_lan, len(e)))], axis=1)
            mau[i] = trung_vi_e / trung_vi_a
        alpha = (1 - self._do_tin_cay) / 2
        duoi, tren = np.quantile(self.gop(mau), [alpha, 1 - alpha])
        return {"ty_so": ty_so_diem, "duoi": float(duoi), "tren": float(tren)}


class BoPhanTich:
    """Tra loi cau hoi nghien cuu: ty so chi phi E/A trong cung nhom thuc pham.

    Tham so:
        uoc_luong: bo uoc luong dung de gop ty so va tinh khoang tin cay.
        cau_hinh: doi tuong cau hinh cua do an (doc muc phan_tich va cot_hang,
            hang_nutriscore cua muc lam_sach).

    Tra ve:
        Khong co.

    Ngoai le:
        LoiPhanTich: khi muc lam_sach thieu cot_hang hoac hang_nutriscore.
    """

    def __init__(self, uoc_luong: BoUocLuong, cau_hinh: CauHinh) -> None:
        """Khoi tao bo phan tich voi bo uoc luong va cau hinh.

        Tham so:
            uoc_luong: bo uoc luong da khoi tao.
            cau_hinh: doi tuong cau hinh da kiem tra.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiPhanTich: khi muc lam_sach thieu cot_hang hoac hang_nutriscore.
        """
        muc_ls = cau_hinh.muc("lam_sach")
        if "cot_hang" not in muc_ls or "hang_nutriscore" not in muc_ls:
            raise LoiPhanTich("Cau hinh lam_sach thieu khoa cot_hang hoac hang_nutriscore")
        self._uoc_luong = uoc_luong
        self._muc = cau_hinh.muc("phan_tich")
        self._cot_hang = str(muc_ls["cot_hang"])
        self._hang_hop_le = [str(hang).lower() for hang in muc_ls["hang_nutriscore"]]

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> BoPhanTich:
        """Tao BoPhanTich va BoUocLuong tu cau hinh (muc phan_tich va seed).

        Tham so:
            cau_hinh: doi tuong cau hinh da kiem tra.

        Tra ve:
            Doi tuong BoPhanTich.

        Ngoai le:
            LoiPhanTich: khi muc phan_tich thieu khoa cua bo uoc luong hoac gia tri khong hop le.
        """
        muc = cau_hinh.muc("phan_tich")
        thieu = [khoa for khoa in ("so_lan_bootstrap", "do_tin_cay") if khoa not in muc]
        if thieu:
            raise LoiPhanTich(f"Cau hinh phan_tich thieu khoa: {thieu}")
        uoc_luong = BoUocLuong(
            so_lan=int(muc["so_lan_bootstrap"]),
            hat_giong=cau_hinh.seed,
            do_tin_cay=float(muc["do_tin_cay"]),
        )
        return cls(uoc_luong=uoc_luong, cau_hinh=cau_hinh)

    def _lay(self, khoa: str) -> Any:
        """Lay mot khoa cua muc phan_tich; thieu khoa thi nem LoiPhanTich."""
        if khoa not in self._muc:
            raise LoiPhanTich(f"Cau hinh phan_tich thieu khoa: {khoa}")
        return self._muc[khoa]

    def _thuoc_do(self) -> dict[str, str]:
        """Tu dien ten thuoc do (dung trong khoa ket qua) -> ten cot gia cua bang sach."""
        return {str(ten): str(cot) for ten, cot in self._lay("thuoc_do").items()}

    def _cot_nhom(self) -> list[str]:
        """Cac cot dung de chia nhom thuc pham cho phan tich chinh."""
        return [str(cot) for cot in self._lay("cot_nhom")]

    def _hang_so_sanh(self) -> tuple[str, str]:
        """Cap (hang tot, hang kem) can so sanh, viet thuong; sai dinh dang thi nem LoiPhanTich."""
        hang = [str(gia_tri).lower() for gia_tri in self._lay("hang_so_sanh")]
        if len(hang) != 2 or any(gia_tri not in self._hang_hop_le for gia_tri in hang):
            raise LoiPhanTich(f"hang_so_sanh phai gom 2 hang thuoc {self._hang_hop_le}: {hang}")
        return hang[0], hang[1]

    def _cot_bat_buoc(self) -> list[str]:
        """Cac cot ma tra_loi_cau_hoi can co trong bang sach."""
        return [
            "ma_vach_chuan",
            "id_gia",
            self._cot_hang,
            *self._cot_nhom(),
            *self._thuoc_do().values(),
        ]

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cot_can: list[str]) -> None:
        """Kiem tra df co du cac cot trong cot_can; thieu thi nem LoiPhanTich."""
        thieu = sorted(set(cot_can) - set(df.columns))
        if thieu:
            raise LoiPhanTich(f"Bang du lieu thieu cac cot: {thieu}")

    def gop_san_pham(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gop bang luot ghi gia ve muc san pham: moi ma vach mot dong.

        Cot hang va cac cot trong cot_nhom lay gia tri dau tien khac thieu;
        cac cot gia trong thuoc_do lay trung vi cac luot ghi; them cot so_luot_gia.

        Tham so:
            df: bang sach, moi dong mot luot ghi gia.

        Tra ve:
            Bang san pham sap xep theo ma_vach_chuan, chi muc 0..n-1.

        Ngoai le:
            LoiPhanTich: khi df thieu cot can thiet hoac cau hinh phan_tich thieu khoa.
        """
        self._kiem_tra_cot(df, self._cot_bat_buoc())
        cot_giu = [self._cot_hang, *self._cot_nhom()]
        cot_gia = list(self._thuoc_do().values())
        return (
            df.groupby("ma_vach_chuan", sort=True)
            .agg(
                **{cot: (cot, "first") for cot in cot_giu},
                **{cot: (cot, "median") for cot in cot_gia},
                so_luot_gia=("id_gia", "size"),
            )
            .reset_index()
        )

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh.

        Moi nhom (ke ca nhom co gia tri thieu o cot trong theo) co cot so_dong va cot
        trung_vi_<cot> cho moi cot so (khong tinh cot bool va cac cot trong theo).

        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, sap xep theo cac cot trong theo; bang rong neu df rong.

        Ngoai le:
            LoiPhanTich: khi theo rong hoac mot ten cot trong theo khong co trong df.
        """
        if not theo:
            raise LoiPhanTich("Danh sach cot theo khong duoc rong")
        self._kiem_tra_cot(df, theo)
        cot_so = [cot for cot in df.select_dtypes(include="number").columns if cot not in theo]
        cac_nhom = df.groupby(theo, sort=True, dropna=False)
        ket_qua = cac_nhom.size().rename("so_dong").to_frame()
        if cot_so:
            ket_qua = ket_qua.join(cac_nhom[cot_so].median().add_prefix("trung_vi_"))
        return ket_qua.reset_index()

    def _lay_cac_nhom(
        self, bang_sp: pd.DataFrame, cot_nhom: list[str], cot: str
    ) -> list[NhomSoSanh]:
        """Cac nhom du so_sp_toi_thieu san pham o ca hai hang so sanh, theo thu tu khoa nhom."""
        hang_tot, hang_kem = self._hang_so_sanh()
        nguong = int(self._lay("so_sp_toi_thieu"))
        la_hai_hang = bang_sp[self._cot_hang].isin([hang_tot, hang_kem])
        co_gia = bang_sp[la_hai_hang & bang_sp[cot].notna()].dropna(subset=cot_nhom)
        cac_nhom: list[NhomSoSanh] = []
        for khoa, nhom in co_gia.groupby(cot_nhom, sort=True):
            a = nhom.loc[nhom[self._cot_hang] == hang_tot, cot].to_numpy(dtype=float)
            e = nhom.loc[nhom[self._cot_hang] == hang_kem, cot].to_numpy(dtype=float)
            if len(a) >= nguong and len(e) >= nguong:
                cac_nhom.append((khoa if isinstance(khoa, tuple) else (khoa,), a, e))
        return cac_nhom

    def bang_theo_nhom(self, bang_sp: pd.DataFrame, cot_nhom: list[str]) -> pd.DataFrame:
        """Bang ty so E/A cua tung nhom du nguong, cho moi thuoc do.

        Tham so:
            bang_sp: bang san pham (ket qua cua gop_san_pham).
            cot_nhom: cac cot dung de chia nhom.

        Tra ve:
            Bang co cac cot thuoc_do, <cac cot nhom>, so_sp_a, so_sp_e, trung_vi_a,
            trung_vi_e, ty_so; moi dong mot (thuoc do, nhom).

        Ngoai le:
            LoiPhanTich: khi cau hinh phan_tich thieu khoa hoac hang_so_sanh khong hop le.
        """
        dong = []
        for ten, cot in self._thuoc_do().items():
            for khoa, a, e in self._lay_cac_nhom(bang_sp, cot_nhom, cot):
                dong.append(
                    {
                        "thuoc_do": ten,
                        **dict(zip(cot_nhom, khoa)),
                        "so_sp_a": len(a),
                        "so_sp_e": len(e),
                        "trung_vi_a": float(np.median(a)),
                        "trung_vi_e": float(np.median(e)),
                        "ty_so": self._uoc_luong.ty_so_nhom(a, e),
                    }
                )
        cot_ket_qua = [
            "thuoc_do",
            *cot_nhom,
            "so_sp_a",
            "so_sp_e",
            "trung_vi_a",
            "trung_vi_e",
            "ty_so",
        ]
        return pd.DataFrame(dong, columns=cot_ket_qua)

    def _ket_qua_thuoc_do(self, bang_sp: pd.DataFrame, ten: str, cot: str) -> dict[str, float]:
        """Ty so va khoang tin cay cua mot thuoc do; khong co nhom du nguong thi bao loi."""
        cac_nhom = self._lay_cac_nhom(bang_sp, self._cot_nhom(), cot)
        if not cac_nhom:
            raise LoiPhanTich(
                f"Thuoc do {ten}: khong co nhom nao du {self._lay('so_sp_toi_thieu')} san pham "
                "o ca hai hang so sanh"
            )
        uoc = self._uoc_luong.uoc_luong(cac_nhom)
        logger.info(
            "Thuoc do %s: ty so %.3f (%.3f - %.3f), %d nhom, %d san pham",
            ten,
            uoc["ty_so"],
            uoc["duoi"],
            uoc["tren"],
            len(cac_nhom),
            sum(len(a) + len(e) for _, a, e in cac_nhom),
        )
        return {
            f"ty_so_{ten}": uoc["ty_so"],
            f"ty_so_{ten}_duoi": uoc["duoi"],
            f"ty_so_{ten}_tren": uoc["tren"],
        }

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tra loi cau hoi: san pham hang E ton tien gap bao nhieu lan hang A trong cung nhom.

        Tham so:
            df: bang sach, moi dong mot luot ghi gia.

        Tra ve:
            Tu dien gom, voi moi thuoc do <ten>: ty_so_<ten>, ty_so_<ten>_duoi,
            ty_so_<ten>_tren (khoang tin cay theo do_tin_cay); them bang_theo_nhom
            (DataFrame, chay.py ghi ra CSV).

        Ngoai le:
            LoiPhanTich: khi df thieu cot, df rong, hoac mot thuoc do khong co nhom du nguong.
        """
        self._kiem_tra_cot(df, self._cot_bat_buoc())
        if df.empty:
            raise LoiPhanTich("Bang du lieu rong, khong phan tich duoc")
        bang_sp = self.gop_san_pham(df)
        logger.info("Phan tich: %d luot ghi gia vao, %d san pham", len(df), len(bang_sp))
        ket_qua: dict[str, object] = {}
        for ten, cot in self._thuoc_do().items():
            ket_qua.update(self._ket_qua_thuoc_do(bang_sp, ten, cot))
        ket_qua["bang_theo_nhom"] = self.bang_theo_nhom(bang_sp, self._cot_nhom())
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cot so_dong va trung vi cac cot so.

    Ngoai le:
        LoiPhanTich: khi theo rong hoac mot ten cot trong theo khong co trong df.
    """
    return BoPhanTich.tu_cau_hinh(CauHinh.mac_dinh()).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi nghien cuu tren bang sach theo cau hinh mac dinh.

    Tham so:
        df: bang sach, moi dong mot luot ghi gia.

    Tra ve:
        Tu dien ket qua, xem BoPhanTich.tra_loi_cau_hoi.

    Ngoai le:
        LoiPhanTich: khi df thieu cot, df rong, hoac mot thuoc do khong co nhom du nguong.
    """
    return BoPhanTich.tu_cau_hinh(CauHinh.mac_dinh()).tra_loi_cau_hoi(df)
