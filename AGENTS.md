# AGENTS.md — Quy tắc dự án regex-editor (đồ án Tin học lý thuyết, chủ đề 10)

## 1. Bối cảnh
Ứng dụng soạn thảo văn bản tìm kiếm bằng biểu thức chính quy. Mục tiêu môn học: **tự cài đặt** chuỗi thuật toán Regex -> Thompson NFA-ε -> DFA (Subset Construction) -> DFA tối tiểu -> quét văn bản. Đây là đồ án học phần, giảng viên có thể bắt sinh viên viết lại, nên code phải **đơn giản, dễ đọc, dễ giải thích**, bám phong cách code thực hành của nhóm.

Nếu có thư mục `reference/code_TH/` thì đó là code thực hành Buổi 1–4 của nhóm (chỉ đọc, không sửa). Hãy đọc `Buoi2/11_B2308362.py` (class DFA, NFA, đọc bảng chuyển từ file txt) và `Buoi4/11_B2308362.py` (dùng ký hiệu `ε`) để bắt chước phong cách.

## 2. Cấu trúc thư mục (gốc dự án = thư mục chứa file này)
```
regex_core/            # LÕI PYTHON — nơi chứa toàn bộ lý thuyết
  __init__.py          # compile_regex(pattern, minimize=True) -> DFA
  regex_parser.py
  thompson_nfa.py
  nfa_to_dfa.py        # chứa class DFA
  dfa_minimizer.py
  dfa_scanner.py
  text_replacer.py
  automata_inspector.py
  cli.py               # cầu nối JSON cho ứng dụng Rust
tests/test_*.py        # pytest
pytest.ini             # [pytest] pythonpath = .  và testpaths = tests
data/mau_buoi3.txt     # văn bản mẫu lấy từ Buổi 3
app/                   # ỨNG DỤNG RUST (Cargo.toml CHỈ đặt trong app/)
docs/                  # tài liệu giải thích
.gitignore             # target/, __pycache__/, .pytest_cache/
```
**Tuyệt đối không đặt `Cargo.toml` ở thư mục gốc** (agent sẽ bỏ qua pytest nếu có).

## 3. Ràng buộc cứng
1. Trong `regex_core/` **cấm `import re`** và cấm thư viện bên thứ ba. Chỉ dùng thư viện chuẩn (`sys`, `json`, `argparse`...). `re` chỉ được dùng trong `tests/` làm đáp án đối chiếu.
2. Python 3.10+. Không dùng `dataclass` nâng cao, metaclass, decorator phức tạp, đệ quy sâu.
3. Chỉ tạo/sửa file thuộc danh sách `outputs` của task đang làm. Không ghi ra ngoài thư mục dự án.
4. Không sửa file của giai đoạn trước trừ khi đang sửa lỗi cho test fail; khi sửa phải giữ nguyên tên hàm/class đã nêu ở mục 5.
5. Trước khi báo xong phải chạy `python -m pytest -q` và test phải pass.

## 4. Phong cách code (để sinh viên giải thích được)
- Class `NFA`, `DFA` theo mẫu Buổi 2: thuộc tính `states, alphabet, transition_function, start_state, accept_states`; phương thức `go_to_initial_state`, `transition_to_state_with_input`, `in_accept_state` (**dùng `self.accept_states`, không dùng biến toàn cục**), `run_with_input_list`.
- NFA: `transition_function[(state, symbol)] = set()` các trạng thái đích. Bước chuyển rỗng dùng ký hiệu `EPS = "ε"`.
- DFA: `transition_function[(state, symbol)] = state_đích`. **DFA không có trạng thái bẫy**: thiếu bước chuyển nghĩa là từ chối (như Buổi 2).
- Trạng thái là số nguyên 0,1,2,... (DFA đặt số theo thứ tự phát hiện, kèm từ điển ghi tập NFA tương ứng để in ra).
- Dùng vòng `for`/`while` rõ ràng, mỗi hàm ≤ 30 dòng, tên biến dễ hiểu. Hạn chế lambda và comprehension lồng nhau.
- Mỗi hàm chính có comment tiếng Việt **không dấu** ghi rõ thuộc định lý nào (ví dụ `# Dinh ly 3 (chuong 3): Thompson RE -> NFA-epsilon`, `# Dinh ly 1: Subset Construction`, `# Chuong 4: toi tieu hoa DFA`). Tài liệu `.md` thì viết tiếng Việt có dấu.
- Lỗi đầu vào ném `RegexError(ValueError)` với thông báo tiếng Việt, mô tả vị trí lỗi.

## 4b. Cú pháp regex được hỗ trợ
Ký tự thường; `.` (mọi ký tự trừ `\n`); `|`; `*` `+` `?`; nhóm `( )`; lớp `[abc]`, `[a-z0-9]`, `[^abc]`; viết tắt `\d` (0-9), `\w` (a-z A-Z 0-9 `_`), `\s` (dấu cách, `\t`, `\n`, `\r`); `\` thoát ký tự đặc biệt (`\.` `\*` `\(` `\[` `\\` `\|` `\+` `\?`). Trong `[...]` cho phép `\d \w \s` và `-` ở cuối là ký tự thường (ví dụ `[\w.-]`).
**Không hỗ trợ** backreference, lookahead, `^ $`, `{m,n}`, nhóm bắt — vì chúng không thuộc ngôn ngữ chính quy (ghi rõ trong tài liệu).
Độ ưu tiên: `* + ?` > nối > `|`. Regex rỗng hoặc toán tử đứng sai chỗ (`*a`, `a||b`, ngoặc lệch) -> `RegexError`.

## 4c. Bảng chữ cái và ký hiệu OTHER
- Σ = tập các ký tự xuất hiện tường minh trong pattern (kể cả sau khi khai triển `\d \w \s` và `[a-z]`) **cộng** ký tự `\n` (luôn có) **cộng** ký hiệu đặc biệt `OTHER = "<OTHER>"` đại diện cho mọi ký tự còn lại.
- `.` và `[^...]` được khai triển thành hợp (`|`) các ký hiệu thích hợp trong Σ, gồm cả `OTHER` (riêng `.` không gồm `\n`).
- Khi quét văn bản, ký tự không thuộc Σ được ánh xạ sang `OTHER` trước khi tra bảng chuyển.

## 5. Tên hàm/class bắt buộc (các giai đoạn và test dựa vào đây)
- `regex_parser.py`: `class RegexError(ValueError)`; `tokenize(pattern) -> list` (mỗi token là tuple `(loai, gia_tri)`, loai thuộc `SYMBOL, OP, LPAREN, RPAREN`; lớp ký tự đã khai triển thành hợp các SYMBOL); `them_noi_ngam_dinh(tokens) -> list` (chèn toán tử nối `("OP","CONCAT")`); `to_postfix(tokens) -> list` (Shunting-Yard); `get_alphabet(tokens) -> set`; `parse(pattern) -> (postfix, alphabet)`.
- `thompson_nfa.py`: `EPS`; `class NFA`; `build_symbol_nfa`, `build_union`, `build_concat`, `build_star`, `build_plus`, `build_optional`; `compile_to_nfa(postfix, alphabet) -> NFA` (NFA có đúng một trạng thái bắt đầu và một trạng thái kết thúc).
- `nfa_to_dfa.py`: `class DFA`; `epsilon_closure(nfa, states) -> frozenset`; `move(nfa, states, symbol) -> set`; `nfa_to_dfa(nfa) -> DFA`.
- `dfa_minimizer.py`: `remove_unreachable_states(dfa)`; `remove_dead_states(dfa)` (bỏ trạng thái không dẫn tới trạng thái chấp nhận); `minimize_dfa(dfa) -> DFA` (phân hoạch {F, Q\F} rồi tách lặp; trạng thái thiếu bước chuyển coi như dẫn tới trạng thái chết); `get_reduction_stats(old, new) -> tuple`.
- `__init__.py`: `compile_regex(pattern, minimize=True) -> DFA`; thêm `compile_to_nfa_only(pattern) -> NFA`.
- `dfa_scanner.py`: `class MatchResult` (`start, end, text, line, col`; `end` loại trừ); `map_symbol(dfa, ch) -> str`; `longest_match_at(dfa, text, i) -> int` (độ dài khớp dài nhất, -1 nếu không khớp); `find_all_matches(text, dfa) -> list[MatchResult]`; `calculate_line_col(text, index) -> tuple`; `find_next_match(matches, current_pos) -> MatchResult | None` (quay vòng về đầu nếu hết).
- `text_replacer.py`: `replace_single(text, match, replacement) -> str`; `replace_all(text, matches, replacement) -> tuple[str, int]` (thay từ cuối lên đầu để không lệch chỉ số); `preview_replacement(matches, replacement) -> list`. Chuỗi thay thế là văn bản thuần (không hỗ trợ `\1`).
- `automata_inspector.py`: `export_nfa_table(nfa) -> list[dict]`; `export_dfa_table(dfa) -> tuple[list, list]`; `format_table_to_string(table_data) -> str`; `save_automaton_txt(automaton, path)` ghi đúng định dạng file Buổi 2 (dòng 1 chuỗi mẫu hoặc để trống, dòng 2 `bắt_đầu kết_thúc`, dòng 3 bảng chữ cái, các dòng sau `s ký_tự s_mới`).

## 6. Ngữ nghĩa khớp
- **Khớp dài nhất, từ trái sang phải (leftmost-longest)**: tại mỗi vị trí `i` chạy DFA từ trạng thái đầu, ghi nhận lần cuối đứng ở trạng thái chấp nhận; sau khi khớp tại `[i, j)` thì tìm tiếp từ `j`.
- **Bỏ qua khớp rỗng** (ví dụ `a*` không trả về chuỗi rỗng).
- `start`, `end` tính theo **chỉ số ký tự Unicode (code point)** của chuỗi Python; `line`, `col` đếm từ 1; `\n` là ký tự thuộc dòng đang xét.

## 7. Giao thức `regex_core/cli.py` (cầu nối với ứng dụng Rust)
Chạy `python regex_core/cli.py`: đọc **một** JSON UTF-8 từ stdin, ghi **một** JSON UTF-8 ra stdout rồi kết thúc (mã thoát 0 kể cả khi `ok=false`). Ép UTF-8 bằng `sys.stdin.reconfigure(encoding="utf-8")` và `sys.stdout.reconfigure(encoding="utf-8")`. Dùng `ensure_ascii=False`.
Yêu cầu: `{"cmd": "search|replace_one|replace_all|automata", "pattern": "...", "text": "...", "replacement": "...", "index": 0, "minimize": true}`
- `search` -> `{"ok":true,"count":N,"matches":[{"start":0,"end":3,"text":"abc","line":1,"col":1}]}`
- `replace_one` (thay kết quả khớp thứ `index`, đếm từ 0) và `replace_all` -> `{"ok":true,"text":"văn bản mới","count":N}`
- `automata` -> `{"ok":true,"nfa_table":"...","dfa_table":"...","min_dfa_table":"...","stats":{"nfa_states":a,"dfa_states":b,"min_dfa_states":c}}` (ba bảng là chuỗi văn bản nhiều dòng đã căn cột)
- Lỗi -> `{"ok":false,"error":"thông báo tiếng Việt"}`
Thêm chế độ gõ tay: `python regex_core/cli.py --demo "<pattern>" "<text>"` in danh sách kết quả khớp và số trạng thái NFA/DFA/DFA tối tiểu ra màn hình.

## 8. Kiểm thử (pytest, được dùng `re` làm đáp án)
- `tests/helpers.py` có `oracle_findall(pattern, text)`: đáp án vét cạn leftmost-longest (với mỗi vị trí `i`, thử mọi `j` từ cuối về `i+1`, lấy `j` lớn nhất mà `re.fullmatch(pattern, text[i:j])` đúng). **Không** so trực tiếp với `re.findall` vì `re` ưu tiên nhánh đầu (ví dụ `a|ab`), còn DFA lấy khớp dài nhất.
- Bộ ca kiểm thử lấy từ Buổi 3: `wo\w+` và `o+` trên câu woodchuck; `[aeoui]+`; `th\w+` trên câu "This and that and those"; `@[\w.-]+` trên các email trong `data/mau_buoi3.txt`; `\d\d-\d\d-\d\d`; `a*b`; `(a|b)*abb`; `a|ab`; `[^ ]+`; `.` và `\n`.
- Kiểm tra: NFA, DFA, DFA tối tiểu chấp nhận/từ chối giống nhau trên mọi chuỗi độ dài ≤ 6 trên {a,b}; DFA tối tiểu có số trạng thái ≤ DFA; **`(a|b)*abb` có đúng 4 trạng thái sau tối tiểu**; regex sai cú pháp ném `RegexError`; `cli.py` chạy bằng `subprocess` trả JSON đúng.

## 9. Ứng dụng Rust (`app/`)
- `app/Cargo.toml`, `app/src/main.rs`, `bridge.rs`, `editor.rs`, `automata_window.rs`. Crate: `eframe` (egui), `serde`, `serde_json`, `rfd`. Rust **không cài thuật toán automata nào**, chỉ gọi Python qua `bridge.rs`.
- `bridge.rs`: chạy `python regex_core/cli.py` bằng `std::process::Command`, ghi JSON vào stdin, đọc stdout. Chọn lệnh Python theo thứ tự: biến môi trường `REGEX_PYTHON`, rồi `python3`, rồi `python`. Thư mục chạy cli lấy từ biến `REGEX_CORE_DIR` hoặc thư mục cha của `app/`. Lỗi spawn/JSON phải hiện thông báo trên thanh trạng thái, không panic.
- Chức năng: vùng soạn thảo nhiều dòng; ô nhập regex; ô nhập chuỗi thay thế; nút Tìm (tô nền vàng mọi kết quả khớp bằng `TextEdit::layouter` + `LayoutJob`, kết quả đang chọn tô cam); Find Next; Replace; Replace All; Mở/Lưu `.txt` (UTF-8, qua `rfd`); thanh trạng thái "N kết quả, dòng L cột C"; cửa sổ phụ "Xem bảng Automata" hiện 3 bảng NFA / DFA / DFA tối tiểu và `stats`; chỉ số trong JSON là chỉ số ký tự nên Rust đổi bằng `chars()`, không dùng chỉ số byte.
- Cờ `--selftest`: không mở cửa sổ, gọi bridge với `{"cmd":"search","pattern":"o+","text":"wood"}`, kiểm tra `count == 1`, in `SELFTEST OK` và thoát 0, ngược lại in lý do và thoát 1.
- Gợi ý môi trường: `export CARGO_TARGET_DIR=$HOME/.cache/cargo-target/regex-editor` để thư mục `target/` nằm ngoài dự án.

## 10. Tài liệu (`docs/`, `README.md`)
Viết tiếng Việt có dấu, ngắn gọn, đúng sự thật với code hiện có (không bịa tính năng). `docs/GIAI_THICH.md` ghi mỗi file/hàm tương ứng định lý nào, một ví dụ chạy tay `(a|b)*abb` từ regex đến DFA tối tiểu và danh sách câu hỏi giảng viên có thể hỏi kèm trả lời.
