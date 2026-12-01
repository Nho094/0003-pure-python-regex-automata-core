"""Bo kiem thu loi automata (regex_parser, thompson_nfa, nfa_to_dfa, dfa_minimizer)."""

import ast
from itertools import product
from pathlib import Path
import re

import pytest

from regex_core import (
    DFA,
    NFA,
    RegexError,
    compile_regex,
    compile_to_nfa_only,
)
from regex_core.dfa_minimizer import (
    get_reduction_stats,
    minimize_dfa,
    remove_dead_states,
    remove_unreachable_states,
)
from regex_core.nfa_to_dfa import epsilon_closure, move, nfa_to_dfa
from regex_core.regex_parser import (
    OTHER,
    get_alphabet,
    parse,
    them_noi_ngam_dinh,
    to_postfix,
    tokenize,
)
from regex_core.thompson_nfa import EPS, compile_to_nfa


def _all_strings(chars, max_len):
    """Sinh tat ca chuoi co do dai tu 0 den max_len tren bang chu cai chars."""
    result = [""]
    for length in range(1, max_len + 1):
        for tup in product(chars, repeat=length):
            result.append("".join(tup))
    return result


AB_STRINGS_LE_6 = _all_strings(["a", "b"], 6)


def test_no_re_import_in_regex_core():
    """Dam bao khong co file nao trong regex_core/ su dung module re."""
    core_dir = Path(__file__).resolve().parent.parent / "regex_core"
    py_files = sorted(core_dir.glob("*.py"))
    assert py_files, "Khong tim thay file Python nao trong regex_core/"

    for py_file in py_files:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name != "re" and not alias.name.startswith("re."), (
                        f"Phat hien 'import {alias.name}' trong {py_file.name}"
                    )
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                assert module != "re" and not module.startswith("re."), (
                    f"Phat hien 'from {module} import ...' trong {py_file.name}"
                )


def test_abb_minimized_dfa_has_exact_4_states():
    """Bieu thuc (a|b)*abb phai co dung 4 trang thai sau khi toi tieu hoa DFA."""
    pattern = "(a|b)*abb"
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)

    assert len(min_dfa.states) == 4
    assert len(min_dfa.states) <= len(dfa.states)
    assert compile_regex(pattern, minimize=True).states == min_dfa.states

    old_n, new_n, reduced = get_reduction_stats(dfa, min_dfa)
    assert old_n == len(dfa.states)
    assert new_n == 4
    assert reduced == old_n - 4


@pytest.mark.parametrize(
    "pattern",
    [
        "a",
        "ab",
        "a|b",
        "a|ab",
        "a*",
        "a+",
        "a?",
        "a*b",
        "(a|b)*abb",
        "(a|b)+a?",
        "(ab|ba)*",
        "(a|b)*a(a|b)",
        "a(b|a)*b",
        "((a|b)(a|b))*",
    ],
)
def test_equivalence_on_all_ab_strings_up_to_len_6(pattern):
    """NFA-epsilon, DFA va DFA toi tieu chap nhan/tu choi giong nhau va khop re.fullmatch."""
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)

    assert len(nfa.accept_states) == 1
    assert len(min_dfa.states) <= len(dfa.states)

    compiled_re = re.compile(pattern)
    for text in AB_STRINGS_LE_6:
        expected = compiled_re.fullmatch(text) is not None
        nfa_res = nfa.run_with_input_list(text)
        dfa_res = dfa.run_with_input_list(text)
        min_res = min_dfa.run_with_input_list(text)

        assert nfa_res == expected, f"NFA sai voi pattern={pattern!r}, text={text!r}"
        assert dfa_res == expected, f"DFA sai voi pattern={pattern!r}, text={text!r}"
        assert min_res == expected, f"MinDFA sai voi pattern={pattern!r}, text={text!r}"


@pytest.mark.parametrize(
    "pattern, samples",
    [
        (
            "[abc]+",
            ["", "a", "b", "c", "abc", "cba", "d", "abx", "\n"],
        ),
        (
            "[a-z0-9]+",
            ["", "a", "z", "0", "9", "abc123", "A", "a_b", "a-b", " "],
        ),
        (
            "[^abc]+",
            ["", "a", "b", "c", "d", "xyz", "123", " ", "\n", "da", "xy@!"],
        ),
        (
            r"\d\d-\d\d-\d\d",
            ["12-34-56", "00-99-01", "1-23-45", "ab-cd-ef", "12-34-567", ""],
        ),
        (
            r"wo\w+",
            ["wood", "woodchuck", "wo_1", "wo", "w", "wo!", "wo\n"],
        ),
        (
            r"a\sb",
            ["a b", "a\tb", "a\nb", "a\rb", "ab", "a  b", "axb"],
        ),
        (
            r"@[\w.-]+",
            ["@abc", "@a.b-c_1", "@", "@a b", "a@b", "@gmail.com"],
        ),
        (
            r"a\.b\*c\+",
            ["a.b*c+", "axb*c+", "a.bc+", "a.bbbc+"],
        ),
        (
            "a.b",
            ["axb", "a b", "a1b", "a@b", "a\nb", "ab", "axxb"],
        ),
        (
            ".+",
            ["", "a", "hello 123!", "tieng viet", "\n", "a\nb"],
        ),
        (
            "[^ ]+",
            ["", " ", "abc", "a b", "hello\tworld", "x\ny"],
        ),
    ],
)
def test_char_classes_escapes_dot_and_other(pattern, samples):
    """Kiem tra lop ky tu, ky tu thoat, dau cham va ky hieu OTHER tren NFA/DFA/MinDFA."""
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)

    assert OTHER in dfa.alphabet
    assert "\n" in dfa.alphabet
    assert len(min_dfa.states) <= len(dfa.states)

    compiled_re = re.compile(pattern)
    for text in samples:
        expected = compiled_re.fullmatch(text) is not None
        assert nfa.run_with_input_list(text) == expected, f"NFA: {pattern!r} vs {text!r}"
        assert dfa.run_with_input_list(text) == expected, f"DFA: {pattern!r} vs {text!r}"
        assert min_dfa.run_with_input_list(text) == expected, f"MinDFA: {pattern!r} vs {text!r}"


@pytest.mark.parametrize(
    "bad_pattern",
    [
        "",
        "*a",
        "+a",
        "?a",
        "|a",
        "a|",
        "a||b",
        "(a",
        "a)",
        "((a|b)",
        "()",
        "a**",
        "a++",
        "a*+",
        "[abc",
        "[]",
        "[^]",
        "[z-a]",
        "abc\\",
        "[a\\]",
    ],
)
def test_invalid_regex_raises_regex_error(bad_pattern):
    """Regex sai cu phap phai nem RegexError."""
    with pytest.raises(RegexError):
        parse(bad_pattern)


def test_parser_pipeline_functions():
    """Kiem tra tung buoc tokenize -> them_noi_ngam_dinh -> to_postfix -> get_alphabet."""
    tokens = tokenize("ab|c*")
    with_concat = them_noi_ngam_dinh(tokens)
    assert ("OP", "CONCAT") in with_concat

    postfix = to_postfix(with_concat)
    alphabet = get_alphabet(tokens)
    assert {"a", "b", "c", "\n", OTHER}.issubset(alphabet)

    nfa = compile_to_nfa(postfix, alphabet)
    assert isinstance(nfa, NFA)
    assert nfa.run_with_input_list("ab") is True
    assert nfa.run_with_input_list("") is True
    assert nfa.run_with_input_list("ccc") is True
    assert nfa.run_with_input_list("ac") is False


def test_nfa_to_dfa_helpers_and_minimizer_cleanup():
    """Kiem tra epsilon_closure, move, remove_unreachable_states, remove_dead_states."""
    nfa = compile_to_nfa_only("a*b")
    start_closure = epsilon_closure(nfa, {nfa.start_state})
    assert nfa.start_state in start_closure
    moved_b = move(nfa, start_closure, "b")
    assert len(moved_b) >= 1

    # Tao DFA thu cong co trang thai khong toi duoc (3) va trang thai chet (2)
    raw_dfa = DFA(
        states={0, 1, 2, 3},
        alphabet={"a", "b"},
        transition_function={
            (0, "a"): 1,
            (0, "b"): 2,
            (2, "a"): 2,
            (2, "b"): 2,
            (3, "a"): 1,
        },
        start_state=0,
        accept_states={1},
    )
    reachable_dfa = remove_unreachable_states(raw_dfa)
    assert 3 not in reachable_dfa.states
    assert reachable_dfa.states == {0, 1, 2}

    alive_dfa = remove_dead_states(reachable_dfa)
    assert 2 not in alive_dfa.states
    assert alive_dfa.states == {0, 1}
    assert alive_dfa.run_with_input_list("a") is True
    assert alive_dfa.run_with_input_list("b") is False

    min_dfa = minimize_dfa(raw_dfa)
    assert len(min_dfa.states) == 2
    assert min_dfa.run_with_input_list("a") is True
    assert min_dfa.run_with_input_list("b") is False
