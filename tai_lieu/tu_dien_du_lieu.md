# Tu dien du lieu

Bang du lieu sau buoc nap (`nap_du_lieu`): **49 880 dong, 41 cot**. Moi dong la mot luot ghi gia cua Open Prices, da noi (noi trai) voi Open Food Facts (OFF) theo ma vach. Ty le thieu tinh tren ca bang da noi, nen cot lay tu OFF con gom ca cac dong khong khop duoc san pham (khop 86%).

"Mien gia tri" la khoang hop le theo dinh nghia cua nguon; gia tri ngoai khoang duoc xu ly o buoc lam sach.

## Nguon 1: Open Prices (JSON, 24 cot)

| Cot | Kieu | Truong goc | Y nghia | Don vi | Mien gia tri | Thieu |
|---|---|---|---|---|---|---|
| id_gia | int | id | Ma luot ghi gia, duy nhat | khong co | so nguyen duong | 0% |
| id_cua_hang | int | location_id | Ma cua hang | khong co | so nguyen duong | 0% |
| id_bang_chung | int | proof_id | Ma bang chung (hoa don, anh gia) | khong co | so nguyen duong | 0% |
| ngay | str | date | Ngay ghi gia | YYYY-MM-DD | ngay trong nam 2025 | 0% |
| loai | str | type | Loai ban ghi: san pham co ma vach hay chi co danh muc | khong co | `PRODUCT`, `CATEGORY` | 0% |
| ma_vach | str | product_code | Ma vach tho cua san pham, co the con so 0 o dau | khong co | chuoi chu so (EAN-8 den GTIN-14) | 5% |
| gia | float | price | Gia mot goi san pham | EUR | lon hon 0 | 0% |
| tien_te | str | currency | Tien te cua gia | khong co | `EUR` | 0% |
| don_vi_gia | str | price_per | Don vi tinh gia, chi co o dong CATEGORY | khong co | `KILOGRAM`, `UNIT` | 95% |
| giam_gia | bool | price_is_discounted | Luot ghi gia co dang giam gia khong | khong co | `True`, `False` | 0% |
| gia_goc | float | price_without_discount | Gia truoc khi giam | EUR | lon hon 0 | 95% |
| ten_nguoi_nhap | str | product_name | Ten san pham do nguoi dong gop go vao | khong co | van ban tu do | 32% |
| ten_sp | str | product.product_name | Ten san pham (phan lon tieng Phap) | khong co | van ban tu do | 14% |
| thuong_hieu | str | product.brands | Thuong hieu, cac thuong hieu cach nhau dau phay | khong co | van ban tu do | 15% |
| nhan_danh_muc | list | product.categories_tags | Danh sach the danh muc cua san pham | khong co | danh sach chuoi dang `en:...` | 5% |
| nutriscore | str | product.nutriscore_grade | Hang Nutri-Score | khong co | `a`, `b`, `c`, `d`, `e` (con `unknown`, `not-applicable`) | 15% |
| nova | float | product.nova_group | Nhom muc do che bien (NOVA) | khong co | 1, 2, 3, 4 | 31% |
| khoi_luong | float | product.product_quantity | Khoi luong hoac the tich mot goi | g hoac ml (theo don_vi_khoi_luong) | lon hon 0 | 21% |
| don_vi_khoi_luong | str | product.product_quantity_unit | Don vi cua khoi_luong | khong co | `g`, `ml` (rat it `mmol/l`, `%`) | 24% |
| loai_cua_hang | str | location.type | Loai cua hang | khong co | `OSM`, `ONLINE` | 0% |
| ten_cua_hang | str | location.osm_name | Ten cua hang | khong co | van ban tu do | 0% |
| chuoi | str | location.osm_brand | Chuoi cua hang | khong co | van ban tu do | 17% |
| thanh_pho | str | location.osm_address_city | Thanh pho cua cua hang | khong co | van ban tu do | 4% |
| quoc_gia | str | location.osm_address_country_code | Ma nuoc cua cua hang | khong co | ma nuoc 2 chu hoa (`FR`, `DE`, `BE`...) | 0% |

## Khoa noi

| Cot | Kieu | Y nghia | Don vi | Mien gia tri | Thieu |
|---|---|---|---|---|---|
| ma_vach_chuan | string | Ma vach da bo khoang trang va so 0 o dau. Tao tu `ma_vach` ben bang gia, co san ben OFF. Dung de noi hai bang. | khong co | chuoi chu so, khong bat dau bang 0 | 5% |

## Nguon 2: Open Food Facts (CSV da loc, 16 cot them vao)

Gia tri dinh duong tinh tren 100 g (san pham ran) hoac 100 ml (do uong).

| Cot | Kieu | Y nghia | Don vi | Mien gia tri | Thieu |
|---|---|---|---|---|---|
| code | object | Ma vach theo OFF | khong co | chuoi chu so | 14% |
| created_t | float | Thoi diem san pham duoc tao tren OFF | giay Unix | so duong | 14% |
| last_modified_t | float | Thoi diem san pham duoc sua gan nhat tren OFF | giay Unix | so duong | 14% |
| product_name | str | Ten san pham theo OFF | khong co | van ban tu do | 16% |
| brands | str | Thuong hieu theo OFF | khong co | van ban tu do | 18% |
| categories | str | Danh muc theo OFF (gan nhu trong, nhom hang dung `nhan_danh_muc`) | khong co | van ban tu do | 95% |
| countries_tags | str | Nuoc ban san pham | khong co | the dang `en:france`... | 14% |
| nutriscore_grade | str | Hang Nutri-Score theo OFF (kiem tra cheo voi `nutriscore`) | khong co | `a`, `b`, `c`, `d`, `e` | 15% |
| nova_group | float | Nhom NOVA theo OFF | khong co | 1, 2, 3, 4 | 32% |
| energy-kcal_100g | float | Nang luong | kcal tren 100 g (hoac 100 ml) | 0 den 900 | 24% |
| fat_100g | float | Chat beo | g tren 100 g (hoac 100 ml) | 0 den 100 | 24% |
| saturated-fat_100g | float | Chat beo bao hoa | g tren 100 g (hoac 100 ml) | 0 den 100 | 25% |
| carbohydrates_100g | float | Carbohydrate | g tren 100 g (hoac 100 ml) | 0 den 100 | 24% |
| sugars_100g | float | Duong | g tren 100 g (hoac 100 ml) | 0 den 100 | 25% |
| proteins_100g | float | Protein | g tren 100 g (hoac 100 ml) | 0 den 100 | 24% |
| salt_100g | float | Muoi | g tren 100 g (hoac 100 ml) | 0 den 100 | 26% |

## Cot do B tao them trong buoc lam sach (B dien khi xong)

| Cot | Kieu | Y nghia | Don vi | Mien gia tri |
|---|---|---|---|---|
| nhom_do | str | San pham tinh theo khoi luong hay the tich | khong co | `kg`, `lit` |
| gia_chuan | float | Gia tren mot kg hoac mot lit | EUR tren kg hoac EUR tren lit | lon hon 0 |
| gia_100kcal | float | Gia de mua 100 kcal | EUR | lon hon 0 |
| gia_10g_protein | float | Gia de mua 10 g protein | EUR | lon hon 0 |
| gia_10g_duong | float | Gia de mua 10 g duong | EUR | lon hon 0 |
| nhom_hang | str | Nhom thuc pham lay tu cap cua `nhan_danh_muc` (cap lay tu cau hinh) | khong co | the dang `en:...` |
| ngoai_lai_gia | bool | Danh dau gia ngoai lai | khong co | `True`, `False` |

## Ghi chu

- Gia tri thieu an (`unknown`, `not-applicable`, chuoi rong...) duoc B doi thanh NaN o buoc lam sach.
- `gia` la gia mot goi, vi `don_vi_gia` chi co o dong CATEGORY.
- Cac cot dinh duong la dac tinh cua san pham (khong doi theo luot ghi gia), nen khi tinh tuong quan can bo trung theo `ma_vach_chuan`.
- Dinh nghia bon con so cua `thong_ke_lam_sach`: B ghi vao day khi xong.