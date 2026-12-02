# Từ điển dữ liệu

Bảng dữ liệu sau bước nạp (`nap_du_lieu`): **49 880 dòng, 41 cột**. Mỗi dòng là một lượt ghi giá của Open Prices, đã nối (nối trái) với Open Food Facts (OFF) theo mã vạch. Tỷ lệ thiếu tính trên cả bảng đã nối, nên cột lấy từ OFF còn gồm cả các dòng không khớp được sản phẩm (khớp 86%).

"Miền giá trị" là khoảng hợp lệ theo định nghĩa của nguồn; giá trị ngoài khoảng được xử lý ở bước làm sạch.

## Nguồn 1: Open Prices (JSON, 24 cột)

| Cột | Kiểu | Trường gốc | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
|---|---|---|---|---|---|---|
| id_gia | int | id | Mã lượt ghi giá, duy nhất | không có | số nguyên dương | 0% |
| id_cua_hang | int | location_id | Mã cửa hàng | không có | số nguyên dương | 0% |
| id_bang_chung | int | proof_id | Mã bằng chứng (hóa đơn, ảnh giá) | không có | số nguyên dương | 0% |
| ngay | str | date | Ngày ghi giá | YYYY-MM-DD | ngày trong năm 2025 | 0% |
| loai | str | type | Loại bản ghi: sản phẩm có mã vạch hay chỉ có danh mục | không có | `PRODUCT`, `CATEGORY` | 0% |
| ma_vach | str | product_code | Mã vạch thô của sản phẩm, có thể còn số 0 ở đầu | không có | chuỗi chữ số (EAN-8 đến GTIN-14) | 5% |
| gia | float | price | Giá một gói sản phẩm | EUR | lớn hơn 0 | 0% |
| tien_te | str | currency | Tiền tệ của giá | không có | `EUR` | 0% |
| don_vi_gia | str | price_per | Đơn vị tính giá, chỉ có ở dòng CATEGORY | không có | `KILOGRAM`, `UNIT` | 95% |
| giam_gia | bool | price_is_discounted | Lượt ghi giá có đang giảm giá không | không có | `True`, `False` | 0% |
| gia_goc | float | price_without_discount | Giá trước khi giảm | EUR | lớn hơn 0 | 95% |
| ten_nguoi_nhap | str | product_name | Tên sản phẩm do người đóng góp gõ vào | không có | văn bản tự do | 32% |
| ten_sp | str | product.product_name | Tên sản phẩm (phần lớn tiếng Pháp) | không có | văn bản tự do | 14% |
| thuong_hieu | str | product.brands | Thương hiệu, các thương hiệu cách nhau dấu phẩy | không có | văn bản tự do | 15% |
| nhan_danh_muc | list | product.categories_tags | Danh sách thẻ danh mục của sản phẩm | không có | danh sách chuỗi dạng `en:...` | 5% |
| nutriscore | str | product.nutriscore_grade | Hạng Nutri-Score | không có | `a`, `b`, `c`, `d`, `e` (còn có `unknown`, `not-applicable`) | 15% |
| nova | float | product.nova_group | Nhóm mức độ chế biến (NOVA) | không có | 1, 2, 3, 4 | 31% |
| khoi_luong | float | product.product_quantity | Khối lượng hoặc thể tích một gói | g hoặc ml (theo don_vi_khoi_luong) | lớn hơn 0 | 21% |
| don_vi_khoi_luong | str | product.product_quantity_unit | Đơn vị của khoi_luong | không có | `g`, `ml` (rất ít `mmol/l`, `%`) | 24% |
| loai_cua_hang | str | location.type | Loại cửa hàng | không có | `OSM`, `ONLINE` | 0% |
| ten_cua_hang | str | location.osm_name | Tên cửa hàng | không có | văn bản tự do | 0% |
| chuoi | str | location.osm_brand | Chuỗi cửa hàng | không có | văn bản tự do | 17% |
| thanh_pho | str | location.osm_address_city | Thành phố của cửa hàng | không có | văn bản tự do | 4% |
| quoc_gia | str | location.osm_address_country_code | Mã nước của cửa hàng | không có | mã nước 2 chữ hoa (`FR`, `DE`, `BE`...) | 0% |

## Khóa nối

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
|---|---|---|---|---|---|
| ma_vach_chuan | string | Mã vạch đã bỏ khoảng trắng và số 0 ở đầu. Tạo từ `ma_vach` bên bảng giá, có sẵn bên OFF. Dùng để nối hai bảng. | không có | chuỗi chữ số, không bắt đầu bằng 0 | 5% |

## Nguồn 2: Open Food Facts (CSV đã lọc, 16 cột thêm vào)

Các cột này đổi tên lúc đọc (xem `nguon.san_pham.ten_cot` trong `cau_hinh.yaml`); tệp gốc giữ tên của Open Food Facts. Tiền tố `sp_` dành cho cột trùng ý với một cột của bảng giá. Giá trị dinh dưỡng tính trên 100 g (sản phẩm rắn) hoặc 100 ml (đồ uống).

| Cột | Tên gốc trong CSV | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
|---|---|---|---|---|---|---|
| sp_ma_vach | code | object | Mã vạch theo nguồn sản phẩm | không có | chuỗi chữ số | 14% |
| sp_tao_luc | created_t | float | Thời điểm sản phẩm được tạo | giây Unix | số dương | 14% |
| sp_sua_luc | last_modified_t | float | Thời điểm sản phẩm được sửa gần nhất | giây Unix | số dương | 14% |
| sp_ten | product_name | str | Tên sản phẩm | không có | văn bản tự do | 16% |
| sp_thuong_hieu | brands | str | Thương hiệu | không có | văn bản tự do | 18% |
| sp_danh_muc | categories | str | Danh mục (gần như trống, nhóm hàng dùng `nhan_danh_muc`) | không có | văn bản tự do | 95% |
| sp_nuoc_ban | countries_tags | str | Nước bán sản phẩm | không có | thẻ dạng `en:france`... | 14% |
| sp_nutriscore | nutriscore_grade | str | Hạng Nutri-Score theo nguồn sản phẩm (đối chiếu với `nutriscore`) | không có | `a`, `b`, `c`, `d`, `e` | 15% |
| sp_nova | nova_group | float | Nhóm NOVA theo nguồn sản phẩm | không có | 1, 2, 3, 4 | 32% |
| nang_luong_kcal_100g | energy-kcal_100g | float | Năng lượng | kcal trên 100 g (hoặc 100 ml) | 0 đến 14746.65 (hợp lệ: 0 đến 900; vượt là lỗi, B đặt NaN) | 24% |
| chat_beo_100g | fat_100g | float | Chất béo | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 24% |
| chat_beo_bao_hoa_100g | saturated-fat_100g | float | Chất béo bão hòa | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 25% |
| carbohydrate_100g | carbohydrates_100g | float | Carbohydrate | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 24% |
| duong_100g | sugars_100g | float | Đường | g trên 100 g (hoặc 100 ml) | 0 đến 420 (hợp lệ: 0 đến 100; vượt là lỗi, B đặt NaN) | 25% |
| protein_100g | proteins_100g | float | Protein | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 24% |
| muoi_100g | salt_100g | float | Muối | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 26% |

## Cột tạo thêm trong bước làm sạch (B điền)

Tỷ lệ thiếu tính trên bảng sạch.

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
|---|---|---|---|---|---|
| nhom_do | str | Sản phẩm tính theo khối lượng (`g`) hay thể tích (`ml`) | không có | `kg`, `lit` | _(điền)_ |
| gia_chuan | float | Giá trên một kg hoặc một lít, bằng `gia / khoi_luong * 1000` | EUR trên kg hoặc EUR trên lít (theo `nhom_do`) | lớn hơn 0 | _(điền)_ |
| gia_100kcal | float | Giá để mua 100 kcal của sản phẩm | EUR trên 100 kcal | lớn hơn 0 | _(điền)_ |
| gia_10g_protein | float | Giá để mua 10 g protein | EUR trên 10 g protein | lớn hơn 0 | _(điền)_ |
| gia_10g_duong | float | Giá để mua 10 g đường | EUR trên 10 g đường | lớn hơn 0 | _(điền)_ |
| nhom_hang | str | Nhóm thực phẩm, lấy thẻ ở cấp `cap_danh_muc` (cấu hình) của `nhan_danh_muc` | không có | thẻ dạng `en:...` | _(điền)_ |
| ngoai_lai_gia | bool | `True` nếu `gia_chuan` vượt ngưỡng ngoại lai trong cùng `nhom_do`; chỉ đánh dấu, không xóa dòng | không có | `True`, `False` | _(điền)_ |

## Thống kê làm sạch (`thong_ke_lam_sach`)

| Khóa | Định nghĩa |
|---|---|
| gia_tri_thieu | Số ô mang giá trị thiếu ẩn (các chuỗi khai trong `gia_tri_thieu_an`) trong bảng trước khi làm sạch |
| ban_ghi_trung | Số dòng bị coi là trùng (trùng `id_gia` hoặc trùng bộ khóa `khoa_trung`), không tính bản được giữ lại |
| kieu_sai | Số ô ở cột ngày, giá, khối lượng có giá trị nhưng không ép được về đúng kiểu |
| danh_muc_chuan_hoa | Số giá trị chữ khác nhau được gộp nhờ chuẩn hóa (số giá trị khác nhau trước trừ số sau) |

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| nhom_do | str | Sản phẩm tính theo khối lượng hay thể tích | không có | `kg`, `lit` |
| gia_chuan | float | Giá trên một kg hoặc một lít | EUR trên kg hoặc EUR trên lít | lớn hơn 0 |
| gia_100kcal | float | Giá để mua 100 kcal | EUR | lớn hơn 0 |
| gia_10g_protein | float | Giá để mua 10 g protein | EUR | lớn hơn 0 |
| gia_10g_duong | float | Giá để mua 10 g đường | EUR | lớn hơn 0 |
| nhom_hang | str | Nhóm thực phẩm lấy từ cấp của `nhan_danh_muc` (cấp lấy từ cấu hình) | không có | thẻ dạng `en:...` |
| ngoai_lai_gia | bool | Đánh dấu giá ngoại lai | không có | `True`, `False` |

## Ghi chú chất lượng dữ liệu thô

Các bất thường dưới đây quan sát được ở bước nạp (xem `notebooks/khao_sat.ipynb`, mục 5) và chưa được xử lý. Giai đoạn làm sạch chịu trách nhiệm xử lý.

| Cột | Bất thường |
|---|---|
| `energy-kcal_100g` | Giá trị lớn hơn 900 kcal/100 g (vượt ngưỡng vật lý) |
| `sugars_100g` | Giá trị lớn hơn 100 g/100 g |
| `gia`, `khoi_luong` | Giá trị bằng 0 |