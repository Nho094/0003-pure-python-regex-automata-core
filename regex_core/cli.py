"""Giao dien dong lenh JSON va che do demo cho loi regex_core.

Chay:
    python regex_core/cli.py
        Doc mot JSON UTF-8 tu stdin, ghi mot JSON UTF-8 ra stdout.
    python regex_core/cli.py --demo "<pattern>" "<text>"
        In danh sach ket qua khop va so trang thai NFA/DFA/DFA toi tieu.
"""

import argparse
import json
import os
import sys

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from regex_core import compile_regex, compile_to_nfa_only
from regex_core.dfa_minimizer import minimize_dfa
from regex_core.dfa_scanner import find_all_matches
from regex_core.nfa_to_dfa import nfa_to_dfa
from regex_core.regex_parser import RegexError
from regex_core.thompson_nfa import EPS


# Ho tro tuong thich neu text_replacer.py da ton tai
def _replace_single(text, match, replacement):
    """Thay the mot ket qua khop trong van ban."""
    try:
        from regex_core.text_replacer import replace_single

        return replace_single(text, match, replacement)
    except ImportError:
        return text[: match.start] + replacement + text[match.end :]


# Ho tro tuong thich neu text_replacer.py da ton tai
def _replace_all(text, matches, replacement):
    """Thay the tat ca ket qua khop tu cuoi len dau de khong lech chi so."""
    try:
        from regex_core.text_replacer import replace_all

        return replace_all(text, matches, replacement)
    except ImportError:
        result = text
        for match in reversed(matches):
            result = result[: match.start] + replacement + result[match.end :]
        return result, len(matches)


def _format_symbol(sym):
    """Hien thi ky hieu de doc trong bang chuyen."""
    if sym == "\n":
        return "\\n"
    if sym == "\t":
        return "\\t"
    if sym == "\r":
        return "\\r"
    if sym == " ":
        return "' '"
    return str(sym)


def _format_grid(headers, rows):
    """Can cot cho bang van ban nhieu dong."""
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            if len(cell) > widths[idx]:
                widths[idx] = len(cell)
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    lines = [sep]
    header_line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    lines.append(header_line)
    lines.append(sep)
    for row in rows:
        row_line = "| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |"
        lines.append(row_line)
    lines.append(sep)
    return "\n".join(lines)


def _format_nfa_fallback(nfa):
    """Dinh dang bang chuyen NFA thanh chuoi can cot khi chua co automata_inspector."""
    symbols = [EPS] + sorted(nfa.alphabet)
    headers = ["State"] + [_format_symbol(s) for s in symbols]
    rows = []
    for state in sorted(nfa.states):
        prefix = ""
        if state == nfa.start_state:
            prefix += "->"
        if state in nfa.accept_states:
            prefix += "*"
        row = [f"{prefix}q{state}"]
        for sym in symbols:
            targets = sorted(nfa.transition_function.get((state, sym), set()))
            cell = "{" + ",".join(f"q{t}" for t in targets) + "}" if targets else "-"
            row.append(cell)
        rows.append(row)
    return _format_grid(headers, rows)


def _format_dfa_fallback(dfa):
    """Dinh dang bang chuyen DFA thanh chuoi can cot khi chua co automata_inspector."""
    symbols = sorted(dfa.alphabet)
    headers = ["State"] + [_format_symbol(s) for s in symbols]
    rows = []
    for state in sorted(dfa.states):
        prefix = ""
        if state == dfa.start_state:
            prefix += "->"
        if state in dfa.accept_states:
            prefix += "*"
        row = [f"{prefix}q{state}"]
        for sym in symbols:
            target = dfa.transition_function.get((state, sym), None)
            row.append(f"q{target}" if target is not None else "-")
        rows.append(row)
    return _format_grid(headers, rows)


# Xuat bang NFA/DFA/DFA toi tieu (uu tien dung automata_inspector neu co)
def _export_automata_tables(nfa, dfa, min_dfa):
    """Tra ve bo ba chuoi (nfa_table, dfa_table, min_dfa_table)."""
    try:
        from regex_core.automata_inspector import (
            export_dfa_table,
            export_nfa_table,
            format_table_to_string,
        )

        nfa_str = format_table_to_string(export_nfa_table(nfa))
        dfa_str = format_table_to_string(export_dfa_table(dfa))
        min_dfa_str = format_table_to_string(export_dfa_table(min_dfa))
        return nfa_str, dfa_str, min_dfa_str
    except ImportError:
        return (
            _format_nfa_fallback(nfa),
            _format_dfa_fallback(dfa),
            _format_dfa_fallback(min_dfa),
        )


# Xu ly lenh search theo giao thuc JSON muc 7
def _handle_search(req):
    """Tim tat ca ket qua khop trong van ban."""
    pattern = req.get("pattern", "")
    text = req.get("text", "")
    minimize = bool(req.get("minimize", True))
    dfa = compile_regex(pattern, minimize=minimize)
    matches = find_all_matches(text, dfa)
    return {
        "ok": True,
        "count": len(matches),
        "matches": [m.to_dict() for m in matches],
    }


# Xu ly lenh replace_one theo giao thuc JSON muc 7
def _handle_replace_one(req):
    """Thay the ket qua khop thu index (dem tu 0)."""
    pattern = req.get("pattern", "")
    text = req.get("text", "")
    replacement = req.get("replacement", "")
    index = req.get("index", 0)
    minimize = bool(req.get("minimize", True))

    if not isinstance(index, int) or isinstance(index, bool):
        return {"ok": False, "error": "Tham số index phải là số nguyên"}

    dfa = compile_regex(pattern, minimize=minimize)
    matches = find_all_matches(text, dfa)
    if not matches:
        return {"ok": False, "error": "Không có kết quả khớp nào để thay thế"}
    if index < 0 or index >= len(matches):
        return {
            "ok": False,
            "error": f"Chỉ số index={index} nằm ngoài phạm vi (0..{len(matches) - 1})",
        }

    new_text = _replace_single(text, matches[index], replacement)
    return {"ok": True, "text": new_text, "count": 1}


# Xu ly lenh replace_all theo giao thuc JSON muc 7
def _handle_replace_all(req):
    """Thay the toan bo ket qua khop trong van ban."""
    pattern = req.get("pattern", "")
    text = req.get("text", "")
    replacement = req.get("replacement", "")
    minimize = bool(req.get("minimize", True))

    dfa = compile_regex(pattern, minimize=minimize)
    matches = find_all_matches(text, dfa)
    new_text, count = _replace_all(text, matches, replacement)
    return {"ok": True, "text": new_text, "count": count}


# Xu ly lenh automata theo giao thuc JSON muc 7
def _handle_automata(req):
    """Xuat bang chuyen NFA, DFA, DFA toi tieu va thong ke so trang thai."""
    pattern = req.get("pattern", "")
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    nfa_table, dfa_table, min_dfa_table = _export_automata_tables(nfa, dfa, min_dfa)
    return {
        "ok": True,
        "nfa_table": nfa_table,
        "dfa_table": dfa_table,
        "min_dfa_table": min_dfa_table,
        "stats": {
            "nfa_states": len(nfa.states),
            "dfa_states": len(dfa.states),
            "min_dfa_states": len(min_dfa.states),
        },
    }


# Xu ly lenh stats: thong ke so dong, so tu, so ky tu cua van ban
def _handle_stats(req):
    """Thong ke so dong, so tu va so ky tu cua van ban dau vao."""
    text = req.get("text", "")
    if not isinstance(text, str):
        return {"ok": False, "error": "Tham số text phải là chuỗi ký tự"}
    lines = len(text.splitlines())
    words = len(text.split())
    chars = len(text)
    return {
        "ok": True,
        "lines": lines,
        "words": words,
        "chars": chars,
    }


# Dieu phoi yeu cau JSON tu ung dung ngoai
def process_request(req):
    """Xu ly mot doi tuong yeu cau JSON va tra ve tu dien ket qua."""
    if not isinstance(req, dict):
        return {"ok": False, "error": "Dữ liệu JSON đầu vào phải là một đối tượng"}

    cmd = req.get("cmd")
    try:
        if cmd == "search":
            return _handle_search(req)
        if cmd == "replace_one":
            return _handle_replace_one(req)
        if cmd == "replace_all":
            return _handle_replace_all(req)
        if cmd == "automata":
            return _handle_automata(req)
        if cmd == "stats":
            return _handle_stats(req)
        return {"ok": False, "error": f"Lệnh không hợp lệ: {cmd!r}"}
    except RegexError as exc:
        return {"ok": False, "error": str(exc)}
    except Exception as exc:
        return {"ok": False, "error": f"Lỗi xử lý: {exc}"}


# Che do demo dong lenh: python regex_core/cli.py --demo "<pattern>" "<text>"
def run_demo(pattern, text):
    """Chay minh hoa tim kiem va in thong ke so trang thai NFA/DFA/DFA toi tieu."""
    try:
        nfa = compile_to_nfa_only(pattern)
        dfa = nfa_to_dfa(nfa)
        min_dfa = minimize_dfa(dfa)
        matches = find_all_matches(text, min_dfa)
    except RegexError as exc:
        print(f"Lỗi biểu thức chính quy: {exc}")
        return 1

    print(f"Pattern : {pattern}")
    print(f"Văn bản : {text}")
    print(
        f"Trạng thái: NFA={len(nfa.states)}, "
        f"DFA={len(dfa.states)}, DFA tối tiểu={len(min_dfa.states)}"
    )
    print(f"Số kết quả khớp: {len(matches)}")
    for idx, m in enumerate(matches):
        print(
            f"  [{idx}] {m.text!r} (vị trí {m.start}..{m.end}, "
            f"dòng {m.line}, cột {m.col})"
        )
    return 0


def _run_json_mode():
    """Doc mot JSON UTF-8 tu stdin va ghi dung mot JSON UTF-8 ra stdout."""
    raw = sys.stdin.read()
    if not raw.strip():
        response = {"ok": False, "error": "Dữ liệu đầu vào rỗng"}
    else:
        try:
            req = json.loads(raw)
        except json.JSONDecodeError as exc:
            response = {"ok": False, "error": f"JSON không hợp lệ: {exc.msg}"}
        else:
            response = process_request(req)
    print(json.dumps(response, ensure_ascii=False))
    return 0


def main(argv=None):
    """Diem vao chinh cua cli.py."""
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Giao diện dòng lệnh JSON và chế độ demo cho regex_core."
    )
    parser.add_argument(
        "--demo",
        nargs=2,
        metavar=("PATTERN", "TEXT"),
        help="Chạy chế độ minh họa với biểu thức chính quy và văn bản.",
    )
    args = parser.parse_args(argv)

    if args.demo is not None:
        return run_demo(args.demo[0], args.demo[1])
    return _run_json_mode()


if __name__ == "__main__":
    sys.exit(main())
