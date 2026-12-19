# Từ điển dữ liệu

Bảng dữ liệu sau bước nạp (`nap_du_lieu`): **49 880 dòng, 44 cột**. Mỗi dòng là một lượt ghi giá của Open Prices, đã nối (nối trái) với Open Food Facts (OFF) theo mã vạch. Tỷ lệ thiếu tính trên cả bảng đã nối, nên cột lấy từ OFF còn gồm cả các dòng không khớp được sản phẩm (khớp 86%).

"Miền giá trị" là khoảng hợp lệ theo định nghĩa của nguồn; giá trị ngoài khoảng được xử lý ở bước làm sạch. Cột "Thiếu" chỉ đếm ô `NaN`; các ô ghi `unknown`, `not-applicable` hoặc chuỗi rỗng (thiếu ẩn) chưa được tính, và được đổi thành `NaN` ở bước 4 của làm sạch.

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

## Nguồn 2: Open Food Facts (CSV đã lọc, 19 cột thêm vào)

Các cột này đổi tên lúc đọc (xem `nguon.san_pham.ten_cot` trong `cau_hinh.yaml`); tệp gốc giữ tên của Open Food Facts. Tiền tố `sp_` dành cho cột trùng ý với một cột của bảng giá. Giá trị dinh dưỡng tính trên 100 g (sản phẩm rắn) hoặc 100 ml (đồ uống).

| Cột | Tên gốc trong CSV | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
|---|---|---|---|---|---|---|
| sp_ma_vach | code | object | Mã vạch theo nguồn sản phẩm | không có | chuỗi chữ số | 14% |
| sp_tao_luc | created_t | float | Thời điểm sản phẩm được tạo | giây Unix | số dương | 14% |
| sp_sua_luc | last_modified_t | float | Thời điểm sản phẩm được sửa gần nhất | giây Unix | số dương | 14% |
| sp_ten | product_name | str | Tên sản phẩm | không có | văn bản tự do | 16% |
| sp_thuong_hieu | brands | str | Thương hiệu | không có | văn bản tự do | 18% |
| sp_danh_muc | categories | str | Danh mục do người dùng nhập (gần như trống, không dùng) | không có | văn bản tự do | 95% |
| sp_nuoc_ban | countries_tags | str | Nước bán sản phẩm | không có | thẻ dạng `en:france`... | 14% |
| sp_nutriscore | nutriscore_grade | str | Hạng Nutri-Score theo nguồn sản phẩm; cột hạng dùng cho phân tích (`cot_hang`) | không có | `a`, `b`, `c`, `d`, `e` (còn có `unknown`, `not-applicable`) | 15% |
| sp_nova | nova_group | float | Nhóm NOVA theo nguồn sản phẩm | không có | 1, 2, 3, 4 | 32% |
| sp_pnns_1 | pnns_groups_1 | str | Nhóm thực phẩm PNNS cấp 1 (nhóm lớn) do OFF tính sẵn; dùng cho phân tích độ nhạy | không có | 11 nhóm, ví dụ `Sugary snacks`, `Beverages` (còn có `unknown`) | 15% |
| sp_pnns_2 | pnns_groups_2 | str | Nhóm thực phẩm PNNS cấp 2 (nhóm con); nguồn của `nhom_hang` (`cot_nhom_hang_nguon`) | không có | khoảng 40 nhóm, ví dụ `Breakfast cereals`, `Milk and yogurt` (còn có `unknown`) | 15% |
| sp_nhom_thuc_pham | food_groups_tags | str | Thẻ nhóm thực phẩm theo cách phân nhóm mới của OFF; chỉ dùng để đối chiếu với PNNS | không có | thẻ dạng `en:...` | 28% |
| nang_luong_kcal_100g | energy-kcal_100g | float | Năng lượng | kcal trên 100 g (hoặc 100 ml) | 0 đến 14746.65 (hợp lệ: 0 đến 900; vượt là lỗi, bước 6 đặt `NaN`) | 24% |
| chat_beo_100g | fat_100g | float | Chất béo | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 24% |
| chat_beo_bao_hoa_100g | saturated-fat_100g | float | Chất béo bão hòa | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 25% |
| carbohydrate_100g | carbohydrates_100g | float | Carbohydrate | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 24% |
| duong_100g | sugars_100g | float | Đường | g trên 100 g (hoặc 100 ml) | 0 đến 420 (hợp lệ: 0 đến 100; vượt là lỗi, bước 6 đặt `NaN`) | 25% |
| protein_100g | proteins_100g | float | Protein | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 24% |
| muoi_100g | salt_100g | float | Muối | g trên 100 g (hoặc 100 ml) | 0 đến 100 | 26% |

## Cột tạo thêm trong bước làm sạch

Bảng sạch: **36 805 dòng, 51 cột** (44 cột của bảng nối và 7 cột tạo thêm). Tỷ lệ thiếu tính trên bảng sạch.

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị | Thiếu |
|---|---|---|---|---|---|
| nhom_do | str | Nhãn đơn vị của `gia_chuan`: dòng có `don_vi_khoi_luong` là `g` thì ghi `kg` (giá trên kg), là `ml` thì ghi `lit` (giá trên lít); đơn vị khác hoặc thiếu thì `NaN` | không có | `kg`, `lit` | 20.8% |
| gia_chuan | float | Giá trên một kg hoặc một lít, bằng `gia / khoi_luong * 1000` | EUR trên kg hoặc EUR trên lít (theo `nhom_do`) | lớn hơn 0 | 20.8% |
| gia_100kcal | float | Giá để mua 100 kcal của sản phẩm; `NaN` khi năng lượng nhỏ hơn `nang_luong_toi_thieu` | EUR trên 100 kcal | lớn hơn 0 | 30.2% |
| gia_10g_protein | float | Giá để mua 10 g protein; `NaN` khi protein nhỏ hơn `protein_toi_thieu` | EUR trên 10 g protein | lớn hơn 0 | 36.4% |
| gia_10g_duong | float | Giá để mua 10 g đường; `NaN` khi đường nhỏ hơn `duong_toi_thieu` | EUR trên 10 g đường | lớn hơn 0 | 36.5% |
| nhom_hang | str | Nhóm thực phẩm, lấy từ cột `cot_nhom_hang_nguon` trong cấu hình (`sp_pnns_2`); `unknown` đã thành `NaN` | không có | khoảng 40 nhóm PNNS cấp 2 | 24.6% |
| ngoai_lai_gia | bool | `True` nếu điểm z của log(`gia_chuan`) trong cùng (`nhom_hang`, `nhom_do`) có trị tuyệt đối lớn hơn `nguong_ngoai_lai`; nhóm ít hơn `nhom_toi_thieu_ngoai_lai` dòng không gắn cờ. Chỉ đánh dấu, không xóa dòng (171 dòng, 0.46%) | không có | `True`, `False` | 0% |

## Thống kê làm sạch (`thong_ke_lam_sach`)

| Khóa | Định nghĩa | Trên dữ liệu thật |
|---|---|---|
| gia_tri_thieu | Số **ô** mang giá trị thiếu ẩn (các chuỗi khai trong `gia_tri_thieu_an`) trong bảng trước khi làm sạch | 31 871 |
| ban_ghi_trung | Số dòng bị coi là trùng (trùng `id_gia` hoặc trùng bộ khóa `khoa_trung`), không tính bản được giữ lại | 1 687 |
| kieu_sai | Số ô ở cột ngày, giá, khối lượng có giá trị nhưng không ép được về đúng kiểu | 0 |
| danh_muc_chuan_hoa | Số giá trị chữ khác nhau được gộp nhờ chuẩn hóa (số giá trị khác nhau trước trừ số sau) | 1 161 |

## Kết quả phân tích

Phần phân tích không thêm cột vào bảng sạch. Bảng sạch được gộp về mức sản phẩm (mỗi mã vạch một dòng, giá là trung vị các lượt ghi); với mỗi thước đo, chỉ giữ các nhóm `nhom_hang` có ít nhất `so_sp_toi_thieu` sản phẩm hạng A và `so_sp_toi_thieu` sản phẩm hạng E (cấu hình mục `phan_tich`). 

### `ket_qua/bang/bang_theo_nhom.csv`

Mỗi dòng là một (thước đo, nhóm) đủ điều kiện.

| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| thuoc_do | str | Thước đo: `100kcal`, `10g_protein` hoặc `10g_duong` | không có | 3 giá trị |
| nhom_hang | str | Nhóm thực phẩm PNNS cấp 2 | không có | các nhóm đủ điều kiện (7–9 nhóm mỗi thước đo) |
| so_sp_a | int | Số sản phẩm hạng A của nhóm có giá trị ở thước đo này | sản phẩm | ≥ `so_sp_toi_thieu` |
| so_sp_e | int | Số sản phẩm hạng E của nhóm có giá trị ở thước đo này | sản phẩm | ≥ `so_sp_toi_thieu` |
| trung_vi_a | float | Trung vị chi phí của các sản phẩm hạng A | EUR trên 100 kcal, 10 g protein hoặc 10 g đường | lớn hơn 0 |
| trung_vi_e | float | Trung vị chi phí của các sản phẩm hạng E | như `trung_vi_a` | lớn hơn 0 |
| ty_so | float | Tỷ số `trung_vi_e / trung_vi_a` của nhóm | lần | lớn hơn 0 (dưới 1: E rẻ hơn A) |

### Khóa `ket_qua` trong `ket_qua/tom_tat.json`

| Khóa | Kiểu | Ý nghĩa |
|---|---|---|
| ty_so_<thuoc_do> | float | Trung vị các tỷ số nhóm, làm tròn 3 chữ số: sản phẩm E tốn gấp bao nhiêu lần sản phẩm A |
| khoang_tin_cay_<thuoc_do> | str | Khoảng tin cậy theo `do_tin_cay` (95%) của tỷ số trên, dạng "dưới - trên"; tính bằng bootstrap lấy mẫu lại sản phẩm trong từng nhóm, `so_lan_bootstrap` vòng, hạt giống `seed` |
