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
| Lop | Tep | Vai tro |
|---|---|---|
| `CauHinh` | `src/gia_dinh_duong/cau_hinh.py` | Doc va kiem tra `cau_hinh.yaml`; cung cap seed, thu muc, nguon du lieu va cac muc (`lam_sach`, `phan_tich`). |
| `BoLamSach` | `src/gia_dinh_duong/lam_sach.py` | Lam sach bang noi qua 8 buoc (xem muc "Quyet dinh lam sach du lieu"). |
| `BoUocLuong` | `src/gia_dinh_duong/phan_tich.py` | Uoc luong ty so trung vi hang E chia hang A kem khoang tin cay 95% bang bootstrap (`ty_so_hang`); tinh chi so gia theo nhom (`ty_so_gia`). |
| `BoPhanTich` | `src/gia_dinh_duong/phan_tich.py` | Loc hang va nhom du dieu kien, goi `BoUocLuong` cho tung thuoc do va tra loi cau hoi phan tich (`tra_loi_cau_hoi`). |
| `LoiCauHinh` | `src/gia_dinh_duong/lop_co_so.py` | Ngoai le khi cau hinh thieu hoac sai. |
| `LoiPhanTich` | `src/gia_dinh_duong/lop_co_so.py` | Ngoai le khi du lieu hoac tham so phan tich khong hop le. |
## Quyet dinh lam sach du lieu

Bang noi 49 880 dong, 41 cot duoc lam sach qua 8 buoc trong `BoLamSach` (`src/gia_dinh_duong/lam_sach.py`); ban nhap tung buoc nam o Phan 2 cua `notebooks/1.0-khao-sat-ban-dau.ipynb`. Moi nguong lay tu muc `lam_sach` trong `cau_hinh.yaml`, khong viet cung trong ma. Bang duoi liet ke khuyet tat theo thu tu buoc xu ly; so lieu do tren bang tho, hoac tren phan con lai sau cac buoc truoc (co ghi chu).

| Khuyet tat gap phai | Cach xu li | Li do chon cach do |
|---|---|---|
| **Buoc 1. Ban ghi trung.** Khong co `id_gia` trung, nhung co 1 687 dong trung to hop `(ma_vach_chuan, id_cua_hang, ngay, gia)`. | Bo trung theo `id_gia`, sau do theo `khoa_trung`, giu ban dau tien (49 880 -> 48 193 dong). | Cung san pham, cua hang, ngay va gia la mot luot ghi bi nhap lap; giu lai se dem mot gia nhieu lan. |
| **Buoc 2. Ban ghi `CATEGORY`** (2 359 dong): chi ghi gia theo danh muc, khong gan voi mot ma vach san pham cu the. | Chi giu `loai == PRODUCT`. | Khong co san pham de noi voi Open Food Facts nen khong co du lieu dinh duong de tinh chi phi. |
| **Thieu ma vach:** 2 360 dong khong co `ma_vach` (khoang 5%). | Bo dong co `ma_vach_chuan` thieu hoac rong. | Khong noi duoc voi san pham. Hai khoa cung la NaN van "khop" nhau khi noi, nhung phep khop do vo nghia (xem Phan 1). |
| **Ngoai nuoc Phap:** chi 39 925 trong 49 880 dong thuoc `FR`; con lai la `DE` (6 091), `BE` (972), `FI` (876), `ES` (341)... | Chi giu `quoc_gia == FR`. | Cau hoi nghien cuu gioi han o Phap nam 2025. Ba dieu kien loc o buoc 2 loai 11 387 dong (48 193 -> 36 806). |
| **Don vi gia `KILOGRAM`:** `don_vi_gia` chi co o khoang 5% bang tho; voi dong nay `gia` la gia tren moi kg, khong phai gia ca goi. Trong 36 806 dong con lai khong dong nao bi anh huong. | Loai dong co `don_vi_gia` thuoc `don_vi_gia_loai` (`KILOGRAM`), khong quy doi. | Cong thuc `gia / khoi_luong` va ba cot chi phi gia dinh `gia` la gia ca goi nen se sai; quy doi can gia dinh `gia` dung voi khoi luong ghi tren goi. |
| **Buoc 3. Kieu du lieu:** `ngay` la chuoi (cac ngay deu trong 2025-01-01 den 2025-12-31); `gia`, `khoi_luong` can la so. Khong o nao khong ep duoc kieu (`kieu_sai` = 0). | Ep `ngay` sang kieu ngay, `gia` va `khoi_luong` sang so; o loi ep thanh thieu. | Can kieu dung de loc va tinh toan; o khong ep duoc thanh thieu thay vi lam chuong trinh dung. |
| **Gia `<= 0`:** 6 dong trong bang tho (con 1 dong sau cac dieu kien loc). Gia lon nhat la 2 102 EUR. | Bo dong co `ngay` hoac `gia` khong hop le, hoac `gia <= 0` (con 36 805 dong). Gia lon nhat duoc giu nguyen. | Gia 0 EUR khong co nghia. Gia cao chua the ket luan la loi (co the la hang dat that) nen khong loai; gia chuan bat thuong duoc gan co o buoc 7. |
| **Khoi luong `<= 0`:** 1 407 dong trong bang tho (1 033 dong o buoc 3). | Dua `khoi_luong <= 0` ve thieu, **khong bo dong**. | Gia tri 0 gay chia cho 0 khi tinh gia tren kg hoac lit. Dong van dung duoc cho cac phep dem khac, chi cac cot tinh theo khoi luong la thieu. |
| **Don vi khoi luong khong phai `g`/`ml`:** `mmol/l` (11 dong), `%` (3 dong) va 11 957 dong thieu don vi (bang tho). | Chi doi `g` -> `kg`, `ml` -> `lit` (`nhom_do`). Don vi khac hoac thieu thi `nhom_do`, `gia_chuan` va ba cot chi phi la thieu; giu dong. | Khong quy `mmol/l` hay `%` ve khoi luong hoac the tich duoc. Gia tren kg va tren lit khong so sanh truc tiep nen luon xet rieng theo `nhom_do`. |
| **Buoc 4. Gia tri thieu an:** `unknown`, `not-applicable`, chuoi rong thay cho gia tri thieu (19 035 o trong bang tho; rieng `nutriscore` 9 160 o: 6 585 `unknown` va 2 575 `not-applicable`). | Doi cac chuoi trong `gia_tri_thieu_an` thanh NaN o moi cot chu. `nutriscore` dua ve chu thuong va chi giu `a` den `e` (`hang_nutriscore`). | Thong nhat mot cach danh dau thieu; `unknown` va `not-applicable` khong phai hang Nutri-Score. Con 5 hang, thieu 10 761 dong (khoang 29%); hang A (4 954 dong) va E (7 793 dong) van du de so sanh. |
| **Buoc 5. Cach viet khong thong nhat** o `thuong_hieu` va `chuoi` (hoa/thuong, dau, khoang trang thua). | Bo dau, doi chu thuong, gop khoang trang: `thuong_hieu` 5 942 -> 5 000 gia tri khac nhau, `chuoi` 101 -> 98. | Cung mot thuong hieu hay chuoi cua hang viet khac nhau se bi tach thanh nhieu nhom khi thong ke. |
| **Buoc 6. Chi so dinh duong vo ly:** `nang_luong_kcal_100g` toi da 14 746,65 (vuot 900 kcal/100 g), `duong_100g` toi da 420 (vuot 100 g/100 g). Sau cac buoc loc: 16 o nang luong, 1 chat beo, 4 carbohydrate, 3 duong, 7 muoi nam ngoai khoang. | Dua gia tri ngoai `khoang_hop_le` ve NaN, khong bo dong. | Vuot nguong vat ly (chat beo nguyen chat khoang 900 kcal/100 g, duong khong the qua 100 g/100 g) nen la loi du lieu. Chi dat NaN de giu lai gia va cac chi so con dung duoc cua dong do. |
| **Buoc 7. Ham luong bang 0 hoac rat nho** (36 806 dong): nang luong `= 0` 669 dong, `0 < x < 4` 416 dong; protein `= 0` 2 626, `0 < x < 0.5` 934; duong `= 0` 2 475, `0 < x < 0.5` 1 226. Vi du nuoc khoang CONTREX (nang luong 0,0001 kcal/100 ml) cho `gia_100kcal` ~36 667 EUR. | Chi tinh `gia_100kcal`, `gia_10g_protein`, `gia_10g_duong` khi ham luong tren 100 g/ml khong nho hon `nang_luong_toi_thieu` (4.0), `protein_toi_thieu` (0.5), `duong_toi_thieu` (0.5). Duoi nguong thi chi phi la thieu, cot ham luong goc giu nguyen. | Chia cho so gan 0 lam chi phi phinh to, keo lech ty so E/A; van de giong nhau o ca ba chat nen dat nguong chung. 4 kcal va 0,5 g tham chieu quy dinh ghi nhan dinh duong cua EU (Regulation (EC) No 1924/2006: cong bo "khong nang luong" toi da 4 kcal/100 ml, "khong duong" toi da 0,5 g/100 g); protein dat cung 0,5 g de nhat quan. Ket qua: `gia_100kcal` thieu 30,2%, `gia_10g_protein` 36,4%, `gia_10g_duong` 36,5%. |
| **Khong co nhom thuc pham dung duoc:** `sp_danh_muc` thieu 92% (95% trong bang noi). `nhan_danh_muc` (thieu khoang 5%) la danh sach the tu tong quat den chi tiet, lan the khong phai tieng Anh (vi du `fr:Type "crème de soja"`). | `nhom_hang` = the thu `cap_danh_muc` (= 3, dem tu 1) trong cac the bat dau bang `en:`. Danh sach ngan hon cap thi lay the `en:` cuoi (2,8% dong); khong co the `en:` nao thi de thieu (15,1% dong). | So sanh cap 1 den 3 (Phan 2.2): cap 1 (168 nhom, vi du `en:plant-based-foods-and-beverages`) va cap 2 (353 nhom, vi du `en:plant-based-foods`) con lan nhieu loai thuc pham; cap 3 co 680 nhom va 23 nhom du mau ca hang A va E (>= 5 san pham moi hang) so voi 12 va 14 o cap 1 va 2, hop voi cau hoi so sanh E voi A trong cung nhom. Chi giu the `en:` de cac nhom cung mot he ten (the `fr:` la van ban tu do). Lay the cuoi thay vi bo dong de giu nhieu du lieu, chap nhan nhom tho hon cho san pham it the. Nguong mau 5 la tam thoi, D chot nguong that o muc `phan_tich`. |
| **Gia chuan bat thuong:** goi rat lon hoac gia rat cao (khoi luong lon nhat 60 000 g/ml o bang tho) co the la hang si, nhap sai don vi hoac hang dat that. | Gan `ngoai_lai_gia = True` khi diem chuan hoa (`StandardScaler`) cua `gia_chuan` trong tung `nhom_do` vuot `nguong_ngoai_lai` (3.0): 169 dong (0,46%). Khong xoa dong. | Chua the phan biet hang dat that voi loi nhap; xoa se mat du lieu nen chi gan co, Phan 3 quyet dinh co loai khi uoc luong hay khong. Cac cot `gia_*` van con gia tri cuc doan nen can thong ke ben vung (trung vi, thang log hoac cat duoi). |
| **Buoc 8. Thieu o cac cot dinh duong phu:** `chat_beo_100g`, `chat_beo_bao_hoa_100g`, `carbohydrate_100g`, `muoi_100g` (thieu khoang 24 den 26% trong bang noi). | Dien trung vi bang `SimpleImputer` trong `Pipeline` (`cot_dien_thieu`). Khong dien `nang_luong_kcal_100g`, `protein_100g`, `duong_100g`, `nutriscore`. | Bon cot phu khong tham gia ty so E/A nen dien trung vi (it bi keo lech boi gia tri cuc doan). Bon cot cot loi phuc vu cau hoi nghien cuu; dien se tao so lieu khong co that. |

**Ket qua.** 49 880 -> 36 805 dong (loai 13 075: 1 687 dong trung, 11 387 dong khong dat dieu kien loc, 1 dong gia khong hop le) va 48 cot (41 cot goc + 7 cot dan xuat: `nhom_do`, `gia_chuan`, `gia_100kcal`, `gia_10g_protein`, `gia_10g_duong`, `nhom_hang`, `ngoai_lai_gia`). `thong_ke_lam_sach`: `gia_tri_thieu` 19 035, `ban_ghi_trung` 1 687, `kieu_sai` 0, `danh_muc_chuan_hoa` 1 161.

**Luu y cho phan phan tich.**
- `gia_100kcal`, `gia_10g_protein`, `gia_10g_duong` la thieu khi san pham thieu du lieu dinh duong, ham luong duoi nguong hoac khong tinh duoc khoi luong; bo NaN rieng cho tung thuoc do khi uoc luong ty so E/A.
- `nhom_hang` thieu (15,1%) thi bo dong do khi so sanh trong cung nhom.
- `ngoai_lai_gia` chi la co, chua loai dong nao.
## Ket qua chinh
| Thuoc do | Ty so E/A | Can duoi (2,5%) | Can tren (97,5%) |
|---|---|---|---|
| `gia_100kcal` | `0.8829848816472353` | `0.8525354812358321` | `0.9140511588494438` |
| `gia_10g_protein` | `1.2811013136558054` | `1.231563295098565` | `1.322679433033451` |
| `gia_10g_duong` | `0.9495265741398697` | `0.9026153296323045` | `0.9823146403574495` |
## Moi truong