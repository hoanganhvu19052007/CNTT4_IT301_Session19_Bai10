# Phân tích và thiết kế: bảng thi đua tài xế

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `valid_drivers` | `drivers`: `list[tuple[str, str, int, float]]` (mã, tên gọi, số chuyến, điểm hài lòng) | `tuple[list[tuple], list[str]]`: gồm danh sách tài xế hợp lệ và danh sách rỗng `[]`, giữ nguyên thứ tự ban đầu | **Bẫy 3 (bản ghi lỗi):** Tách bản ghi có điểm ngoài $[0, 5]$ (kiểm tra trước) hoặc số chuyến $< 0$ (kiểm tra sau) vào list thông báo dạng `"Bỏ qua <mã>: điểm <điểm>"` hoặc `"Bỏ qua <mã>: số chuyến <số chuyến>"`. **Bẫy 5:** Không làm thay đổi list gốc. |
| `rank_drivers` | `drivers`: `list[tuple[str, str, int, float]]`, `rule`: `str` | `list[str]`: danh sách mã tài xế đã sắp xếp theo quy tắc `"thi đua"` hoặc `"danh bạ"` | **Bẫy 1 (3 tầng bằng nhau):** Mã nhỏ xếp trước. **Bẫy 2 (chiều giảm chuỗi):** Tên giảm dần nhưng cùng tên mã tăng dần (`TX150` trước `TX204`). **Bẫy 4 (quy tắc ở biên):** Chuẩn hóa `rule` bằng `normalize` (chấp nhận viết hoa, thừa khoảng trắng); nếu quy tắc sai trả về chuỗi `"Quy tắc không hợp lệ: <rule đã chuẩn hóa>"`. **Bẫy 5:** Không sửa list gốc; 5.000 tài xế chạy xong trong $< 1$ giây. |
| `board` | `drivers`: `list[tuple[str, str, int, float]]`, `rule`: `str`, `k`: `int` | `list[str]`: tối đa `k` dòng xếp hạng dạng `"1. TX098 Hưng 4.9 điểm, 61 chuyến"`, nối tiếp là các dòng `"Bỏ qua ..."` (nếu có) | **Bẫy 3:** Bản ghi lỗi không có mặt trong phần xếp hạng, nằm ở cuối danh sách theo thứ tự gốc. **Bẫy 4:** Quy tắc sai trả về list 1 phần tử `["Quy tắc không hợp lệ: <rule đã chuẩn hóa>"]`. Nếu `k <= 0` không lấy dòng xếp hạng nào (chỉ còn các dòng `Bỏ qua ...`); nếu `k` lớn hơn số tài xế hợp lệ thì lấy hết. **Bẫy 5:** Không sửa list gốc. |

## 2. Khóa cho quy tắc thi đua

Quy tắc `thi đua` yêu cầu sắp xếp **một lượt** bằng `sorted` với hàm khóa tuple:

```python
key=lambda d: (-d[3], -d[2], d[0])
```

- `d[3]` (điểm hài lòng) là số thực (`float`), `d[2]` (số chuyến) là số nguyên (`int`). Vì cả hai đều là kiểu số, ta có thể **đổi dấu âm** (`-d[3]`, `-d[2]`) để biến bài toán sắp xếp giảm dần thành sắp xếp tăng dần.
- `d[0]` (mã tài xế) giữ nguyên dấu để Python sắp xếp tăng dần khi hai tiêu chí trước bằng nhau.
- Với khóa này, ta không dùng `reverse=True` vì `reverse=True` sẽ đảo chiều cả tiêu chí mã tài xế.

## 3. Danh bạ bằng hai lượt

Do Python không cho phép đổi dấu trực tiếp chuỗi (`-d[1]` gây lỗi `TypeError`), ta tận dụng **tính ổn định (stability)** của thuật toán Timsort trong hàm `sorted()` để sắp xếp **hai lượt**:

- **Lượt 1 (tiêu chí phụ trước):** Sắp xếp theo mã `d[0]` **tăng dần** (`reverse=False`).
- **Lượt 2 (tiêu chí chính sau):** Sắp xếp theo tên gọi `d[1]` **giảm dần** (`reverse=True`). Vì `sorted()` ổn định, hai tài xế có cùng tên gọi sẽ giữ nguyên thứ tự tương đối từ Lượt 1 (tức là mã tăng dần).

**Chạy tay trên 6 tài xế hợp lệ:**
Dữ liệu ban đầu: `[TX204 (Minh), TX117 (Khang), TX309 (Long), TX150 (Minh), TX221 (Tâm), TX098 (Hưng)]`

| Lượt | Khóa | Thứ tự sau lượt |
|---|---|---|
| Lượt 1 | `key=lambda d: d[0]`, `reverse=False` | `TX098 (Hưng), TX117 (Khang), TX150 (Minh), TX204 (Minh), TX221 (Tâm), TX309 (Long)` |
| Lượt 2 | `key=lambda d: d[1]`, `reverse=True` | `TX221 (Tâm), TX150 (Minh), TX204 (Minh), TX309 (Long), TX117 (Khang), TX098 (Hưng)` |

- **Nếu dùng sai `sorted(drivers, key=lambda d: (d[1], d[0]), reverse=True)`:** Cả tên và mã đều bị đảo ngược, dẫn đến hai tài xế tên Minh bị xếp thành **`TX204` trước `TX150`** (sai yêu cầu mã tăng dần khi cùng tên).

## 4. Giải thuật `board` và lưu đồ

**Các bước thực hiện:**
- **B1:** Chuẩn hóa quy tắc `norm_rule = normalize(rule)`.
- **B2:** Nếu `norm_rule` không nằm trong `RULES`, trả về `[f"Quy tắc không hợp lệ: {norm_rule}"]`.
- **B3:** Gọi `good, skipped = valid_drivers(drivers)` để tách tài xế hợp lệ và danh sách thông báo lỗi.
- **B4:** Sắp xếp `good` theo `norm_rule` (dùng logic sắp xếp 1 lượt cho `"thi đua"` hoặc 2 lượt cho `"danh bạ"`).
- **B5:** Nếu `k > 0`, lấy `top = sorted_good[:k]`; ngược lại `top = []`.
- **B6:** Định dạng từng phần tử trong `top` với chỉ số `i` bắt đầu từ 1 thành `f"{i}. {d[0]} {d[1]} {d[3]} điểm, {d[2]} chuyến"`.
- **B7:** Nối danh sách dòng xếp hạng với `skipped` và trả về kết quả.

**Lưu đồ (Flowchart):**

```mermaid
flowchart TD
    A([Bắt đầu: drivers, rule, k]) --> B[B1: norm_rule = normalize(rule)]
    B --> C{B2: norm_rule in RULES?}
    C -- Không --> D([Trả về: Quy tắc không hợp lệ])
    C -- Có --> E[B3: good, skipped = valid_drivers(drivers)]
    E --> F[B4: Sắp xếp good theo norm_rule]
    F --> G{B5: k > 0?}
    G -- Có --> H[Lấy k phần tử đầu]
    G -- Không --> I[Danh sách xếp hạng rỗng]
    H --> J[B6: Định dạng dòng 1..k]
    I --> K[B7: Nối với skipped]
    J --> K
    K --> L([Kết thúc: Trả về list dòng])
```

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `rank_drivers(DRIVERS, "thi đua")` (Bẫy 1: 3 tầng bằng nhau) | `['TX098', 'TX117', 'TX150', 'TX204', 'TX309', 'TX221']` | `['TX098', 'TX117', 'TX150', 'TX204', 'TX309', 'TX221']` |
| `rank_drivers(DRIVERS, "danh bạ")` (Bẫy 2: tên giảm, mã tăng) | `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']` | `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']` |
| `valid_drivers(DRIVERS + [TX999 điểm 5.5, TX888 chuyến -2])` (Bẫy 3) | 6 tài xế hợp lệ, `['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2']` | 6 tài xế hợp lệ, `['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2']` |
| `board(DRIVERS, " THI ĐUA ", 2)` và `board(DRIVERS, "doanh thu", 3)` (Bẫy 4) | 2 dòng đầu hợp lệ; `['Quy tắc không hợp lệ: doanh thu']` | Khớp 100% |
| `board(data_co_loi, "thi đua", 0)` và `k=99` (Bẫy 4) | `k=0` trả 2 dòng bỏ qua; `k=99` trả đủ 8 dòng (6 xếp hạng + 2 bỏ qua) | `len=2` (0+2) và `len=8` (6+2) |
| `5000` tài xế với `rank_drivers(data, "danh bạ")` & kiểm tra không sửa list gốc (Bẫy 5) | Chạy xong `< 1s`, `data == DRIVERS` sau khi gọi | Xong trong vài ms, `data` không đổi |

## 6. Độ phức tạp

Gọi $n$ là số lượng tài xế đầu vào:
- **`rank_drivers` (quy tắc `"thi đua"`):**
  - Thời gian: $O(n \log n)$ (1 lượt `sorted` sử dụng Timsort).
  - Bộ nhớ phụ: $O(n)$ (lưu list kết quả và vùng nhớ đệm của Timsort).
- **`rank_drivers` (quy tắc `"danh bạ"`):**
  - Thời gian: $O(n \log n)$ (2 lượt `sorted` liên tiếp: $2 \times O(n \log n) = O(n \log n)$).
  - Bộ nhớ phụ: $O(n)$ (tạo list trung gian sau lượt 1 và list kết quả sau lượt 2).
- **`board`:**
  - Thời gian: $O(n \log n)$ (duyệt lọc $O(n)$ + sắp xếp $O(n \log n)$ + cắt lát và định dạng $O(\min(k, n)) + O(n)$).
  - Bộ nhớ phụ: $O(n)$ (lưu danh sách `good`, `skipped`, danh sách đã sắp xếp và danh sách chuỗi trả về).