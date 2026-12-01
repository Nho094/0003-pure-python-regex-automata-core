# Pure-Python Regex Automata Core

Lõi biên dịch và tìm kiếm biểu thức chính quy bằng **Python thuần** theo lý thuyết Automata hữu hạn, kèm CLI JSON và ứng dụng desktop Rust.

```text
Regex -> Postfix (Shunting-Yard) -> NFA-ε (Thompson) -> DFA (Subset Construction) -> DFA tối tiểu
```

## Cấu trúc thư mục

- `regex_core/` — Thư viện lõi biên dịch regex, quét/thay thế văn bản, xuất bảng automata và giao diện CLI (`cli.py`).
- `app/` — Ứng dụng desktop Rust (`eframe`/`egui`) kết nối lõi Python qua cầu nối JSON (`src/bridge.rs`).
- `tests/` — Bộ kiểm thử đơn vị, tích hợp CLI và kiểm thử hiệu năng (`pytest`).

## Tính năng chính

- **Lõi regex thuần Python**: biên dịch qua Thompson NFA-ε, chuyển đổi DFA và tối tiểu hóa DFA; hỗ trợ `|`, `*`, `+`, `?`, `.`, `[...]`, `[^...]`, `\d`, `\w`, `\s` với ngữ nghĩa khớp trái-nhất dài-nhất.
- **CLI (`regex_core/cli.py`)**: giao tiếp JSON qua `stdin`/`stdout` cho các lệnh `search`, `replace_one`, `replace_all`, `automata`, `stats`, và chế độ minh họa `--demo`.
- **Ứng dụng desktop Rust (`app/`)**: mở/lưu tệp `.txt`, tìm kiếm (Find Next), thay thế đơn/toàn bộ, chọn mẫu regex có sẵn và xem bảng chuyển trạng thái NFA-ε/DFA/DFA tối tiểu.

## Yêu cầu môi trường

- **Python 3.8+** (lõi chỉ dùng thư viện chuẩn, không cần gói ngoài)
- **pytest** (`pip install pytest`)
- **Rust & Cargo** (edition 2021, để chạy ứng dụng GUI)

## Hướng dẫn nhanh

### Chạy CLI
```bash
# Chế độ JSON (stdin -> stdout)
echo '{"cmd": "search", "pattern": "o+", "text": "wood good", "minimize": true}' | python3 regex_core/cli.py

# Chế độ demo
python3 regex_core/cli.py --demo '\d\d-\d\d-\d\d' "Ngay 15-05-26 va 30-05-26"
```

### Chạy ứng dụng GUI (Rust)
```bash
# Mở ứng dụng desktop
cargo run --manifest-path app/Cargo.toml

# Tự kiểm tra cầu nối Rust <-> Python (không mở GUI)
cargo run --manifest-path app/Cargo.toml -- --selftest
```

### Chạy bộ kiểm thử
```bash
python3 -m pytest -v
```
