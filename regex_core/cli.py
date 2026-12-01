"""Giao dien dong lenh JSON va che do demo cho loi regex_core."""

import argparse
import json
import os
import sys

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from regex_core import compile_regex, compile_to_nfa_only
from regex_core.automata_inspector import (
    export_dfa_table,
    export_nfa_table,
    format_table_to_string,
)
from regex_core.dfa_minimizer import minimize_dfa
from regex_core.dfa_scanner import find_all_matches
from regex_core.nfa_to_dfa import nfa_to_dfa
from regex_core.regex_parser import RegexError
from regex_core.text_replacer import replace_all, replace_single


def _find_matches(req):
    dfa = compile_regex(req.get("pattern", ""), minimize=bool(req.get("minimize", True)))
    text = req.get("text", "")
    return text, find_all_matches(text, dfa)


def _handle_search(req):
    _, matches = _find_matches(req)
    return {"ok": True, "count": len(matches), "matches": [m.to_dict() for m in matches]}


def _handle_replace_one(req):
    index = req.get("index", 0)
    if not isinstance(index, int) or isinstance(index, bool):
        return {"ok": False, "error": "Tham số index phải là số nguyên"}
    text, matches = _find_matches(req)
    if not matches:
        return {"ok": False, "error": "Không có kết quả khớp nào để thay thế"}
    if index < 0 or index >= len(matches):
        return {
            "ok": False,
            "error": f"Chỉ số index={index} nằm ngoài phạm vi (0..{len(matches) - 1})",
        }
    return {"ok": True, "text": replace_single(text, matches[index], req.get("replacement", "")), "count": 1}


def _handle_replace_all(req):
    text, matches = _find_matches(req)
    new_text, count = replace_all(text, matches, req.get("replacement", ""))
    return {"ok": True, "text": new_text, "count": count}


def _handle_automata(req):
    nfa = compile_to_nfa_only(req.get("pattern", ""))
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    return {
        "ok": True,
        "nfa_table": format_table_to_string(export_nfa_table(nfa)),
        "dfa_table": format_table_to_string(export_dfa_table(dfa)),
        "min_dfa_table": format_table_to_string(export_dfa_table(min_dfa)),
        "stats": {
            "nfa_states": len(nfa.states),
            "dfa_states": len(dfa.states),
            "min_dfa_states": len(min_dfa.states),
        },
    }


def _handle_stats(req):
    text = req.get("text", "")
    if not isinstance(text, str):
        return {"ok": False, "error": "Tham số text phải là chuỗi ký tự"}
    return {"ok": True, "lines": len(text.splitlines()), "words": len(text.split()), "chars": len(text)}


_HANDLERS = {
    "search": _handle_search,
    "replace_one": _handle_replace_one,
    "replace_all": _handle_replace_all,
    "automata": _handle_automata,
    "stats": _handle_stats,
}


def process_request(req):
    if not isinstance(req, dict):
        return {"ok": False, "error": "Dữ liệu JSON đầu vào phải là một đối tượng"}
    handler = _HANDLERS.get(req.get("cmd"))
    if handler is None:
        return {"ok": False, "error": f"Lệnh không hợp lệ: {req.get('cmd')!r}"}
    try:
        return handler(req)
    except RegexError as exc:
        return {"ok": False, "error": str(exc)}
    except Exception as exc:
        return {"ok": False, "error": f"Lỗi xử lý: {exc}"}


def run_demo(pattern, text):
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
    print(f"Trạng thái: NFA={len(nfa.states)}, DFA={len(dfa.states)}, DFA tối tiểu={len(min_dfa.states)}")
    print(f"Số kết quả khớp: {len(matches)}")
    for idx, m in enumerate(matches):
        print(f"  [{idx}] {m.text!r} (vị trí {m.start}..{m.end}, dòng {m.line}, cột {m.col})")
    return 0


def _run_json_mode():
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
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Giao diện dòng lệnh JSON và chế độ demo cho regex_core.")
    parser.add_argument("--demo", nargs=2, metavar=("PATTERN", "TEXT"))
    args = parser.parse_args(argv)
    return run_demo(*args.demo) if args.demo is not None else _run_json_mode()


if __name__ == "__main__":
    sys.exit(main())
