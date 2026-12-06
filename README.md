# Gia nang luong, protein va duong theo Nutri-Score cua thuc pham tai Phap nam 2025
## Cau hoi phan tich
## Nguon du lieu

| | Nguon 1: Open Prices (API) | Nguon 2: Open Food Facts (CSV) |
|---|---|---|
| Dia chi | https://prices.openfoodfacts.org/api/v1/prices | https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz |
| Noi dung | Tung luot ghi gia (gia, ngay, cua hang, ma vach) | Thong tin san pham (dinh duong, thuong hieu, danh muc) |
| Ngay tai | 2026-11-12 den 2026-11-13 | 2026-11-12 |
| Giay phep | ODbL | ODbL (co so du lieu) va DbCL (noi dung) |

Tep _thong_tin_tai.json ghi ngay 2026-11-15 la ngay chay lai script lan cuoi
(cac trang da co duoc dung lai, khong tai them).

Hai nguon duoc noi theo ma vach san pham. Du lieu tho cua nhom la anh chup tai cac
ngay tren, nen chay lai ma tai sau nay co the cho ket qua hoi khac.

Du lieu tho dong goi chung (164 MB, 505 trang JSON gia va 1 tep CSV da loc tu Open Food Facts):
https://github.com/nguyenngocnhuy151206/nhom20_gia_dinh_duong/releases/tag/du-lieu-v1

SHA-256 cua du_lieu_nhom20.zip:
107719eda5cbbf8384764d74e329c56a58351afb596e7b196e15af55f5320870

Tep Open Food Facts goc (1.534.754.270 byte), SHA-256:
3ef110678f73b42e933a48580f95b2f7afb26c5633f50fa83b0a7019da9833c3
## Cach chay

(Dang hoan thien: chay.py va requirements.txt chua xong.)

### Lay du lieu tho ve data/raw/

1. `git clone https://github.com/nguyenngocnhuy151206/nhom20_gia_dinh_duong.git`
2. Vao trang Releases cua kho, tai `du_lieu_nhom20.zip` o muc Assets:
   https://github.com/nguyenngocnhuy151206/nhom20_gia_dinh_duong/releases/tag/du-lieu-v1
3. Bo tep zip vao thu muc goc cua kho va giai nen (Mac/Linux: `unzip du_lieu_nhom20.zip`,
   Windows: `tar -xf du_lieu_nhom20.zip`). Ket qua phai co thu muc `data/raw/`.
4. Xoa tep zip sau khi giai nen.

## Cau truc thu muc
## Danh sach lop
## Quyet dinh lam sach du lieu

- **Loc ban ghi va chuan hoa van ban:** Loai bo ban ghi trung theo `id_gia` va to hop `(ma_vach_chuan, id_cua_hang, ngay, gia)`. Chi giu ban ghi san pham (`PRODUCT`), co `ma_vach_chuan` hop le, tai thi truong Phap (`FR`), co ngay hop le va `gia > 0`. Cac chuoi thieu an (`unknown`, `not-applicable`, chuoi rong) duoc chuyen thanh `NaN`; `nutriscore` chuan hoa ve chu thuong `a`–`e`; `thuong_hieu` va `chuoi` duoc bo dau va khoang trang thua.
- **Chon nhom hang (`nhom_hang`):** Tu danh sach `nhan_danh_muc`, loc cac the bat dau bang `en:` va lay the o vi tri `cap_danh_muc` (tinh tu 1; cau hinh hien tai la `2`). Neu danh sach ngan hon `cap_danh_muc` the thi lay the cuoi cung; neu danh sach thieu hoac khong co the `en:` nao thi de `NaN`.
- **Chi phi dinh duong (`gia_100kcal`, `gia_10g_protein`, `gia_10g_duong`):** Chi tinh khi `don_vi_khoi_luong` la `g` hoac `ml` va `khoi_luong > 0`. Khi tong luong dinh duong trong goi bang `0` hoac thieu (vi du san pham khong chua duong hoac protein), gia tri chi phi duoc dat la `NaN` de tranh chia cho 0 va phan anh dung ban chat san pham.
- **Ngoai lai va dien thieu:** `ngoai_lai_gia` duoc danh dau bang `StandardScaler` tren `gia_chuan` theo tung `nhom_do` (`kg` hoac `lit`) voi nguong `3.0`; chi gan co `True/False` ma khong xoa dong. Chi dien gia tri thieu (bang trung vi qua `SimpleImputer`) cho 4 cot dinh duong phu (`chat_beo_100g`, `chat_beo_bao_hoa_100g`, `carbohydrate_100g`, `muoi_100g`), giu nguyen `NaN` o cac cot chinh phuc vu cau hoi nghien cuu (`nang_luong_kcal_100g`, `protein_100g`, `duong_100g`, `nutriscore`).
## Ket qua chinh
## Moi truong