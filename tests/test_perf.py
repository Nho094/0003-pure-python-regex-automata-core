"""Kiem thu hieu nang va tinh chinh xac line/col cua bo quet DFA."""

import time

from regex_core import compile_regex
from regex_core.dfa_scanner import calculate_line_col, find_all_matches
from tests.helpers import oracle_findall


def test_find_all_matches_perf_100k_chars():
    """Quet mau [a-z]+ tren van ban 100000 ky tu phai hoan thanh duoi 3 giay."""
    chunk = "abc def 12345 xyz\n"
    text = (chunk * (100000 // len(chunk) + 1))[:100000]
    assert len(text) == 100000

    dfa = compile_regex("[a-z]+")
    start_time = time.perf_counter()
    matches = find_all_matches(text, dfa)
    elapsed = time.perf_counter() - start_time

    assert elapsed < 3.0, f"Thoi gian quet qua cham: {elapsed:.3f}s"
    assert len(matches) > 0
    assert matches[0].line == 1 and matches[0].col == 1
    assert matches[-1].line == text[: matches[-1].start].count("\n") + 1


def test_multiline_matches_exact_with_oracle():
    """Xac minh (start, end, text, line, col) tren van ban ngan nhieu dong trung khop dap an vet can."""
    text = "alpha 123 beta\n\ngamma  delta\n123\nepsilon"
    patterns = [
        "[a-z]+",
        r"\s+",
        "[^ ]+",
        r"a\w*",
    ]

    for pattern in patterns:
        dfa = compile_regex(pattern)
        actual = find_all_matches(text, dfa)
        oracle = oracle_findall(pattern, text)

        expected = []
        for start, end, matched_text in oracle:
            line, col = calculate_line_col(text, start)
            expected.append((start, end, matched_text, line, col))

        actual_tuples = [
            (m.start, m.end, m.text, m.line, m.col) for m in actual
        ]
        assert actual_tuples == expected, f"Sai lech voi mau {pattern!r}"
