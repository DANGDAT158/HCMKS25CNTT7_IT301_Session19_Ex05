# PHÂN TÍCH VÀ THIẾT KẾ: HỢP NHẤT NHẬT KÝ GIAO DỊCH VÉ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_logs(log_a, log_b)` | Hai list, mỗi phần tử là tuple `(thời điểm, mã giao dịch, loại, mã vé)`. Hai list đã tăng dần theo thời điểm. | `(merged, dropped)`: list nhật ký mới và số bản ghi bị bỏ trùng. | Trùng mã: chỉ giữ lần xuất hiện đầu tiên; cùng thời điểm khác mã: giữ cả hai, A trước B; một hoặc hai list rỗng: vẫn trả kết quả hợp lệ; dữ liệu đầu vào không bị sửa. |
| `valid_tickets(log)` | List tuple giao dịch đã hợp nhất, theo thứ tự thời gian. | `(active, warnings)`: list mã vé còn hiệu lực theo thứ tự bán và list cảnh báo. | Bán lại vé đang hiệu lực, hủy vé chưa bán hoặc loại giao dịch lạ: không thay đổi danh sách vé hiệu lực và thêm cảnh báo tương ứng. |
| `report(log_a, log_b)` | Hai list nhật ký A và B. | List chuỗi gồm dòng tổng kết và từng cảnh báo. | Hai list rỗng trả về `["Giao dịch: 0 | Bỏ trùng: 0 | Vé còn hiệu lực: 0"]`. Giao dịch bất thường vẫn được tính trong số giao dịch đã hợp nhất và được ghi cảnh báo. |

**Lưu ý:** Mỗi tuple có cấu trúc `(time, transaction_id, action, ticket_id)`. `time` có định dạng `HH:MM:SS`.

## 2. Giải thuật `merge_logs`, cách bỏ trùng và lưu đồ

### 2.1. Ý tưởng

Hai nhật ký đã được sắp xếp tăng dần theo thời điểm. Vì vậy, không cần nối hai list rồi sắp xếp lại. Ta dùng hai chỉ số để trộn trực tiếp:

- `i`: vị trí hiện tại trong `log_a`.
- `j`: vị trí hiện tại trong `log_b`.
- `merged`: danh sách kết quả.
- `seen`: set lưu các mã giao dịch đã gặp.
- `dropped`: số bản ghi trùng bị bỏ.

### 2.2. Các bước thực hiện

- **B1:** Khởi tạo `i = 0`, `j = 0`, `merged = []`, `seen = set()` và `dropped = 0`.
- **B2:** Khi cả hai list còn phần tử, so sánh thời điểm của `log_a[i]` và `log_b[j]`.
- **B3:** Nếu thời điểm A nhỏ hơn hoặc bằng thời điểm B thì lấy bản ghi A; ngược lại lấy bản ghi B. Dùng `<=` để khi cùng thời điểm, A luôn được lấy trước.
- **B4:** Lấy mã giao dịch từ bản ghi vừa chọn. Nếu mã đã nằm trong `seen`, bỏ bản ghi và tăng `dropped`. Nếu chưa có, thêm bản ghi vào `merged` và thêm mã vào `seen`.
- **B5:** Tăng chỉ số của list vừa lấy bản ghi.
- **B6:** Khi một list hết, duyệt toàn bộ phần còn lại của list kia. Mỗi bản ghi còn lại vẫn phải kiểm tra `seen`.
- **B7:** Trả về `(merged, dropped)`.

### 2.3. Vì sao dùng `set`, không chỉ so sánh bản ghi liền trước?

Không thể chỉ so sánh mã giao dịch hiện tại với mã của bản ghi đứng ngay trước. Ví dụ, thứ tự mã có thể là `G01, G02, G03, G01`. Lần xuất hiện thứ hai của `G01` không đứng cạnh lần đầu, nên so sánh với bản ghi liền trước sẽ không phát hiện trùng.

`set` lưu tất cả mã đã gặp. Phép kiểm tra `transaction_id in seen` có độ phức tạp trung bình O(1), nên phù hợp với dữ liệu lớn.

### 2.4. Lưu đồ

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["Khởi tạo i, j, merged, seen, dropped"]
    B --> C{"Cả A và B còn bản ghi?"}
    C -->|Có| D{"Thời điểm A <= thời điểm B?"}
    D -->|Có| E["Lấy bản ghi A; tăng i"]
    D -->|Không| F["Lấy bản ghi B; tăng j"]
    E --> G{"Mã đã có trong seen?"}
    F --> G
    G -->|Có| H["Bỏ bản ghi; dropped tăng 1"]
    G -->|Không| I["Thêm bản ghi vào merged và mã vào seen"]
    H --> C
    I --> C
    C -->|Không| J["Duyệt phần còn lại của A hoặc B"]
    J --> K["Kiểm tra trùng bằng seen"]
    K --> L["Trả merged và dropped"]
    L --> M([Kết thúc])
```

## 3. Chạy tay `merge_logs`

Dữ liệu:

```python
log_a = [
    ("07:00:05", "G01", "bán", "V101"),
    ("07:00:09", "G02", "bán", "V102"),
    ("07:02:00", "G04", "hủy", "V101"),
    ("07:05:30", "G06", "hủy", "V109")
]

log_b = [
    ("07:00:05", "G01", "bán", "V101"),
    ("07:00:09", "G03", "bán", "V103"),
    ("07:02:00", "G04", "hủy", "V101"),
    ("07:03:10", "G05", "bán", "V102"),
    ("07:07:00", "G07", "đổi", "V103")
]
```

| i | j | Bản ghi lấy | Giữ / bỏ | Lý do |
|---:|---:|---|---|---|
| 0 | 0 | G01 từ A | Giữ | Chưa xuất hiện |
| 1 | 0 | G01 từ B | Bỏ | G01 đã có trong `seen` |
| 1 | 1 | G02 từ A | Giữ | 07:00:09 bằng thời điểm G03, ưu tiên A |
| 2 | 1 | G03 từ B | Giữ | Mã khác G02 |
| 2 | 2 | G04 từ A | Giữ | Thời điểm bằng nhau, ưu tiên A |
| 3 | 2 | G04 từ B | Bỏ | G04 đã có trong `seen` |
| 3 | 3 | G05 từ B | Giữ | 07:03:10 sớm hơn 07:05:30 |
| 3 | 4 | G06 từ A | Giữ | 07:05:30 sớm hơn 07:07:00 |
| 4 | 4 | G07 từ B | Giữ | Phần còn lại của B |

Kết quả:

```python
merged_ids = ["G01", "G02", "G03", "G04", "G05", "G06", "G07"]
dropped = 2
```

Có 9 bản ghi đầu vào, bỏ 2 bản trùng, còn 7 bản ghi.

## 4. Bộ dữ liệu thử

Các kết quả mong đợi dưới đây được xác định bằng cách chạy tay theo quy tắc đề bài. Cột kết quả chạy thật được dùng để ghi kết quả sau khi chạy chương trình trên máy.

| STT | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| 1 | Hai nhật ký A, B trong kịch bản chính | G01, G02, G03, G04, G05, G06, G07; bỏ 2; còn 2 vé V102, V103 | Chưa chạy trên máy người nộp |
| 2 | A có G02 lúc 07:00:09; B có G03 cùng thời điểm | Giữ G02 trước G03; bỏ 0 | Chưa chạy trên máy người nộp |
| 3 | A rỗng; B có G01, G02 | Giữ G01, G02; bỏ 0 | Chưa chạy trên máy người nộp |
| 4 | A và B đều rỗng | `([], 0)`; báo cáo có 0 giao dịch, 0 trùng, 0 vé hiệu lực | Chưa chạy trên máy người nộp |
| 5 | Bán V101, bán lại V101, hủy V109 chưa bán, giao dịch đổi | V101 còn hiệu lực; có 3 cảnh báo | Chưa chạy trên máy người nộp |
| 6 | A có G01, G02; B có G03 rồi G01 ở thời điểm muộn hơn | Giữ G01, G03, G02 theo thời điểm; bỏ 1 | Chưa chạy trên máy người nộp |

### Chi tiết trường hợp 5

```python
log = [
    ("07:00:00", "G01", "bán", "V101"),
    ("07:01:00", "G02", "bán", "V101"),
    ("07:02:00", "G03", "hủy", "V109"),
    ("07:03:00", "G04", "đổi", "V103")
]
```

Kết quả mong đợi:

```python
active = ["V101"]

warnings = [
    "07:01:00 G02: vé V101 đã bán",
    "07:02:00 G03: hủy vé V109 chưa bán",
    "07:03:00 G04: loại giao dịch lạ đổi"
]
```

### Chi tiết trường hợp 6

```python
A = [
    ("07:00:00", "G01", "bán", "V101"),
    ("07:02:00", "G02", "bán", "V102")
]

B = [
    ("07:01:00", "G03", "bán", "V103"),
    ("07:03:00", "G01", "bán", "V101")
]
```

Kết quả mong đợi:

```python
merged_ids = ["G01", "G03", "G02"]
dropped = 1
```

G01 ở bản ghi cuối của B vẫn bị phát hiện trùng dù không đứng cạnh lần xuất hiện đầu tiên.

## 5. Độ phức tạp

### 5.1. `merge_logs`

Gọi:

- `n`: số bản ghi trong `log_a`.
- `m`: số bản ghi trong `log_b`.

Mỗi bản ghi được lấy và kiểm tra đúng một lần. Tra cứu trong set có độ phức tạp trung bình O(1).

Do đó:

**Độ phức tạp thời gian:**

\[
T(n,m) = O(n+m)
\]

**Độ phức tạp bộ nhớ:**

`merged` và `seen` có thể chứa tối đa n + m phần tử. Các biến chỉ số chỉ dùng O(1).

\[
S(n,m) = O(n+m)
\]

Đây là bộ nhớ phụ nếu tính cả cấu trúc kết quả và set. Nếu chỉ tính biến phụ ngoài kết quả trả về thì `seen` vẫn cần O(n+m).

### 5.2. So sánh với nối hai list rồi `sorted`

| Tiêu chí | Merge kết hợp set | Nối rồi `sorted` |
|---|---|---|
| Thời gian | O(n + m) trung bình | O((n + m) log(n + m)) trong trường hợp tổng quát |
| Bộ nhớ | O(n + m) | O(n + m) hoặc hơn tùy cách tạo dữ liệu trung gian |
| Tận dụng thứ tự có sẵn | Có | Không khai thác trực tiếp thứ tự của từng list |
| Bỏ trùng | Kiểm tra ngay khi trộn | Cần thêm bước xử lý trùng |
| Phù hợp dữ liệu lớn | Phù hợp | Tốn thời gian hơn trong trường hợp tổng quát |

Với khoảng 48.000 bản ghi mỗi máy chủ, thuật toán Merge duyệt tổng cộng khoảng 96.000 bản ghi. Đây là lý do giải pháp phù hợp hơn việc sắp xếp lại toàn bộ dữ liệu.

### 5.3. `valid_tickets`

Chọn `dict` để lưu vé đang hiệu lực:

- Key: mã vé.
- Value: `True`.
- Khi bán hợp lệ: thêm mã vé vào dict.
- Khi hủy hợp lệ: xóa mã vé khỏi dict.
- Khi kết thúc: `list(active.keys())` lấy mã vé theo thứ tự thêm vào.

Mỗi giao dịch thực hiện số thao tác tra cứu, thêm hoặc xóa trung bình O(1).

Với `n` giao dịch:

\[
T(n) = O(n)
\]

Gọi `k` là số vé hiệu lực tối đa cùng lúc:

\[
S(n) = O(k)
\]

Nếu dùng list và kiểm tra `ticket_id in active`, mỗi lần tìm kiếm có thể mất O(k). Khi có nhiều giao dịch, tổng thời gian có thể tăng lên O(nk), trường hợp xấu có thể là O(n²). Vì vậy, dict là lựa chọn phù hợp hơn.

## 6. Kết luận

Giải pháp sử dụng kỹ thuật Merge để hợp nhất hai nhật ký đã được sắp xếp, kết hợp set để loại bỏ giao dịch trùng và dict để quản lý vé còn hiệu lực.

Chương trình bảo đảm thứ tự thời gian, ưu tiên máy chủ A khi cùng thời điểm, xử lý được nhật ký rỗng và các giao dịch bất thường. Đồng thời, hai nhật ký đầu vào không bị thay đổi.

Độ phức tạp trung bình của `merge_logs` và `valid_tickets` lần lượt là O(n + m) và O(n), phù hợp với dữ liệu giao dịch lớn.
