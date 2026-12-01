"""Core automata tests (parser, Thompson NFA, subset DFA, Hopcroft minimizer)."""
import ast, re
from itertools import product
from pathlib import Path
import pytest

from regex_core import DFA, NFA, RegexError, compile_regex, compile_to_nfa_only
from regex_core.dfa_minimizer import get_reduction_stats, minimize_dfa, remove_dead_states, remove_unreachable_states
from regex_core.nfa_to_dfa import epsilon_closure, move, nfa_to_dfa
from regex_core.regex_parser import OTHER, get_alphabet, parse, them_noi_ngam_dinh, to_postfix, tokenize
from regex_core.thompson_nfa import compile_to_nfa

AB_STRINGS_LE_6 = [""] + ["".join(t) for k in range(1, 7) for t in product("ab", repeat=k)]

def test_no_re_import_in_regex_core():
    py_files = sorted((Path(__file__).resolve().parent.parent / "regex_core").glob("*.py"))
    assert py_files
    for py_file in py_files:
        for node in ast.walk(ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))):
            if isinstance(node, ast.Import):
                assert all(a.name != "re" and not a.name.startswith("re.") for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod != "re" and not mod.startswith("re.")

def test_abb_minimized_dfa_has_exact_4_states():
    nfa = compile_to_nfa_only("(a|b)*abb")
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    assert len(min_dfa.states) == 4 <= len(dfa.states)
    assert compile_regex("(a|b)*abb", minimize=True).states == min_dfa.states
    assert get_reduction_stats(dfa, min_dfa) == (len(dfa.states), 4, len(dfa.states) - 4)

@pytest.mark.parametrize("pattern", [
    "a", "ab", "a|b", "a|ab", "a*", "a+", "a?", "a*b",
    "(a|b)*abb", "(a|b)+a?", "(ab|ba)*", "(a|b)*a(a|b)", "a(b|a)*b", "((a|b)(a|b))*",
])
def test_equivalence_on_all_ab_strings_up_to_len_6(pattern):
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    assert len(nfa.accept_states) == 1 and len(min_dfa.states) <= len(dfa.states)
    cre = re.compile(pattern)
    for text in AB_STRINGS_LE_6:
        exp = cre.fullmatch(text) is not None
        assert (nfa.run_with_input_list(text), dfa.run_with_input_list(text), min_dfa.run_with_input_list(text)) == (exp, exp, exp)

@pytest.mark.parametrize("pattern,samples", [
    ("[abc]+", ["", "a", "b", "c", "abc", "cba", "d", "abx", "\n"]),
    ("[a-z0-9]+", ["", "a", "z", "0", "9", "abc123", "A", "a_b", "a-b", " "]),
    ("[^abc]+", ["", "a", "b", "c", "d", "xyz", "123", " ", "\n", "da", "xy@!"]),
    (r"\d\d-\d\d-\d\d", ["12-34-56", "00-99-01", "1-23-45", "ab-cd-ef", "12-34-567", ""]),
    (r"wo\w+", ["wood", "woodchuck", "wo_1", "wo", "w", "wo!", "wo\n"]),
    (r"a\sb", ["a b", "a\tb", "a\nb", "a\rb", "ab", "a  b", "axb"]),
    (r"@[\w.-]+", ["@abc", "@a.b-c_1", "@", "@a b", "a@b", "@gmail.com"]),
    (r"a\.b\*c\+", ["a.b*c+", "axb*c+", "a.bc+", "a.bbbc+"]),
    ("a.b", ["axb", "a b", "a1b", "a@b", "a\nb", "ab", "axxb"]),
    (".+", ["", "a", "hello 123!", "tieng viet", "\n", "a\nb"]),
    ("[^ ]+", ["", " ", "abc", "a b", "hello\tworld", "x\ny"]),
])
def test_char_classes_escapes_dot_and_other(pattern, samples):
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    min_dfa = minimize_dfa(dfa)
    assert OTHER in dfa.alphabet and "\n" in dfa.alphabet and len(min_dfa.states) <= len(dfa.states)
    cre = re.compile(pattern)
    for text in samples:
        exp = cre.fullmatch(text) is not None
        assert (nfa.run_with_input_list(text), dfa.run_with_input_list(text), min_dfa.run_with_input_list(text)) == (exp, exp, exp)

@pytest.mark.parametrize("bad", [
    "", "*a", "+a", "?a", "|a", "a|", "a||b", "(a", "a)", "((a|b)",
    "()", "a**", "a++", "a*+", "[abc", "[]", "[^]", "[z-a]", "abc\\", "[a\\]",
])
def test_invalid_regex_raises_regex_error(bad):
    with pytest.raises(RegexError):
        parse(bad)

def test_parser_pipeline_and_minimizer_cleanup():
    tokens = tokenize("ab|c*")
    with_concat = them_noi_ngam_dinh(tokens)
    alphabet = get_alphabet(tokens)
    assert ("OP", "CONCAT") in with_concat and {"a", "b", "c", "\n", OTHER}.issubset(alphabet)
    nfa = compile_to_nfa(to_postfix(with_concat), alphabet)
    assert isinstance(nfa, NFA) and [nfa.run_with_input_list(s) for s in ("ab", "", "ccc", "ac")] == [True, True, True, False]
    nfa2 = compile_to_nfa_only("a*b")
    sc = epsilon_closure(nfa2, {nfa2.start_state})
    assert nfa2.start_state in sc and len(move(nfa2, sc, "b")) >= 1
    raw = DFA({0, 1, 2, 3}, {"a", "b"}, {(0, "a"): 1, (0, "b"): 2, (2, "a"): 2, (2, "b"): 2, (3, "a"): 1}, 0, {1})
    reach = remove_unreachable_states(raw)
    alive = remove_dead_states(reach)
    min_dfa = minimize_dfa(raw)
    assert reach.states == {0, 1, 2} and alive.states == {0, 1} and len(min_dfa.states) == 2
    assert alive.run_with_input_list("a") and not alive.run_with_input_list("b")
    assert min_dfa.run_with_input_list("a") and not min_dfa.run_with_input_list("b")
