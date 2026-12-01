"""Bo kiem thu tich hop cho tim kiem, thay the, xuat bang automata va CLI."""

import json
import os
import subprocess
import sys

import pytest

from regex_core import compile_regex, compile_to_nfa_only
from regex_core.automata_inspector import (
    export_dfa_table,
    export_nfa_table,
    format_table_to_string,
    save_automaton_txt,
)
from regex_core.dfa_minimizer import minimize_dfa
from regex_core.dfa_scanner import (
    calculate_line_col,
    find_all_matches,
    find_next_match,
)
from regex_core.nfa_to_dfa import nfa_to_dfa
from regex_core.text_replacer import (
    preview_replacement,
    replace_all,
    replace_single,
)
from tests.helpers import matches_to_tuples, oracle_findall

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAU_BUOI3_PATH = os.path.join(ROOT_DIR, "data", "mau_buoi3.txt")
CLI_PATH = os.path.join(ROOT_DIR, "regex_core", "cli.py")

WOODCHUCK = (
    "How much wood would a woodchuck chuck if a woodchuck could chuck wood?"
)


def _load_mau_buoi3():
    with open(MAU_BUOI3_PATH, "r", encoding="utf-8") as handle:
        return handle.read()


def _run_cli_json(payload):
    raw_in = json.dumps(payload, ensure_ascii=False)
    proc = subprocess.run(
        [sys.executable, CLI_PATH],
        input=raw_in,
        text=True,
        capture_output=True,
        encoding="utf-8",
        cwd=ROOT_DIR,
        check=False,
    )
    assert proc.returncode == 0, f"stderr: {proc.stderr}"
    return json.loads(proc.stdout)


# --- 1. Kiem thu cac mau Buoi 3 va ngu nghia leftmost-longest ---


@pytest.mark.parametrize(
    "pattern,text",
    [
        (r"wo\w+", WOODCHUCK),
        (r"o+", WOODCHUCK),
        (r"[aeoui]+", WOODCHUCK),
        (r"th\w+", "This and that and those"),
        (r"\d\d-\d\d-\d\d", "Ngay 15-05-26 va 30-05-26, sai: 1-2-3"),
        (r"a*b", "b ab aaab ccc b"),
        (r"(a|b)*abb", "abb aabb bababb abba"),
        (r"a|ab", "ab a ab"),
        (r"[^ ]+", "mot hai  ba\nbon"),
        (r".+", "dong 1\ndong 2\ndong 3"),
    ],
)
def test_buoi3_patterns_match_oracle(pattern, text):
    dfa = compile_regex(pattern, minimize=True)
    actual = matches_to_tuples(find_all_matches(text, dfa))
    expected = oracle_findall(pattern, text)
    assert actual == expected


def test_email_domain_on_mau_buoi3():
    text = _load_mau_buoi3()
    pattern = r"@[\w.-]+"
    dfa = compile_regex(pattern, minimize=True)
    actual = matches_to_tuples(find_all_matches(text, dfa))
    expected = oracle_findall(pattern, text)
    assert actual == expected
    domains = [m[2] for m in actual]
    assert "@gmail.com" in domains
    assert "@yahoo.com" in domains
    assert "@ctu-it.edu.vn" in domains


def test_dates_on_mau_buoi3():
    text = _load_mau_buoi3()
    pattern = r"\d\d-\d\d-\d\d"
    dfa = compile_regex(pattern, minimize=True)
    actual = matches_to_tuples(find_all_matches(text, dfa))
    assert actual == oracle_findall(pattern, text)
    assert [m[2] for m in actual] == ["15-05-26", "30-05-26", "01-01-25"]


def test_leftmost_longest_and_skip_empty():
    # a|ab phai chon 'ab' thay vi 'a'
    dfa_alt = compile_regex("a|ab")
    matches_alt = find_all_matches("ab", dfa_alt)
    assert len(matches_alt) == 1
    assert matches_alt[0].text == "ab"

    # a* bo qua khop rong
    dfa_star = compile_regex("a*")
    matches_star = find_all_matches("baba", dfa_star)
    assert matches_to_tuples(matches_star) == [(1, 2, "a"), (3, 4, "a")]


def test_dot_does_not_match_newline():
    dfa = compile_regex("a.b")
    assert find_all_matches("a\nb", dfa) == []
    matches = find_all_matches("axb a\nb a-b", dfa)
    assert [m.text for m in matches] == ["axb", "a-b"]


def test_line_col_and_find_next_match():
    text = "Tiếng Việt\nabc def\nabc"
    dfa = compile_regex("abc")
    matches = find_all_matches(text, dfa)
    assert len(matches) == 2
    assert (matches[0].line, matches[0].col) == (2, 1)
    assert (matches[1].line, matches[1].col) == (3, 1)
    assert calculate_line_col(text, matches[0].start) == (2, 1)

    # find_next_match quay vong ve dau
    assert find_next_match(matches, -1) == matches[0]
    assert find_next_match(matches, matches[0].start) == matches[1]
    assert find_next_match(matches, matches[1].start) == matches[0]
    assert find_next_match([], 0) is None


# --- 2. Kiem thu thay the van ban ---


def test_replace_single_and_all():
    dfa = compile_regex(r"[aeoui]+")
    matches = find_all_matches(WOODCHUCK, dfa)
    replaced_all, count = replace_all(WOODCHUCK, matches, "-")
    assert count == len(matches)
    assert replaced_all == (
        "H-w m-ch w-d w-ld - w-dch-ck ch-ck -f - w-dch-ck c-ld ch-ck w-d?"
    )

    # Thay 1 ket qua duy nhat
    first_replaced = replace_single(WOODCHUCK, matches[0], "*")
    assert first_replaced.startswith("H*w much wood")

    # Chuoi thay the la van ban thuan (khong khai trien \1)
    dfa_ab = compile_regex("ab")
    m_ab = find_all_matches("ab cd ab", dfa_ab)
    out, n = replace_all("ab cd ab", m_ab, r"\1")
    assert (out, n) == (r"\1 cd \1", 2)


def test_preview_replacement():
    dfa = compile_regex(r"th\w+")
    text = "This and that and those"
    matches = find_all_matches(text, dfa)
    previews = preview_replacement(matches, "WORD")
    assert len(previews) == 2
    assert previews[0]["original"] == "that"
    assert previews[0]["replacement"] == "WORD"
    assert previews[1]["original"] == "those"


# --- 3. Kiem thu xuat bang automata ---


def test_automata_inspector_and_save_txt(tmp_path):
    nfa = compile_to_nfa_only("(a|b)*abb")
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    assert len(min_dfa.states) == 4

    nfa_table = export_nfa_table(nfa)
    dfa_table = export_dfa_table(dfa)
    min_table = export_dfa_table(min_dfa)

    nfa_str = format_table_to_string(nfa_table)
    dfa_str = format_table_to_string(dfa_table)
    min_str = format_table_to_string(min_table)

    assert "State" in nfa_str and "->" in nfa_str and "*" in nfa_str
    assert "State" in dfa_str and "Subset" in dfa_str
    assert "State" in min_str

    out_file = tmp_path / "dfa_buoi2.txt"
    save_automaton_txt(min_dfa, str(out_file), sample_input="aabb")
    lines = out_file.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "aabb"
    assert str(min_dfa.start_state) in lines[1].split()
    assert len(lines) >= 4


# --- 4. Kiem thu CLI qua subprocess ---


def test_cli_search_and_replace_subprocess():
    res_search = _run_cli_json(
        {"cmd": "search", "pattern": r"wo\w+", "text": WOODCHUCK}
    )
    assert res_search["ok"] is True
    assert res_search["count"] == 5
    assert [m["text"] for m in res_search["matches"]] == [
        "wood",
        "would",
        "woodchuck",
        "woodchuck",
        "wood",
    ]

    res_one = _run_cli_json(
        {
            "cmd": "replace_one",
            "pattern": "wood",
            "text": "wood and wood",
            "replacement": "gỗ",
            "index": 1,
        }
    )
    assert res_one == {"ok": True, "text": "wood and gỗ", "count": 1}

    res_all = _run_cli_json(
        {
            "cmd": "replace_all",
            "pattern": "wood",
            "text": "wood and wood",
            "replacement": "gỗ",
        }
    )
    assert res_all == {"ok": True, "text": "gỗ and gỗ", "count": 2}


def test_cli_automata_and_errors_subprocess():
    res_auto = _run_cli_json({"cmd": "automata", "pattern": "(a|b)*abb"})
    assert res_auto["ok"] is True
    assert res_auto["stats"]["min_dfa_states"] == 4
    assert res_auto["stats"]["min_dfa_states"] <= res_auto["stats"]["dfa_states"]
    assert "State" in res_auto["nfa_table"]
    assert "State" in res_auto["dfa_table"]
    assert "State" in res_auto["min_dfa_table"]

    # Loi bieu thuc chinh quy van tra ma thoat 0 va ok=false
    res_err = _run_cli_json({"cmd": "search", "pattern": "*abc", "text": "abc"})
    assert res_err["ok"] is False
    assert isinstance(res_err["error"], str) and len(res_err["error"]) > 0

    # Loi lenh khong hop le
    res_bad_cmd = _run_cli_json({"cmd": "unknown"})
    assert res_bad_cmd["ok"] is False


def test_cli_demo_mode():
    proc = subprocess.run(
        [sys.executable, CLI_PATH, "--demo", "o+", "wood"],
        text=True,
        capture_output=True,
        encoding="utf-8",
        cwd=ROOT_DIR,
        check=False,
    )
    assert proc.returncode == 0
    assert "Số kết quả khớp: 1" in proc.stdout
    assert "'oo'" in proc.stdout


def test_cli_stats_subprocess():
    # Van ban rong
    res_empty = _run_cli_json({"cmd": "stats", "text": ""})
    assert res_empty == {"ok": True, "lines": 0, "words": 0, "chars": 0}

    # Van ban mot dong (co dau tieng Viet)
    single_line = "Xin chào thế giới"
    res_single = _run_cli_json({"cmd": "stats", "text": single_line})
    assert res_single == {
        "ok": True,
        "lines": 1,
        "words": 4,
        "chars": len(single_line),
    }

    # Van ban nhieu dong
    multi_line = "Dòng 1 có bốn từ\nDòng 2\n  Dòng   3  "
    res_multi = _run_cli_json({"cmd": "stats", "text": multi_line})
    assert res_multi == {
        "ok": True,
        "lines": 3,
        "words": 9,
        "chars": len(multi_line),
    }
