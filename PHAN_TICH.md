# Phân tích và thiết kế: chọn cách tra mã vận đơn

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `prepare` | `raw_codes`: `list[str]` | `tuple[list[str], int]` gồm `(list mã đã chuẩn hóa, xếp tăng dần, không trùng; số mã bị bỏ)` | `[]` → `([], 0)`. Toàn khoảng trắng/rỗng → `([], len(raw_codes))`. Mã trùng khác hoa/thường hoặc dư khoảng trắng được gộp và cộng vào số mã bị bỏ. Không sửa list vào. |
| `linear_lookup`, `binary_lookup` | `codes`: `list[str]`, `code`: `str` (`binary_lookup` yêu cầu `codes` đã xếp tăng dần) | `tuple[bool, int]` gồm `(True/False, số bước)` | `codes` rỗng → `(False, 0)`. Với `binary_lookup`, số bước không vượt quá `len(codes).bit_length()`. |
| `run_batch` | `raw_codes`: `list[str]`, `queries`: `list[str]`, `method`: `str` | `str`: `"{cách}: {k}/{q} mã có, {s} bước, bỏ {d} mã trùng hoặc rỗng"` | `method` không phân biệt hoa thường (`"Nhị phân"` hợp lệ). Tên lạ → `"Cách tra không hợp lệ: {method}"`, không tra gì. `raw_codes` rỗng → `0/q mã có, 0 bước`. `queries` rỗng → `0/0 mã có, 0 bước`. |

## 2. Thiết kế run_batch và lưu đồ

Các bước thực hiện `run_batch(raw_codes, queries, method)`:
1. Chuẩn hóa tên cách tra `method_norm = method.strip().lower()`. Nếu không thuộc `METHODS = ("tuần tự", "nhị phân", "tập hợp")`, trả về ngay `f"Cách tra không hợp lệ: {method}"`.
2. Gọi `prepare(raw_codes)` **một lần duy nhất** để thu được `(codes, dropped)`. Nếu `method_norm == "tập hợp"`, dựng thêm `code_set = set(codes)` một lần duy nhất.
3. Duyệt từng `query` trong `queries`, chuẩn hóa bằng `normalize(query)`, tra bằng cách đã chọn và cộng dồn `found` (số mã có) và `total_steps` (tổng số bước).
4. Trả về chuỗi báo cáo theo đúng định dạng yêu cầu.

**Vì sao chuẩn bị một lần cho cả lô?**  
Bước chuẩn bị (chuẩn hóa, lọc trùng, sắp xếp hoặc dựng `set`) tốn `O(n log n)` hoặc `O(n)`. Nếu lặp lại trong mỗi lượt tra `q` lần, tổng chi phí sẽ bị nhân lên `q` lần (`O(q · n log n)` hoặc `O(q · n)`), chậm hơn cả tra tuần tự. Chuẩn bị một lần giúp chi phí chuẩn bị được chia sẻ cho toàn bộ `q` lượt tra cứu.

```mermaid
flowchart TD
    A["Bắt đầu run_batch"] --> B["method_norm = method.strip().lower()"]
    B --> C{"method_norm in METHODS?"}
    C -- "Không" --> D["Trả 'Cách tra không hợp lệ: ...'"]
    C -- "Có" --> E["codes, dropped = prepare(raw_codes)"]
    E --> F{"method_norm == 'tập hợp'?"}
    F -- "Có" --> G["code_set = set(codes)"]
    F -- "Không" --> H["Duyệt từng query trong queries"]
    G --> H
    H --> I["code = normalize(query)"]
    I --> J["Tra bằng tuần tự / nhị phân / tập hợp"]
    J --> K["Cộng dồn found và total_steps"]
    K --> H
    H -- "Hết queries" --> L["Trả chuỗi báo cáo"]
```

## 3. Chạy tay số bước bốn lượt kịch bản

List đã chuẩn bị (6 mã): `['GH10021', 'GH10047', 'GH10052', 'GH10088', 'GH10160', 'GH10230']` (chỉ số `0..5`).

| Mã tra | Bước tuần tự | Bước nhị phân |
|---|---|---|
| `GH10021` (có) | 1 (gặp ngay ở chỉ số `0`) | 2 (`mid=2`: `GH10052` > → `mid=0`: `GH10021` ==) |
| `GH10230` (có) | 6 (duyệt hết đến chỉ số `5`) | 3 (`mid=2`: `GH10052` < → `mid=4`: `GH10160` < → `mid=5`: `GH10230` ==) |
| `GH10052` (từ `" gh10052"`, có) | 3 (chỉ số `2`) | 1 (`mid=2`: `GH10052` ==) |
| `GH10100` (không có) | 6 (duyệt hết 6 mã) | 3 (`mid=2`: `GH10052` < → `mid=4`: `GH10160` > → `mid=3`: `GH10088` < → dừng) |
| **Tổng** | **16 bước** (3/4 mã có) | **9 bước** (3/4 mã có) |

## 4. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `prepare(RAW)` (bẫy 1: dữ liệu bẩn) | `(['GH10021', 'GH10047', 'GH10052', 'GH10088', 'GH10160', 'GH10230'], 2)` | `(['GH10021', 'GH10047', 'GH10052', 'GH10088', 'GH10160', 'GH10230'], 2)` |
| `run_batch(RAW, Q, "Nhị phân")` (bẫy 2: hoa thường) | `"nhị phân: 3/4 mã có, 9 bước, bỏ 2 mã trùng hoặc rỗng"` | `"nhị phân: 3/4 mã có, 9 bước, bỏ 2 mã trùng hoặc rỗng"` |
| `run_batch(RAW, Q, "băm")` (bẫy 2: tên lạ) | `"Cách tra không hợp lệ: băm"` | `"Cách tra không hợp lệ: băm"` |
| `run_batch([], ["GH1"], "nhị phân")` (bẫy 3: tệp rỗng) | `"nhị phân: 0/1 mã có, 0 bước, bỏ 0 mã trùng hoặc rỗng"` | `"nhị phân: 0/1 mã có, 0 bước, bỏ 0 mã trùng hoặc rỗng"` |
| `run_batch(RAW, [], "tập hợp")` (bẫy 3: lô tra rỗng) | `"tập hợp: 0/0 mã có, 0 bước, bỏ 2 mã trùng hoặc rỗng"` | `"tập hợp: 0/0 mã có, 0 bước, bỏ 2 mã trùng hoặc rỗng"` |
| 2.000 mã, 300 lượt (bẫy 4: 3 cách khớp nhau) | 3 cách cùng kết quả, số bước nhị phân ≤ `len(codes).bit_length()` | Đạt (`pytest -q` pass) |
| 200.000 mã, 20.000 lượt (bẫy 5: dữ liệu lớn) | `nhị phân` và `tập hợp` mỗi cách xong trong < 2 giây | Đạt (`pytest -q` pass) |

## 5. Độ phức tạp ba cách (gồm chuẩn bị)

Gọi `n` là số mã ban đầu, `q` là số lượt tra cứu (với `run_batch` hiện dùng chung `prepare(raw_codes)` tốn `O(n log n)` thời gian và `O(n)` bộ nhớ phụ). Nếu xét riêng từng thuật toán:

| Cách tra | Chuẩn bị (thời gian) | 1 lượt tra | Tổng `q` lượt | Bộ nhớ phụ |
|---|---|---|---|---|
| Tuần tự | `O(1)` (nếu không cần xếp) | `O(n)` | `O(q · n)` | `O(1)` |
| Nhị phân | `O(n log n)` (sắp xếp) | `O(log n)` | `O(n log n + q log n)` | `O(n)` (bản sao đã xếp) |
| Tập hợp (`set`) | `O(n)` trung bình | `O(1)` trung bình | `O(n + q)` | `O(n)` (bảng băm, thực tế tốn gấp ~4–6 lần `list`) |

## 6. Nghiên cứu: số đo và điểm hòa vốn

Số đo thực tế chạy bằng [nghien_cuu.py](file:///d:/bai%20tap%20po/cau%20truc%20du%20lieu%20va%20giai%20thuat/b21/CNTT7_IT301_Session19_Ex17/nghien_cuu.py) (Python 3.11 trên Windows, trường hợp xấu nhất không tìm thấy mã):

| n | Xếp (ms) | Dựng set (ms) | Tra tuần tự (µs) | Tra nhị phân (µs) | Tra set (µs) | Bộ nhớ List (B) | Bộ nhớ Set (B) | Hòa vốn (lượt) |
|---|---|---|---|---|---|---|---|---|
| 1.000 | 0,1926 | 0,0455 | 8,589 | 0,243 | 0,051 | 8.056 | 32.984 | 24 |
| 10.000 | 1,7792 | 0,8051 | 81,457 | 0,295 | 0,047 | 80.056 | 524.504 | 22 |
| 100.000 | 33,1055 | 11,8845 | 965,040 | 0,333 | 0,047 | 800.056 | 4.194.520 | 35 |

**Kết luận và nguồn:**
- **Chỉ tra 1 lượt (hoặc vài lượt dưới ~20 lượt)**: dùng **tra tuần tự** vì không tốn công chuẩn bị (`xếp` hoặc `dựng set`).
- **Tra từ vài chục đến hàng nghìn lượt, chỉ cần hỏi "có/không"**: dùng **`set`** vì thời gian dựng `set` nhanh hơn `sorted` khoảng 2–4 lần và mỗi lượt tra gần như hằng số (~0,047 µs). Tuy nhiên cần lưu ý `set` tốn bộ nhớ gấp ~4–6,5 lần `list`.
- **Cần tiết kiệm bộ nhớ hoặc cần tra theo khoảng mã / bưu cục gần nhất (như Lesson 04)**: dùng **`list` đã xếp kết hợp tìm kiếm nhị phân (`bisect`)**, vì `set` không duy trì thứ tự nên không tra khoảng được.
- **Nguồn tham khảo**:
  - Tài liệu Python chính thức — module `bisect`: https://docs.python.org/3/library/bisect.html
  - Tài liệu Python chính thức — `timeit`: https://docs.python.org/3/library/timeit.html
  - Python Wiki — TimeComplexity: https://wiki.python.org/moin/TimeComplexity
