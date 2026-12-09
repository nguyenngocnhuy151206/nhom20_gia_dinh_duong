# Giá năng lượng, protein và đường theo Nutri-Score của thực phẩm tại Pháp năm 2025
## Cau hoi phan tich
## Nguon du lieu

| | Nguồn 1: Open Prices (API) | Nguồn 2: Open Food Facts (CSV) |
|---|---|---|
| Địa chỉ | https://prices.openfoodfacts.org/api/v1/prices | https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz |
| Nội dung | Từng lượt ghi giá (giá, ngày, cửa hàng, mã vạch) | Thông tin sản phẩm (dinh dưỡng, thương hiệu, danh mục, nhóm thực phẩm PNNS) |
| Ngày tải | 2026-11-12 đến 2026-11-13 | 2026-11-12 |
| Giấy phép | ODbL | ODbL (cơ sở dữ liệu) và DbCL (nội dung) |

Tệp `_thong_tin_tai.json` ghi ngày 2026-11-15 là ngày chạy lại script lần cuối
(các trang đã có được dùng lại, không tải thêm).

Hai nguồn được nối theo mã vạch sản phẩm. Dữ liệu thô của nhóm là ảnh chụp tại các
ngày trên, nên chạy lại mã tải sau này có thể cho kết quả khác.

Dữ liệu thô đóng gói chung (tệp zip 16 MB, giải nén khoảng 166MB; gồm 505 trang JSON giá và 1 tệp CSV đã lọc từ Open Food Facts):
https://github.com/nguyenngocnhuy151206/nhom20_gia_dinh_duong/releases/tag/du-lieu-v2

Bản `du-lieu-v2` giống `du-lieu-v1`, chỉ thêm hai cột nhóm thực phẩm PNNS (`pnns_groups_1`,
`pnns_groups_2`) và cột `food_groups_tags` vào tệp CSV sản phẩm; số dòng và các cột cũ không đổi.

SHA-256 của `du_lieu_nhom20.zip`:
2136b337fcf90bcf76d6bdc8e019c999f69d42a21e387e919f42d41bec8133bc

Tệp Open Food Facts gốc (1.534.754.270 byte), SHA-256:
3ef110678f73b42e933a48580f95b2f7afb26c5633f50fa83b0a7019da9833c3
## Cach chay

(Đang hoàn thiện: `chay.py` và `requirements.txt` chưa xong.)

### Lấy dữ liệu thô về data/raw/

1. `git clone https://github.com/nguyenngocnhuy151206/nhom20_gia_dinh_duong.git`
2. Vào trang Releases của kho, tải `du_lieu_nhom20.zip` ở mục Assets:
   https://github.com/nguyenngocnhuy151206/nhom20_gia_dinh_duong/releases/tag/du-lieu-v2
3. Bỏ tệp zip vào thư mục gốc của kho và giải nén (Mac/Linux: `unzip du_lieu_nhom20.zip`,
   Windows: `tar -xf du_lieu_nhom20.zip`). Kết quả phải có thư mục `data/raw/`.
4. Xoá tệp zip sau khi giải nén.

## Cau truc thu muc
## Danh sach lop
## Quyet dinh lam sach du lieu

Bảng nối 49 880 dòng, 44 cột được làm sạch qua 7 bước trong `BoLamSach` (`src/gia_dinh_duong/lam_sach.py`); bản nháp từng bước nằm ở Phần 2 của `notebooks/1.0-khao-sat-ban-dau.ipynb`. Mọi ngưỡng lấy từ mục `lam_sach` trong `cau_hinh.yaml`, không viết cứng trong mã. Bảng dưới liệt kê khuyết tật theo thứ tự bước xử lý; số liệu đo trên bảng thô, hoặc trên phần còn lại sau các bước trước (có ghi chú).

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
|---|---|---|
| **Bước 1. Bản ghi trùng.** Không có `id_gia` trùng, nhưng có 1 687 dòng trùng tổ hợp `(ma_vach_chuan, id_cua_hang, ngay, gia)`. | Bỏ trùng theo `id_gia`, sau đó theo `khoa_trung`, giữ bản đầu tiên (49 880 → 48 193 dòng). | Cùng sản phẩm, cửa hàng, ngày và giá là một lượt ghi bị nhập lặp; giữ lại sẽ đếm một giá nhiều lần. |
| **Bước 2. Bản ghi `CATEGORY`** (2 359 dòng): chỉ ghi giá theo danh mục, không gắn với một mã vạch sản phẩm cụ thể. | Chỉ giữ `loai == PRODUCT`. | Không có sản phẩm để nối với Open Food Facts nên không có dữ liệu dinh dưỡng để tính chi phí. |
| **Thiếu mã vạch:** 2 360 dòng không có `ma_vach` (khoảng 5%). | Bỏ dòng có `ma_vach_chuan` thiếu hoặc rỗng. | Không nối được với sản phẩm. Hai khoá cùng là NaN vẫn "khớp" nhau khi nối, nhưng phép khớp đó vô nghĩa (xem Phần 1). |
| **Ngoài nước Pháp:** chỉ 39 925 trong 49 880 dòng thuộc `FR`; còn lại là `DE` (6 091), `BE` (972), `FI` (876), `ES` (341)… | Chỉ giữ `quoc_gia == FR`. | Câu hỏi nghiên cứu giới hạn ở Pháp năm 2025. Ba điều kiện lọc ở bước 2 loại 11 387 dòng (48 193 → 36 806). |
| **Đơn vị giá `KILOGRAM`:** `don_vi_gia` chỉ có ở khoảng 5% bảng thô; với dòng này `gia` là giá trên mỗi kg, không phải giá cả gói. Trong 36 806 dòng còn lại không dòng nào bị ảnh hưởng. | Loại dòng có `don_vi_gia` thuộc `don_vi_gia_loai` (`KILOGRAM`), không quy đổi. | Công thức `gia / khoi_luong` và ba cột chi phí giả định `gia` là giá cả gói nên sẽ sai; quy đổi cần giả định `gia` đúng với khối lượng ghi trên gói. |
| **Bước 3. Kiểu dữ liệu:** `ngay` là chuỗi (các ngày đều trong 2025-01-01 đến 2025-12-31); `gia`, `khoi_luong` cần là số. Không ô nào không ép được kiểu (`kieu_sai` = 0). | Ép `ngay` sang kiểu ngày, `gia` và `khoi_luong` sang số; ô lỗi ép thành thiếu. | Cần kiểu đúng để lọc và tính toán; ô không ép được thành thiếu thay vì làm chương trình dừng. |
| **Giá `<= 0`:** 6 dòng trong bảng thô (còn 1 dòng sau các điều kiện lọc). Giá lớn nhất là 2 102 EUR. | Bỏ dòng có `ngay` hoặc `gia` không hợp lệ, hoặc `gia <= 0` (còn 36 805 dòng). Giá lớn nhất được giữ nguyên. | Giá 0 EUR không có nghĩa. Giá cao chưa thể kết luận là lỗi (có thể là hàng đắt thật) nên không loại; giá chuẩn bất thường được gắn cờ ở bước 7. |
| **Giá khuyến mãi:** 2,4% lượt ghi là giá giảm (`giam_gia`); tỉ lệ gần như nhau giữa các hạng (A 1,9%, E 2,3%). | Giữ lại, không tách riêng. | Giá khuyến mãi cũng là giá người mua trả; tỉ lệ như nhau giữa A và E nên không làm lệch tỷ số E/A. |
| **Khối lượng `<= 0`:** 1 407 dòng trong bảng thô (1 033 dòng ở bước 3). | Đưa `khoi_luong <= 0` về thiếu, **không bỏ dòng**. | Giá trị 0 gây chia cho 0 khi tính giá trên kg hoặc lít. Dòng vẫn dùng được cho các phép đếm khác, chỉ các cột tính theo khối lượng là thiếu. |
| **Đơn vị khối lượng không phải `g`/`ml`:** `mmol/l` (11 dòng), `%` (3 dòng) và 11 957 dòng thiếu đơn vị (bảng thô). | Chỉ đổi `g` → `kg`, `ml` → `lit` (`nhom_do`). Đơn vị khác hoặc thiếu thì `nhom_do`, `gia_chuan` và ba cột chi phí là thiếu; giữ dòng. | Không quy `mmol/l` hay `%` về khối lượng hoặc thể tích được. Giá trên kg và trên lít không so sánh trực tiếp nên luôn xét riêng theo `nhom_do`. |
| **Bước 4. Giá trị thiếu ẩn:** `unknown`, `not-applicable`, chuỗi rỗng thay cho giá trị thiếu (31 871 ô trong bảng thô: `nutriscore` 9 160, `sp_nutriscore` 8 770, `sp_pnns_1` và `sp_pnns_2` mỗi cột 6 418, phần còn lại ở `ten_sp`, `thuong_hieu`, `ten_nguoi_nhap`, `ten_cua_hang`). | Đổi các chuỗi trong `gia_tri_thieu_an` thành NaN ở mọi cột chữ. Cột hạng `cot_hang` (`sp_nutriscore`) đưa về chữ thường và chỉ giữ `a` đến `e` (`hang_nutriscore`). | Thống nhất một cách đánh dấu thiếu; `unknown` và `not-applicable` không phải hạng Nutri-Score. Dùng `sp_nutriscore` vì cột này lấy từ cùng bản xuất Open Food Facts với các cột dinh dưỡng và nhóm PNNS. Sau bước này hạng thiếu ở 10 777 dòng (khoảng 29%); hạng A (4 963 dòng) và E (7 790 dòng) vẫn đủ để so sánh. |
| **Bước 5. Cách viết không thống nhất** ở `thuong_hieu` và `chuoi` (hoa/thường, dấu, khoảng trắng thừa). | Bỏ dấu, đổi chữ thường, gộp khoảng trắng: `thuong_hieu` 5 942 → 5 000 giá trị khác nhau, `chuoi` 101 → 98. | Cùng một thương hiệu hay chuỗi cửa hàng viết khác nhau sẽ bị tách thành nhiều nhóm khi thống kê. |
| **Bước 6. Chỉ số dinh dưỡng vô lý:** `nang_luong_kcal_100g` tối đa 14 746,65 (vượt 900 kcal/100 g), `duong_100g` tối đa 420 (vượt 100 g/100 g). Sau các bước lọc: 16 ô năng lượng, 1 chất béo, 4 carbohydrate, 3 đường, 7 muối nằm ngoài khoảng. | Đưa giá trị ngoài `khoang_hop_le` về NaN, không bỏ dòng. | Vượt ngưỡng vật lý (chất béo nguyên chất khoảng 900 kcal/100 g, đường không thể quá 100 g/100 g) nên là lỗi dữ liệu. Chỉ đặt NaN để giữ lại giá và các chỉ số còn dùng được của dòng đó. |
| **Thiếu ở các cột dinh dưỡng phụ:** `chat_beo_100g`, `chat_beo_bao_hoa_100g`, `carbohydrate_100g`, `muoi_100g` (thiếu khoảng 24 đến 26% trong bảng nối). | Giữ NaN, không điền. | Bốn cột này không tham gia tỷ số E/A. Điền trung vị chung của mọi loại thực phẩm sẽ tạo số liệu không có thật (ví dụ nước khoáng bị gán lượng muối của "món ăn trung vị") và dễ bị dùng nhầm khi vẽ biểu đồ. |
| **Bước 7. Hàm lượng bằng 0 hoặc rất nhỏ** (36 806 dòng): năng lượng `= 0` 669 dòng, `0 < x < 4` 416 dòng; protein `= 0` 2 626, `0 < x < 0.5` 934; đường `= 0` 2 475, `0 < x < 0.5` 1 226. Ví dụ nước khoáng CONTREX (năng lượng 0,0001 kcal/100 ml) cho `gia_100kcal` khoảng 36 667 EUR. | Chỉ tính `gia_100kcal`, `gia_10g_protein`, `gia_10g_duong` khi hàm lượng trên 100 g/ml không nhỏ hơn `nang_luong_toi_thieu` (4.0), `protein_toi_thieu` (0.5), `duong_toi_thieu` (0.5). Dưới ngưỡng thì chi phí là thiếu, cột hàm lượng gốc giữ nguyên. | Chia cho số gần 0 làm chi phí phình to, kéo lệch tỷ số E/A; vấn đề giống nhau ở cả ba chất nên đặt ngưỡng chung. 4 kcal và 0,5 g tham chiếu quy định ghi nhãn dinh dưỡng của EU (Regulation (EC) No 1924/2006: công bố "không năng lượng" tối đa 4 kcal/100 ml, "không đường" tối đa 0,5 g/100 g); protein đặt cùng 0,5 g để nhất quán. Kết quả: `gia_100kcal` thiếu 30,2%, `gia_10g_protein` 36,4%, `gia_10g_duong` 36,5%. |
| **Nhóm thực phẩm:** `sp_danh_muc` thiếu 92% (95% trong bảng nối); `nhan_danh_muc` là danh sách nhiều thẻ ở nhiều cấp, không cho mỗi sản phẩm một nhóm duy nhất. | `nhom_hang` lấy thẳng từ nhóm PNNS cấp 2 của Open Food Facts (`cot_nhom_hang_nguon` = `sp_pnns_2`); giá trị `unknown` đã thành NaN ở bước 4. `nhom_hang` thiếu ở 24,6% dòng. | Nhóm PNNS do Open Food Facts tính sẵn, mỗi sản phẩm thuộc đúng một nhóm. Cấp 1 (`sp_pnns_1`) giữ khoảng 90% lượt ghi A/E nhưng quá rộng (ví dụ nhóm cá–thịt–trứng: A chủ yếu là trứng, E chủ yếu là thịt chế biến) nên chỉ dùng cho phân tích độ nhạy. Với cấp 2 và ngưỡng 10 sản phẩm mỗi hạng (`phan_tich.so_sp_toi_thieu`), còn 9 nhóm cho năng lượng và protein, 7 nhóm cho đường (Phần 2 của notebook). |
| **Giá chuẩn bất thường:** giá trên kg/lít lệch phải rất mạnh (trung vị 10,50 EUR, lớn nhất 3 950 EUR; độ lệch 31,8, sau khi lấy log còn 0,1). | Gắn `ngoai_lai_gia = True` khi điểm z của log(`gia_chuan`) trong từng (`nhom_hang`, `nhom_do`) vượt `nguong_ngoai_lai` (3.0); nhóm ít hơn `nhom_toi_thieu_ngoai_lai` (10) dòng thì không gắn cờ: 171 dòng (0,46%). Không xoá dòng. | Tính trên log vì điểm z trên thang gốc bị chính các giá trị cực lớn làm phình trung bình và độ lệch chuẩn; tính trong từng nhóm hàng vì giá trên kg khác nhau tự nhiên giữa các loại thực phẩm. Chưa phân biệt được hàng đắt thật với lỗi nhập nên chỉ gắn cờ; Phần 3 dùng cờ này để kiểm tra độ nhạy. |

**Kết quả.** 49 880 → 36 805 dòng (loại 13 075: 1 687 dòng trùng, 11 387 dòng không đạt điều kiện lọc, 1 dòng giá không hợp lệ) và 51 cột (44 cột gốc + 7 cột dẫn xuất: `nhom_do`, `gia_chuan`, `gia_100kcal`, `gia_10g_protein`, `gia_10g_duong`, `nhom_hang`, `ngoai_lai_gia`). `thong_ke_lam_sach`: `gia_tri_thieu` 31 871 (số ô thiếu ẩn được đưa về NaN, không phải số dòng), `ban_ghi_trung` 1 687 (số dòng), `kieu_sai` 0 (số ô), `danh_muc_chuan_hoa` 1 161 (số giá trị chữ được gộp).

**Lưu ý cho phần phân tích.**
- Mỗi dòng của `bang_sach` là một lượt ghi giá. Phần 3 gộp về mức sản phẩm (mỗi mã vạch một dòng, giá là trung vị các lượt ghi) trước khi ước lượng tỷ số chi phí E/A.
- `gia_100kcal`, `gia_10g_protein`, `gia_10g_duong` là thiếu khi sản phẩm thiếu dữ liệu dinh dưỡng, hàm lượng dưới ngưỡng hoặc không tính được khối lượng; bỏ NaN riêng cho từng thước đo.
- `nhom_hang` thiếu (24,6%) thì bỏ dòng đó khi so sánh trong cùng nhóm; chỉ giữ nhóm có ít nhất `phan_tich.so_sp_toi_thieu` (10) sản phẩm hạng A và 10 sản phẩm hạng E.
- `ngoai_lai_gia` chỉ là cờ, không loại dòng nào; dùng cho phân tích độ nhạy.
## Ket qua chinh
## Moi truong