"""Integration tests for search, replace, automata export, and CLI."""
import json, os, subprocess, sys
import pytest

from regex_core import compile_regex, compile_to_nfa_only
from regex_core.automata_inspector import export_dfa_table, export_nfa_table, format_table_to_string, save_automaton_txt
from regex_core.dfa_minimizer import minimize_dfa
from regex_core.dfa_scanner import calculate_line_col, find_all_matches, find_next_match
from regex_core.nfa_to_dfa import nfa_to_dfa
from regex_core.text_replacer import preview_replacement, replace_all, replace_single
from tests.helpers import matches_to_tuples, oracle_findall

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAU_BUOI3_PATH = os.path.join(ROOT_DIR, "data", "mau_buoi3.txt")
CLI_PATH = os.path.join(ROOT_DIR, "regex_core", "cli.py")
WOODCHUCK = "How much wood would a woodchuck chuck if a woodchuck could chuck wood?"

def _run_cli(payload=None, args=()):
    proc = subprocess.run(
        [sys.executable, CLI_PATH, *args],
        input=None if payload is None else json.dumps(payload, ensure_ascii=False),
        text=True, capture_output=True, encoding="utf-8", cwd=ROOT_DIR, check=False,
    )
    assert proc.returncode == 0, f"stderr: {proc.stderr}"
    return proc.stdout if payload is None else json.loads(proc.stdout)

@pytest.mark.parametrize("pattern,text", [
    (r"wo\w+", WOODCHUCK), (r"o+", WOODCHUCK), (r"[aeoui]+", WOODCHUCK),
    (r"th\w+", "This and that and those"), (r"\d\d-\d\d-\d\d", "Ngay 15-05-26 va 30-05-26, sai: 1-2-3"),
    (r"a*b", "b ab aaab ccc b"), (r"(a|b)*abb", "abb aabb bababb abba"),
    (r"a|ab", "ab a ab"), (r"[^ ]+", "mot hai  ba\nbon"), (r".+", "dong 1\ndong 2\ndong 3"),
])
def test_buoi3_patterns_match_oracle(pattern, text):
    assert matches_to_tuples(find_all_matches(text, compile_regex(pattern, minimize=True))) == oracle_findall(pattern, text)

@pytest.mark.parametrize("pattern,expected_items,exact", [
    (r"@[\w.-]+", ["@gmail.com", "@yahoo.com", "@ctu-it.edu.vn"], False),
    (r"\d\d-\d\d-\d\d", ["15-05-26", "30-05-26", "01-01-25"], True),
])
def test_mau_buoi3_patterns(pattern, expected_items, exact):
    text = open(MAU_BUOI3_PATH, encoding="utf-8").read()
    actual = matches_to_tuples(find_all_matches(text, compile_regex(pattern, minimize=True)))
    found = [m[2] for m in actual]
    assert actual == oracle_findall(pattern, text) and (found == expected_items if exact else all(i in found for i in expected_items))

def test_scanner_replace_and_preview():
    assert [m.text for m in find_all_matches("ab", compile_regex("a|ab"))] == ["ab"]
    assert matches_to_tuples(find_all_matches("baba", compile_regex("a*"))) == [(1, 2, "a"), (3, 4, "a")]
    dfa_dot = compile_regex("a.b")
    assert find_all_matches("a\nb", dfa_dot) == [] and [m.text for m in find_all_matches("axb a\nb a-b", dfa_dot)] == ["axb", "a-b"]
    text = "Tiếng Việt\nabc def\nabc"
    ms = find_all_matches(text, compile_regex("abc"))
    assert [(m.line, m.col) for m in ms] == [(2, 1), (3, 1)] and calculate_line_col(text, ms[0].start) == (2, 1)
    assert find_next_match(ms, -1) == ms[0] and find_next_match(ms, ms[0].start) == ms[1] and find_next_match(ms, ms[1].start) == ms[0] and find_next_match([], 0) is None
    vms = find_all_matches(WOODCHUCK, compile_regex(r"[aeoui]+"))
    out, cnt = replace_all(WOODCHUCK, vms, "-")
    assert cnt == len(vms) and out == "H-w m-ch w-d w-ld - w-dch-ck ch-ck -f - w-dch-ck c-ld ch-ck w-d?"
    assert replace_single(WOODCHUCK, vms[0], "*").startswith("H*w much wood")
    assert replace_all("ab cd ab", find_all_matches("ab cd ab", compile_regex("ab")), r"\1") == (r"\1 cd \1", 2)
    previews = preview_replacement(find_all_matches("This and that and those", compile_regex(r"th\w+")), "WORD")
    assert [(p["original"], p["replacement"]) for p in previews] == [("that", "WORD"), ("those", "WORD")]

def test_automata_inspector_and_save_txt(tmp_path):
    nfa = compile_to_nfa_only("(a|b)*abb")
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    assert len(min_dfa.states) == 4
    nfa_s, dfa_s, min_s = format_table_to_string(export_nfa_table(nfa)), format_table_to_string(export_dfa_table(dfa)), format_table_to_string(export_dfa_table(min_dfa))
    assert all(k in nfa_s for k in ("State", "->", "*")) and "Subset" in dfa_s and "State" in min_s
    out_file = tmp_path / "dfa_buoi2.txt"
    save_automaton_txt(min_dfa, str(out_file), sample_input="aabb")
    lines = out_file.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "aabb" and str(min_dfa.start_state) in lines[1].split() and len(lines) >= 4

def test_cli_json_and_demo():
    res = _run_cli({"cmd": "search", "pattern": r"wo\w+", "text": WOODCHUCK})
    assert res["ok"] and res["count"] == 5 and [m["text"] for m in res["matches"]] == ["wood", "would", "woodchuck", "woodchuck", "wood"]
    assert _run_cli({"cmd": "replace_one", "pattern": "wood", "text": "wood and wood", "replacement": "gỗ", "index": 1}) == {"ok": True, "text": "wood and gỗ", "count": 1}
    assert _run_cli({"cmd": "replace_all", "pattern": "wood", "text": "wood and wood", "replacement": "gỗ"}) == {"ok": True, "text": "gỗ and gỗ", "count": 2}
    auto = _run_cli({"cmd": "automata", "pattern": "(a|b)*abb"})
    assert auto["ok"] and auto["stats"]["min_dfa_states"] == 4 <= auto["stats"]["dfa_states"] and all("State" in auto[k] for k in ("nfa_table", "dfa_table", "min_dfa_table"))
    assert _run_cli({"cmd": "search", "pattern": "*abc", "text": "abc"})["ok"] is False and _run_cli({"cmd": "unknown"})["ok"] is False
    for text, exp in [("", (0, 0)), ("Xin chào thế giới", (1, 4)), ("Dòng 1 có bốn từ\nDòng 2\n  Dòng   3  ", (3, 9))]:
        assert _run_cli({"cmd": "stats", "text": text}) == {"ok": True, "lines": exp[0], "words": exp[1], "chars": len(text)}
    demo_out = _run_cli(args=("--demo", "o+", "wood"))
    assert "Số kết quả khớp: 1" in demo_out and "'oo'" in demo_out
