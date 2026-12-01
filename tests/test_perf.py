"""Performance and multiline line/col accuracy tests for DFA scanner."""
import time
import pytest
from regex_core import compile_regex
from regex_core.dfa_scanner import calculate_line_col, find_all_matches
from tests.helpers import oracle_findall

def test_find_all_matches_perf_100k_chars():
    chunk = "abc def 12345 xyz\n"
    text = (chunk * (100000 // len(chunk) + 1))[:100000]
    t0 = time.perf_counter()
    matches = find_all_matches(text, compile_regex("[a-z]+"))
    assert (time.perf_counter() - t0) < 3.0 and len(matches) > 0
    assert (matches[0].line, matches[0].col) == (1, 1) and matches[-1].line == text[: matches[-1].start].count("\n") + 1

@pytest.mark.parametrize("pattern", ["[a-z]+", r"\s+", "[^ ]+", r"a\w*"])
def test_multiline_matches_exact_with_oracle(pattern):
    text = "alpha 123 beta\n\ngamma  delta\n123\nepsilon"
    actual = [(m.start, m.end, m.text, m.line, m.col) for m in find_all_matches(text, compile_regex(pattern))]
    expected = [(s, e, t, *calculate_line_col(text, s)) for s, e, t in oracle_findall(pattern, text)]
    assert actual == expected
