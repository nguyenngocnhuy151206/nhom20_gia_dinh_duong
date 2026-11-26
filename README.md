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
## Ket qua chinh
## Moi truong