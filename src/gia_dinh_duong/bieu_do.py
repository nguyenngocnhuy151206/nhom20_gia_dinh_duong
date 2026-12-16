"""Tao va luu cac bieu do phan tich tu du lieu da duoc xu ly."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axis import Axis
from matplotlib.patches import Patch
from matplotlib.ticker import LogLocator, ScalarFormatter

from .cau_hinh import CauHinh
from .lop_co_so import LoiBieuDo, LoiPhanTich
from .phan_tich import BoPhanTich

logger = logging.getLogger(__name__)


class BieuDo:
    """Ve cac bieu do ket qua tu bang da duoc lam sach va luu thanh tep .png.

    Tham so:
        phan_tich: doi tuong BoPhanTich.
        cau_hinh: doi tuong CauHinh.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiBieuDo: khi cau hinh bieu_do thieu khoa hoac khong khop voi phan_tich, lam_sach.
    """

    _KHOA_HINH = (
        "pheu_du_lieu",
        "co_cau_nutriscore",
        "chi_phi_a_e",
        "ty_so_theo_nhom",
        "ty_so_e_tren_a",
        "dinh_duong_a_e",
    )

    def __init__(self, phan_tich: BoPhanTich, cau_hinh: CauHinh) -> None:
        """Khoi tao BieuDo voi bo phan tich va cac cau hinh can dung.

        Tham so:
            phan_tich: doi tuong BoPhanTich, dung de gop san pham va tra loi cau hoi.
            cau_hinh: doi tuong CauHinh.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiBieuDo: khi so cot nhom khac 1, thieu khoa cau hinh hoac cau hinh khong khop
            hay khong du 6 hinh.
        """
        muc_ls = cau_hinh.muc("lam_sach")
        muc_pt = cau_hinh.muc("phan_tich")
        muc_bd = cau_hinh.muc("bieu_do")
        self._phan_tich = phan_tich
        # Cau hinh bieu do
        self._dpi = int(self._lay(muc_bd, "dpi"))
        self._so_nhom_hien_thi = int(self._lay(muc_bd, "so_nhom_hien_thi"))
        self._thuoc_do_dinh_duong = self._lay(muc_bd, "thuoc_do_dinh_duong")
        self._nhan_thuoc_do = dict(self._lay(muc_bd, "nhan_thuoc_do"))
        self._mau_hang = dict(self._lay(muc_bd, "mau_hang"))
        self._cot_dinh_duong = dict(self._lay(muc_bd, "cot_dinh_duong"))
        self._ten_hinh = dict(self._lay(muc_bd, "ten_hinh"))
        # Cau hinh lam sach
        self._cot_hang = self._lay(muc_ls, "cot_hang")
        self._hang = list(self._lay(muc_ls, "hang_nutriscore"))
        # Cau hinh phan tich
        self._hang_tot, self._hang_kem = self._lay(muc_pt, "hang_so_sanh")
        self._thuoc_do = dict(self._lay(muc_pt, "thuoc_do"))
        self._cot_nhom = list(self._lay(muc_pt, "cot_nhom"))
        self._do_tin_cay = float(self._lay(muc_pt, "do_tin_cay"))
        if len(self._cot_nhom) != 1:
            raise LoiBieuDo(f"BieuDo chi ve duoc khi cot_nhom co dung 1 cot: {self._cot_nhom}")
        thieu_hinh = [khoa for khoa in self._KHOA_HINH if khoa not in self._ten_hinh]
        if thieu_hinh:
            raise LoiBieuDo(f"Cau hinh bieu_do.ten_hinh thieu khoa: {thieu_hinh}")
        thieu_mau = [h for h in self._hang if h not in self._mau_hang]
        thieu_nhan = [t for t in self._thuoc_do if t not in self._nhan_thuoc_do]
        if thieu_mau or thieu_nhan or self._thuoc_do_dinh_duong not in self._thuoc_do:
            raise LoiBieuDo(
                f"Cau hinh bieu do khong khop: thieu mau {thieu_mau}"
                "; "
                f"Thieu nhan {thieu_nhan}, thuoc_do_dinh_duong {self._thuoc_do_dinh_duong}"
            )

    @staticmethod
    def _lay(muc: dict[str, Any], khoa: str) -> Any:
        """Lay mot khoa cua muc cau hinh; thieu khoa thi bao LoiBieuDo."""
        if khoa not in muc:
            raise LoiBieuDo(f"Cau hinh thieu khoa: {khoa}")
        return muc[khoa]

    @staticmethod
    def _dinh_dang_truc_log(truc: Axis) -> None:
        """Hien nhan truc log dang so thuong va khong lam nhan chong lap nhau."""
        truc.set_major_locator(LogLocator(base=10, subs=(1, 2, 3, 4, 5, 6, 7, 8)))
        truc.set_major_formatter(ScalarFormatter())

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> BieuDo:
        """Dung bo phan tich va bieu do tu cau hinh cua du an.

        Tham so:
            cau_hinh: cau hinh da duoc kiem tra cua do an, gom 'bieu_do' va 'phan_tich'.

        Tra ve:
            Doi tuong BieuDo da duoc gan san voi BoPhanTich

        Ngoai le:
            LoiBieuDo: khi cau hinh bieu_do thieu khoa hoac khong khop voi phan_tich
                va lam_sach.
            LoiPhanTich: khi muc phan_tich hoac lam_sach khong hop le (do BoPhanTich nem ra).
        """
        return cls(BoPhanTich.tu_cau_hinh(cau_hinh), cau_hinh)

    def _luu_hinh(self, fig: plt.Figure, ten_tep: str, thu_muc_ra: Path) -> Path:
        """Luu bieu do thanh tep PNG va dong Figure sau khi xu ly."""
        duong_dan = thu_muc_ra / ten_tep
        try:
            thu_muc_ra.mkdir(parents=True, exist_ok=True)
            fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        except OSError as loi:
            raise LoiBieuDo(f"Khong luu duoc hinh: {duong_dan.name}") from loi
        finally:
            plt.close(fig)
        logger.info("Da luu hinh: %s", duong_dan)
        return duong_dan

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Nem LoiBieuDo neu bang thieu mot trong cac cot can dung."""
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]

        if cot_thieu:
            raise LoiBieuDo(f"Bang du lieu thieu cot: {', '.join(cot_thieu)}")

    def _so_lieu_pheu(
        self, df: pd.DataFrame, bang_sp: pd.DataFrame, bang_theo_nhom: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh so luong o tung buoc cua pheu, thu tu tu tren xuong."""
        hang_tot, hang_kem = self._hang_tot.upper(), self._hang_kem.upper()
        la_hang = bang_sp[self._cot_hang].isin(self._hang)
        la_ae = bang_sp[self._cot_hang].isin([self._hang_tot, self._hang_kem])
        co_nhom = bang_sp[self._cot_nhom[0]].notna()
        tong = (
            (bang_theo_nhom["so_sp_a"] + bang_theo_nhom["so_sp_e"])
            .groupby(bang_theo_nhom["thuoc_do"])
            .sum()
        )
        cac_buoc = [
            ("Lượt ghi giá sau khi làm sạch", len(df), "luot"),
            ("Sản phẩm có mã vạch", len(bang_sp), "san_pham"),
            (
                f"Sản phẩm có hạng {self._hang[0].upper()}-{self._hang[-1].upper()}",
                int(la_hang.sum()),
                "san_pham",
            ),
            (f"Sản phẩm {hang_tot}/{hang_kem} có nhóm", int((la_ae & co_nhom).sum()), "san_pham"),
        ]
        for ten in self._thuoc_do:
            nhan = self._nhan_thuoc_do[ten]
            cac_buoc.append((f"Dùng cho thước đo {nhan}", int(tong.get(ten, 0)), "thuoc_do"))

        return pd.DataFrame(cac_buoc, columns=["nhan", "so_luong", "loai"])

    @staticmethod
    def _nhan_so(so: int, loai: str, so_sp: int) -> str:
        """Dinh dang so luong theo tieng viet; them ty le tren tong"""
        chu = f"{so:,}".replace(",", ".")
        return chu if loai == "luot" else f"{chu} ({so / so_sp:.0%})"

    def _h1_pheu_du_lieu(
        self, df: pd.DataFrame, bang_sp: pd.DataFrame, bang_theo_nhom: pd.DataFrame
    ) -> plt.Figure:
        """Truc quan bieu do pheu the hien luong du lieu qua cac giai doan."""
        pheu = self._so_lieu_pheu(df, bang_sp, bang_theo_nhom)
        so_sp = len(bang_sp)
        mau = {"luot": "#9e9e9e", "san_pham": "#4c78a8", "thuoc_do": "#f58518"}
        nhan_loai = {
            "luot": "Lượt ghi giá",
            "san_pham": "Sản phẩm",
            "thuoc_do": "Sản phẩm dùng cho từng thước đo",
        }
        fig, ax = plt.subplots(figsize=(10, 5))
        gia_tri_max = pheu["so_luong"].max()
        cot = ax.barh(pheu["nhan"], pheu["so_luong"], color=pheu["loai"].map(mau))
        ax.invert_yaxis()
        ax.bar_label(
            cot,
            labels=[
                self._nhan_so(v, loai, so_sp) for v, loai in zip(pheu["so_luong"], pheu["loai"])
            ],
            padding=4,
        )
        vi_tri = pheu.index[pheu["loai"].eq("thuoc_do")]

        if len(vi_tri):
            ax.axhline(vi_tri[0] - 0.5, linestyle=":", color="grey")
        ax.set_xlim(0, gia_tri_max * 1.25)
        ax.grid(axis="x", linestyle=":", alpha=0.4)
        ax.set_axisbelow(True)
        ax.set_xlabel("Số lượng (lượt ghi giá hoặc sản phẩm)")
        ax.set_title("Quy mô dữ liệu qua các giai đoạn xử lý")
        ax.legend(
            handles=[Patch(color=mau[k], label=v) for k, v in nhan_loai.items()], loc="lower right"
        )
        fig.tight_layout()
        return fig

    def _so_lieu_h2_co_cau(
        self, bang_sp: pd.DataFrame, bang_theo_nhom: pd.DataFrame
    ) -> pd.DataFrame:
        """Ty trong Nutri-Score theo nhom hang, sap theo ty trong hang kem giam dan."""
        cot_hang = self._cot_hang
        cot_nhom = self._cot_nhom[0]
        nhom_du = list(bang_theo_nhom[cot_nhom].dropna().unique())
        du_lieu = bang_sp[bang_sp[self._cot_hang].isin(self._hang)].dropna(subset=[cot_nhom])
        so_luong = du_lieu.groupby(cot_nhom).size()
        so_bo_sung = max(self._so_nhom_hien_thi - len(nhom_du), 0)
        nhom_bo_sung = so_luong.drop(index=nhom_du, errors="ignore").nlargest(so_bo_sung).index
        cac_nhom = list(nhom_du) + list(nhom_bo_sung)

        bang = pd.crosstab(du_lieu[cot_nhom], du_lieu[cot_hang], normalize="index") * 100
        bang = bang.reindex(index=cac_nhom, columns=self._hang, fill_value=0)
        return bang.sort_values(self._hang_kem, ascending=False)

    def _h2_co_cau_nutri_score_theo_nhom(
        self, bang_sp: pd.DataFrame, bang_theo_nhom: pd.DataFrame
    ) -> plt.Figure:
        """Truc quan co cau Nutri-Score theo nhom hang, sap theo ty trong hang kem giam dan."""
        bang = self._so_lieu_h2_co_cau(bang_sp, bang_theo_nhom)
        du_dieu_kien = set(bang_theo_nhom[self._cot_nhom[0]])
        fig, ax = plt.subplots(figsize=(11, 6))
        bang.plot(
            kind="barh",
            stacked=True,
            ax=ax,
            color=[self._mau_hang[h] for h in self._hang],
            width=0.8,
        )
        ax.set_xlim(0, 100)
        ax.invert_yaxis()
        ax.set_yticks(
            range(len(bang.index)), [f"{n}{'*' if n in du_dieu_kien else ''}" for n in bang.index]
        )
        ghi_chu = (
            f"* Nhóm đủ điều kiện so sánh "
            f"{self._hang_kem.upper()}/{self._hang_tot.upper()} "
            f"ở ít nhất một thước đo"
        )
        ax.set_xlabel(f"Tỷ trọng sản phẩm (%)\n{ghi_chu}")
        ax.set_ylabel("Nhóm hàng")
        ax.set_title("Cơ cấu Nutri-Score theo nhóm hàng")
        ax.legend(
            labels=[h.upper() for h in self._hang],
            title="Nutri-Score",
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
        )
        fig.tight_layout()
        return fig

    def _h3_chi_phi_a_e_theo_nhom(self, bang_theo_nhom: pd.DataFrame) -> plt.Figure:
        """Truc quan bieu do the hien chi phi A va E theo tung nhom."""
        cot_nhom = self._cot_nhom[0]
        hang_tot, hang_kem = self._hang_tot.upper(), self._hang_kem.upper()
        thu_tu_nhom = (
            bang_theo_nhom[bang_theo_nhom["thuoc_do"] == self._thuoc_do_dinh_duong]
            .sort_values("trung_vi_e")[cot_nhom]
            .tolist()
        )
        thu_tu_nhom += sorted(set(bang_theo_nhom[cot_nhom]) - set(thu_tu_nhom))
        fig, axes = plt.subplots(1, len(self._thuoc_do), figsize=(18, 8))
        for ax, thuoc_do in zip(axes, self._thuoc_do):
            bang = bang_theo_nhom[bang_theo_nhom["thuoc_do"] == thuoc_do].copy()
            bang = (
                bang.set_index(cot_nhom)
                .reindex(thu_tu_nhom)
                .dropna(subset=["trung_vi_a", "trung_vi_e"])
                .reset_index()
            )
            y = np.arange(len(bang))
            ax.hlines(
                y=y, xmin=bang["trung_vi_a"], xmax=bang["trung_vi_e"], color="grey", alpha=0.6
            )
            ax.scatter(
                bang["trung_vi_a"],
                y,
                color=self._mau_hang[self._hang_tot],
                label=f"Hạng {self._hang_tot.upper()}",
                zorder=3,
            )
            ax.scatter(
                bang["trung_vi_e"],
                y,
                color=self._mau_hang[self._hang_kem],
                label=f"Hạng {self._hang_kem.upper()}",
                zorder=3,
            )
            ax.set_yticks(y, bang[cot_nhom])
            ax.set_xscale("log")
            self._dinh_dang_truc_log(ax.xaxis)
            for nhan in ax.get_xticklabels():
                nhan.set(rotation=45, ha="right")
            ax.set_xlabel(f"Trung vị chi phí: {self._nhan_thuoc_do[thuoc_do]} (thang log)")
            ax.grid(axis="x", linestyle=":", alpha=0.4)
            ax.set_axisbelow(True)

        axes[0].set_ylabel("Nhóm hàng")
        axes[0].legend()
        fig.suptitle(f"Trung vị chi phí của sản phẩm hạng {hang_tot} và {hang_kem} trong từng nhóm")
        fig.tight_layout()
        return fig

    def _h4_ty_so_theo_nhom(
        self, bang_theo_nhom: pd.DataFrame, ket_qua: dict[str, object]
    ) -> plt.Figure:
        """Truc quan bieu do the hien ty so cua E tren A trong tung nhom."""
        cot_nhom = self._cot_nhom[0]
        hang_tot, hang_kem = self._hang_tot.upper(), self._hang_kem.upper()
        fig, axes = plt.subplots(1, len(self._thuoc_do), figsize=(18, 7))
        for ax, thuoc_do in zip(axes, self._thuoc_do):
            bang = bang_theo_nhom[bang_theo_nhom["thuoc_do"] == thuoc_do].sort_values("ty_so")
            y = np.arange(len(bang))
            ax.scatter(bang["ty_so"], y, color="#4c78a8", zorder=3, label="Từng nhóm")
            ax.axvline(1, linestyle="--", color="grey", label="Bằng nhau (tỷ số = 1)")
            ax.axvline(
                float(ket_qua[f"ty_so_{thuoc_do}"]), color="black", label="Trung vị các nhóm"
            )
            ax.set_yticks(y, bang[cot_nhom])
            ax.set_xscale("log")
            self._dinh_dang_truc_log(ax.xaxis)
            for nhan in ax.get_xticklabels():
                nhan.set(rotation=45, ha="right")
            ax.set_xlabel(
                f"Tỷ số {hang_kem}/{hang_tot}: {self._nhan_thuoc_do[thuoc_do]} (thang log)"
            )
            ax.grid(axis="x", linestyle=":", alpha=0.4)
            ax.set_axisbelow(True)
        axes[0].set_ylabel("Nhóm hàng")
        axes[0].legend()
        fig.suptitle(f"Trong từng nhóm, sản phẩm {hang_kem} tốn bao nhiêu lần sản phẩm {hang_tot}")
        fig.tight_layout()
        return fig

    def _h5_ty_so_e_tren_a(self, ket_qua: dict[str, object]) -> plt.Figure:
        """Truc quan bieu do the hien ty so gia cua E tren A tren toan bo du lieu."""
        hang_tot, hang_kem = self._hang_tot.upper(), self._hang_kem.upper()
        cac_thuoc_do = list(self._thuoc_do)
        diem = np.array([float(ket_qua[f"ty_so_{t}"]) for t in cac_thuoc_do])
        duoi = np.array([float(ket_qua[f"ty_so_{t}_duoi"]) for t in cac_thuoc_do])
        tren = np.array([float(ket_qua[f"ty_so_{t}_tren"]) for t in cac_thuoc_do])
        sai_so = np.vstack([np.clip(diem - duoi, 0, None), np.clip(tren - diem, 0, None)])
        x = np.arange(len(cac_thuoc_do))

        fig, ax = plt.subplots(figsize=(8, 6))
        ax.errorbar(
            x,
            diem,
            yerr=sai_so,
            fmt="o",
            color="#4c78a8",
            capsize=6,
            markersize=8,
            label=f"Tỷ số ước lượng, khoảng tin cậy {self._do_tin_cay:.0%}",
        )
        ax.axhline(1, linestyle="--", color="grey", label=f"Bằng nhau ({hang_kem} = {hang_tot})")
        for xi, d in zip(x, diem):
            ax.annotate(f"{d:.2f}", (xi, d), textcoords="offset points", xytext=(8, 5))
        ax.set_xticks(x, [self._nhan_thuoc_do[t] for t in cac_thuoc_do])
        ax.set_yscale("log")
        self._dinh_dang_truc_log(ax.yaxis)
        ax.set_xlabel("Thước đo chi phí")
        ax.set_ylabel(f"Số lần {hang_kem} tốn so với {hang_tot} (thang log)")
        ax.set_title(
            f"Tỷ số chi phí {hang_kem} / {hang_tot} với khoảng tin cậy {self._do_tin_cay:.0%}"
        )
        ax.legend()
        fig.tight_layout()
        return fig

    def _so_lieu_h6_dinh_duong(
        self, df: pd.DataFrame, bang_sp: pd.DataFrame, bang_theo_nhom: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh trung vi dinh duong theo nhom va hang cho san pham da dung o thuoc_do_dinh_duong."""
        cot_nhom = self._cot_nhom[0]
        cot_gia = self._thuoc_do[self._thuoc_do_dinh_duong]
        nhom_du = bang_theo_nhom.loc[
            bang_theo_nhom["thuoc_do"] == self._thuoc_do_dinh_duong, cot_nhom
        ]
        dung = bang_sp[
            bang_sp[self._cot_hang].isin([self._hang_tot, self._hang_kem])
            & bang_sp[cot_nhom].isin(nhom_du)
            & bang_sp[cot_gia].notna()
        ]["ma_vach_chuan"]
        san_pham = df.drop_duplicates("ma_vach_chuan")
        san_pham = san_pham[san_pham["ma_vach_chuan"].isin(dung)]
        return san_pham.groupby([cot_nhom, self._cot_hang])[list(self._cot_dinh_duong)].median()

    def _h6_dinh_duong_a_e(
        self, df: pd.DataFrame, bang_sp: pd.DataFrame, bang_theo_nhom: pd.DataFrame
    ) -> plt.Figure:
        """Truc quan bieu do the hien thanh phan dinh duong theo A va E"""
        trung_vi = self._so_lieu_h6_dinh_duong(df, bang_sp, bang_theo_nhom)
        hang_tot, hang_kem = self._hang_tot.upper(), self._hang_kem.upper()
        fig, axes = plt.subplots(1, len(self._cot_dinh_duong), figsize=(18, 6))
        for ax, (cot, nhan) in zip(axes, self._cot_dinh_duong.items()):
            bang = trung_vi[cot].unstack(self._cot_hang)
            x = np.arange(len(bang))
            rong = 0.38
            ax.bar(
                x - rong / 2,
                bang[self._hang_tot],
                rong,
                color=self._mau_hang[self._hang_tot],
                label=f"Hạng {self._hang_tot.upper()}",
            )
            ax.bar(
                x + rong / 2,
                bang[self._hang_kem],
                rong,
                color=self._mau_hang[self._hang_kem],
                label=f"Hạng {self._hang_kem.upper()}",
            )
            ax.set_xticks(x, bang.index, rotation=45, ha="right")
            ax.set_ylabel(nhan)
            ax.set_xlabel("Nhóm hàng")
            ax.grid(axis="y", linestyle=":", alpha=0.4)
            ax.set_axisbelow(True)
        axes[0].legend()
        nhan = self._nhan_thuoc_do[self._thuoc_do_dinh_duong]
        fig.suptitle(
            f"Trung vị dinh dưỡng của sản phẩm hạng {hang_tot} và {hang_kem} trong từng nhóm\n"
            f"(sản phẩm đã dùng ở thước đo {nhan})"
        )
        fig.tight_layout()
        return fig

    def tao_hinh(self, df: pd.DataFrame) -> dict[str, plt.Figure]:
        """Tao 6 hinh (chua luu) tu bang sach.

        Tham so:
            df: bang du lieu da duoc lam sach.

        Tra ve:
            Tu dien ten hinh (khoa cua muc bieu_do.ten_hinh) -> Figure, theo thu tu hinh 1 den 6.

        Ngoai le:
            LoiBieuDo: khi bang rong, thieu cot hoac du lieu khong du de phan tich.
        """
        if df.empty:
            raise LoiBieuDo("Bang du lieu rong.")
        self._kiem_tra_cot(df, ["ma_vach_chuan", *self._cot_dinh_duong])
        try:
            ket_qua = self._phan_tich.tra_loi_cau_hoi(df)
        except LoiPhanTich as loi:
            raise LoiBieuDo(f"Khong du du lieu de ve: {loi}") from loi
        bang_sp = self._phan_tich.gop_san_pham(df)
        bang_theo_nhom = ket_qua["bang_theo_nhom"]
        logger.info("Tao bieu do: %d dong vao, %d san pham", len(df), len(bang_sp))
        return {
            "pheu_du_lieu": self._h1_pheu_du_lieu(df, bang_sp, bang_theo_nhom),
            "co_cau_nutriscore": self._h2_co_cau_nutri_score_theo_nhom(bang_sp, bang_theo_nhom),
            "chi_phi_a_e": self._h3_chi_phi_a_e_theo_nhom(bang_theo_nhom),
            "ty_so_theo_nhom": self._h4_ty_so_theo_nhom(bang_theo_nhom, ket_qua),
            "ty_so_e_tren_a": self._h5_ty_so_e_tren_a(ket_qua),
            "dinh_duong_a_e": self._h6_dinh_duong_a_e(df, bang_sp, bang_theo_nhom),
        }

    def ve(self, df: pd.DataFrame, thu_muc_ra: Path) -> list[Path]:
        """Ve cac bieu do ket qua tu bang sach va luu .png vao thu_muc_ra.

        Tham so:
            df: bang du lieu da duoc lam sach.
            thu_muc_ra: thu muc luu ket qua da tao.

        Tra ve:
            Danh sach duong dan cac tep .png da luu, theo thu tu hinh 1 den 6.

        Ngoai le:
            LoiBieuDo: khi bang rong hoac thieu cot, du lieu khong du, hoac khong luu duoc hinh.
        """
        cac_hinh = self.tao_hinh(df)
        try:
            return [
                self._luu_hinh(fig, self._ten_hinh[ten], thu_muc_ra)
                for ten, fig in cac_hinh.items()
            ]
        finally:
            for fig in cac_hinh.values():
                plt.close(fig)


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua tu bang sach va luu .png vao thu_muc_ra.

    Tham so:
        df: bang du lieu da duoc lam sach.
        thu_muc_ra: thu muc luu ket qua da tao; tu tao neu chua co.

    Tra ve:
        Danh sach duong dan cac tep .png da luu.

    Ngoai le:
        LoiBieuDo: khi bang rong hoac thieu cot, hoac khong luu duoc hinh.
        LoiCauHinh: khi khong tim thay hoac khong hop le cau_hinh.yaml.
    """
    return BieuDo.tu_cau_hinh(CauHinh.mac_dinh()).ve(df, Path(thu_muc_ra))
