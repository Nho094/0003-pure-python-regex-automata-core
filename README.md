# Pure-Python Regex Automata Core

Dự án cài đặt lõi biên dịch và tìm kiếm biểu thức chính quy (Regular Expression) hoàn toàn bằng **Python thuần** theo lý thuyết Automata hữu hạn:

```text
Regex -> Postfix (Shunting-Yard) -> NFA-ε (Thompson) -> DFA (Subset Construction) -> DFA tối tiểu
```

Dự án gồm ba thành phần chính:
- **Thư viện lõi Python (`regex_core/`)**: phân tích cú pháp regex, xây dựng NFA-ε, chuyển đổi DFA, tối tiểu hóa DFA, quét văn bản, thay thế văn bản và xuất bảng chuyển trạng thái.
- **Giao diện dòng lệnh (`regex_core/cli.py`)**: hỗ trợ giao thức JSON qua `stdin`/`stdout` và chế độ `--demo`.
- **Ứng dụng desktop Rust (`app/`)**: trình soạn thảo văn bản đồ họa viết bằng `eframe`/`egui`, gọi trực tiếp lõi Python qua cầu nối JSON (`app/src/bridge.rs`).

---

## 1. Yêu cầu hệ thống & Cài đặt môi trường

### Phần mềm cần thiết
- **Python 3** (khuyến nghị Python 3.8 trở lên): dùng để chạy thư viện lõi `regex_core` và `cli.py`. Thư viện lõi chỉ dùng thư viện chuẩn của Python, không cần cài gói ngoài.
- **pytest**: dùng để chạy bộ kiểm thử đơn vị và kiểm thử hiệu năng.
- **Rust & Cargo** (edition 2021): dùng để biên dịch và chạy ứng dụng desktop trong thư mục `app/`.

### Kiểm tra môi trường
```bash
python3 --version
python3 -m pytest --version
rustc --version
cargo --version
```

Nếu chưa cài `pytest`, có thể cài đặt bằng `pip`:
```bash
pip install pytest
```

> **Lưu ý trên Linux (ứng dụng desktop):** Ứng dụng Rust tự động tìm phông chữ hệ thống hỗ trợ tiếng Việt (`Noto Sans`, `Liberation Sans`, `DejaVu Sans` hoặc qua `fc-match`). Đảm bảo máy có cài sẵn một trong các bộ phông này để hiển thị dấu tiếng Việt đầy đủ.

---

## 2. Cú pháp Regex & Sử dụng thư viện lõi Python (`regex_core`)

### 2.1. Cú pháp biểu thức chính quy được hỗ trợ

| Nhóm | Cú pháp | Ý nghĩa |
| :--- | :--- | :--- |
| Ký tự thường | `a`, `1`, `@`, ... | Khớp chính xác ký tự đó |
| Ghép nối | `ab` | Khớp `a` theo sau bởi `b` (nối ngầm định) |
| Hợp (lựa chọn) | `a\|b` | Khớp `a` hoặc `b` |
| Nhóm | `(ab)+` | Nhóm biểu thức con để áp dụng toán tử |
| Toán tử lặp | `*`, `+`, `?` | Lặp 0+ lần (`*`), 1+ lần (`+`), 0 hoặc 1 lần (`?`) |
| Dấu chấm | `.` | Khớp mọi ký tự ngoại trừ ký tự xuống dòng `\n` |
| Lớp ký tự | `[abc]`, `[a-z0-9]` | Khớp một ký tự nằm trong tập hoặc khoảng |
| Lớp phủ định | `[^0-9]`, `[^ ]` | Khớp một ký tự không nằm trong tập |
| Ký tự thoát | `\d`, `\w`, `\s` | Chữ số (`0-9`), ký tự từ (`a-zA-Z0-9_`), khoảng trắng (` `, `\t`, `\n`, `\r`) |
| Ký tự điều khiển & thoát | `\n`, `\t`, `\r`, `\.`, `\*`, `\\` | Xuống dòng, tab, carriage return, hoặc thoát ký tự đặc biệt |

- **Độ ưu tiên toán tử** (từ cao đến thấp): `*`, `+`, `?` > ghép nối ngầm định > `|`.
- **Ngữ nghĩa quét**: khớp trái-nhất dài-nhất (*leftmost-longest*) và bỏ qua kết quả khớp rỗng.
- **Thay thế văn bản**: thay thế bằng chuỗi văn bản thuần (không hỗ trợ backreference như `\1`).

### 2.2. Sử dụng trực tiếp qua Python API

#### Biên dịch biểu thức chính quy (`regex_core`)
```python
from regex_core import RegexError, compile_regex, compile_to_nfa_only

try:
    # Biên dịch sang DFA tối tiểu (mặc định minimize=True)
    min_dfa = compile_regex(r"(a|b)*abb", minimize=True)

    # Biên dịch sang DFA chưa tối tiểu hóa
    dfa = compile_regex(r"(a|b)*abb", minimize=False)

    # Chỉ biên dịch sang NFA-epsilon (thuật toán Thompson)
    nfa = compile_to_nfa_only(r"(a|b)*abb")
except RegexError as exc:
    print(f"Lỗi cú pháp regex: {exc}")
```

#### Quét văn bản (`regex_core.dfa_scanner`)
```python
from regex_core import compile_regex
from regex_core.dfa_scanner import (
    calculate_line_col,
    find_all_matches,
    find_next_match,
    longest_match_at,
)

text = "Lien he: student@ctu-it.edu.vn ngay 15-05-26 va 30-05-26"
dfa = compile_regex(r"\d\d-\d\d-\d\d")

# Tìm tất cả kết quả khớp -> list[MatchResult(start, end, text, line, col)]
matches = find_all_matches(text, dfa)
for m in matches:
    print(m.to_dict())

# Tìm kết quả khớp tiếp theo sau vị trí con trỏ (quay vòng về đầu nếu hết)
next_m = find_next_match(matches, current_pos=36)

# Kiểm tra độ dài khớp dài nhất tại một vị trí cụ thể (-1 nếu không khớp)
length = longest_match_at(dfa, text, 36)

# Tính (line, col) đếm từ 1 theo chỉ số ký tự Unicode
line, col = calculate_line_col(text, 36)
```

#### Thay thế văn bản (`regex_core.text_replacer`)
```python
from regex_core import compile_regex
from regex_core.dfa_scanner import find_all_matches
from regex_core.text_replacer import (
    preview_replacement,
    replace_all,
    replace_single,
)

text = "wood good food"
dfa = compile_regex(r"o+")
matches = find_all_matches(text, dfa)

# Xem trước các thay đổi
previews = preview_replacement(matches, "a")

# Thay thế một kết quả khớp cụ thể
one_replaced = replace_single(text, matches[0], "a")  # "wad good food"

# Thay thế toàn bộ (thực hiện từ cuối lên đầu để bảo toàn chỉ số)
all_replaced, count = replace_all(text, matches, "a")  # ("wad gad fad", 3)
```

#### Xuất và xem bảng chuyển trạng thái Automata (`regex_core.automata_inspector`)
```python
from regex_core import compile_to_nfa_only
from regex_core.automata_inspector import (
    export_dfa_table,
    export_nfa_table,
    format_table_to_string,
    save_automaton_txt,
)
from regex_core.dfa_minimizer import minimize_dfa
from regex_core.nfa_to_dfa import nfa_to_dfa

nfa = compile_to_nfa_only(r"a(b|c)*")
dfa = nfa_to_dfa(nfa)
min_dfa = minimize_dfa(dfa)

print("=== NFA-ε ===")
print(format_table_to_string(export_nfa_table(nfa)))

print("=== DFA ===")
print(format_table_to_string(export_dfa_table(dfa)))

print("=== DFA tối tiểu ===")
print(format_table_to_string(export_dfa_table(min_dfa)))

# Ghi automata ra tệp .txt theo định dạng thực hành Buổi 2
save_automaton_txt(min_dfa, "automaton_out.txt", sample_input="abbc")
```

---

## 3. Sử dụng giao diện dòng lệnh (`regex_core/cli.py`)

`regex_core/cli.py` hỗ trợ hai chế độ: **chế độ JSON** (đọc một đối tượng JSON UTF-8 từ `stdin`, ghi một đối tượng JSON UTF-8 ra `stdout`) và **chế độ minh họa (`--demo`)**.

### 3.1. Chế độ JSON (`stdin` -> `stdout`)

#### Tìm kiếm (`search`)
```bash
echo '{"cmd": "search", "pattern": "o+", "text": "wood good", "minimize": true}' | python3 regex_core/cli.py
```
Kết quả mẫu:
```json
{"ok": true, "count": 2, "matches": [{"start": 1, "end": 3, "text": "oo", "line": 1, "col": 2}, {"start": 6, "end": 8, "text": "oo", "line": 1, "col": 7}]}
```

#### Thay thế một kết quả (`replace_one`)
Tham số `index` là chỉ số kết quả khớp (đếm từ `0`):
```bash
echo '{"cmd": "replace_one", "pattern": "o+", "text": "wood good", "replacement": "a", "index": 0, "minimize": true}' | python3 regex_core/cli.py
```
Kết quả mẫu:
```json
{"ok": true, "text": "wad good", "count": 1}
```

#### Thay thế tất cả (`replace_all`)
```bash
echo '{"cmd": "replace_all", "pattern": "o+", "text": "wood good", "replacement": "a", "minimize": true}' | python3 regex_core/cli.py
```
Kết quả mẫu:
```json
{"ok": true, "text": "wad gad", "count": 2}
```

#### Xuất bảng Automata (`automata`)
```bash
echo '{"cmd": "automata", "pattern": "(a|b)*abb"}' | python3 regex_core/cli.py
```
Trả về JSON gồm `nfa_table`, `dfa_table`, `min_dfa_table` (chuỗi bảng đã căn cột) và `stats` (`nfa_states`, `dfa_states`, `min_dfa_states`).

#### Thống kê văn bản (`stats`)
```bash
echo '{"cmd": "stats", "text": "hello world\nfoo bar baz"}' | python3 regex_core/cli.py
```
Kết quả mẫu:
```json
{"ok": true, "lines": 2, "words": 5, "chars": 23}
```

> Khi có lỗi (cú pháp regex không hợp lệ, JSON sai, lệnh không tồn tại, `index` ngoài phạm vi...), `cli.py` trả về `{"ok": false, "error": "<thông báo lỗi>"}`.

### 3.2. Chế độ demo (`--demo`) với `data/mau_buoi3.txt`

Cú pháp chung:
```bash
python3 regex_core/cli.py --demo "<pattern>" "<text>"
```

Ví dụ chạy trực tiếp với dữ liệu mẫu `data/mau_buoi3.txt`:
```bash
# Tìm tất cả địa chỉ email trong data/mau_buoi3.txt
python3 regex_core/cli.py --demo '[\w.-]+@[\w.-]+' "$(cat data/mau_buoi3.txt)"

# Tìm tất cả ngày định dạng dd-mm-yy
python3 regex_core/cli.py --demo '\d\d-\d\d-\d\d' "$(cat data/mau_buoi3.txt)"

# Tìm chuỗi ký tự 'o' lặp lại
python3 regex_core/cli.py --demo 'o+' "$(cat data/mau_buoi3.txt)"
```
Chế độ `--demo` sẽ in ra `Pattern`, `Văn bản`, số trạng thái (`NFA`, `DFA`, `DFA tối tiểu`) và danh sách chi tiết từng kết quả khớp kèm vị trí `start..end`, `dòng`, `cột`.

---

## 4. Ứng dụng desktop Rust (`app/`)

Ứng dụng desktop nằm trong thư mục `app/` (tên gói `regex-editor`), sử dụng `eframe`/`egui` và `rfd`. Mọi thao tác regex đều gọi lõi Python thông qua `app/src/bridge.rs`.

### 4.1. Biên dịch và chạy ứng dụng

Từ thư mục gốc dự án:
```bash
# Biên dịch bản debug
cargo build --manifest-path app/Cargo.toml

# Chạy ứng dụng đồ họa
cargo run --manifest-path app/Cargo.toml
```

Hoặc di chuyển vào thư mục `app/`:
```bash
cd app
cargo build --release
cargo run --release
```

#### Biến môi trường tùy chọn
- `REGEX_PYTHON`: chỉ định đường dẫn hoặc lệnh trình thông dịch Python (mặc định ứng dụng thử lần lượt `python3`, sau đó `python`).
- `REGEX_CORE_DIR`: chỉ định thư mục gốc chứa `regex_core/cli.py` (mặc định tự động dò từ thư mục hiện tại, thư mục cha hoặc `CARGO_MANIFEST_DIR`).

### 4.2. Chế độ tự kiểm tra (`--selftest`)

Để kiểm tra kết nối giữa ứng dụng Rust (`bridge.rs`) và lõi Python (`regex_core/cli.py`) mà không mở cửa sổ đồ họa:
```bash
cargo run --manifest-path app/Cargo.toml -- --selftest
```
Chế độ này tự động kiểm thử các lệnh `search`, `stats` và `replace_all`. Nếu thành công, chương trình in `SELFTEST OK` và thoát với mã `0`.

### 4.3. Hướng dẫn sử dụng các chức năng chính

- **Quản lý tệp**:
  - **Tệp mới**: xóa nội dung hiện tại để soạn văn bản mới.
  - **Mở tệp (.txt)**: mở tệp văn bản mã hóa UTF-8 (có thể mở thử `data/mau_buoi3.txt` hoặc `data/van_ban.txt`).
  - **Lưu tệp (.txt)**: lưu vào tệp hiện tại (hoặc mở hộp thoại lưu nếu là tệp mới).
  - **Lưu thành...**: lưu văn bản ra một tệp `.txt` mới (tên gợi ý mặc định `van_ban.txt`).
  - Khi văn bản có thay đổi chưa lưu (`(chưa lưu)` trên thanh trạng thái), thao tác tạo tệp mới, mở tệp khác hoặc đóng ứng dụng sẽ hiện hộp thoại **Cảnh báo chưa lưu** với 3 lựa chọn: `Lưu và tiếp tục`, `Không lưu`, `Hủy`.
- **Tìm kiếm & Find Next**:
  - Nhập biểu thức vào ô **Regex:** rồi nhấn **Tìm** (hoặc nhấn `Enter` trong ô Regex).
  - Tùy chọn **Tối tiểu hóa DFA** (mặc định bật) cho phép chuyển đổi giữa DFA tối tiểu và DFA chưa tối tiểu hóa.
  - Nhấn **Find Next** (hoặc `F3`) để duyệt lần lượt qua từng kết quả khớp (tự động quay vòng về kết quả đầu tiên khi hết danh sách), đồng thời cuộn và bôi chọn kết quả trong vùng soạn thảo.
- **Danh sách kết quả tìm kiếm**:
  - Khung bên phải liệt kê tổng số kết quả kèm bảng gồm 4 cột: `#`, `Dòng`, `Cột`, `Nội dung khớp`.
  - Nhấp vào bất kỳ dòng nào trong bảng để nhảy ngay tới và bôi chọn kết quả tương ứng trong văn bản.
- **Thay thế**:
  - Nhập chuỗi thay thế (văn bản thuần) vào ô **Thay thế:**.
  - Nhấn **Replace** để thay thế kết quả đang được chọn, hoặc **Replace All** để thay thế toàn bộ kết quả khớp trong văn bản.
- **Mẫu regex có sẵn (`Mẫu regex...`)**:
  - Chọn nhanh các mẫu phổ biến:
    - `Email`: `[\w.-]+@[\w.-]+`
    - `Số`: `\d+`
    - `Ngày dd-mm-yy`: `\d\d-\d\d-\d\d`
    - `Từ viết hoa đầu`: `[A-Z][a-z]*`
    - `Từ dài 5 ký tự`: `\w\w\w\w\w`
- **Cửa sổ bảng Automata**:
  - Nhấn **Xem bảng Automata** để mở cửa sổ phụ hiển thị thống kê số trạng thái (`NFA`, `DFA`, `DFA tối tiểu`) và 3 tab chuyển đổi **NFA-ε**, **DFA**, **DFA tối tiểu**. Nội dung bảng hỗ trợ cuộn hai chiều và bôi đen để sao chép.
- **Thanh trạng thái**:
  - Hiển thị tên tệp hiện tại, tổng số kết quả khớp và vị trí `dòng`/`cột`, thống kê văn bản (`dòng`, `từ`, `ký tự`), cùng thông báo trạng thái hoặc lỗi.

### 4.4. Phím tắt

| Phím tắt | Chức năng |
| :--- | :--- |
| `Ctrl+O` | Mở tệp `.txt` |
| `Ctrl+S` | Lưu tệp `.txt` |
| `Ctrl+F` | Đưa con trỏ vào ô nhập `Regex:` |
| `Enter` (trong ô `Regex:`) | Thực hiện tìm kiếm |
| `F3` | Chuyển sang kết quả khớp tiếp theo (`Find Next`) |

---

## 5. Chạy bộ kiểm thử đơn vị và kiểm thử hiệu năng

Dự án đã cấu hình sẵn `pytest.ini` (`pythonpath = .`, `testpaths = tests`).

### Chạy toàn bộ bộ kiểm thử
```bash
python3 -m pytest -v
```

### Chạy từng nhóm kiểm thử riêng biệt
```bash
# Kiểm thử lõi parser, NFA-epsilon, NFA->DFA và tối tiểu hóa DFA
python3 -m pytest tests/test_core.py -v

# Kiểm thử bộ quét DFA, thay thế văn bản, xuất bảng automata và CLI
python3 -m pytest tests/test_search.py -v

# Kiểm thử hiệu năng (quét [a-z]+ trên 100.000 ký tự < 3 giây) và độ chính xác dòng/cột đa dòng
python3 -m pytest tests/test_perf.py -v
```

### Kiểm thử tích hợp cầu nối Rust ↔ Python
```bash
cargo run --manifest-path app/Cargo.toml -- --selftest
```
