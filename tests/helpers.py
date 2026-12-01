"""Cac ham ho tro kiem thu (duoc phep dung re lam dap an doi chieu)."""

import re


def oracle_findall(pattern, text):
    """Dap an vet can leftmost-longest bang re.fullmatch, bo qua khop rong.

    Tra ve danh sach cac tuple (start, end, matched_text).
    """
    compiled = re.compile(pattern, re.ASCII)
    results = []
    n = len(text)
    i = 0

    while i < n:
        matched_end = -1
        for j in range(n, i, -1):
            if compiled.fullmatch(text[i:j]) is not None:
                matched_end = j
                break
        if matched_end > i:
            results.append((i, matched_end, text[i:matched_end]))
            i = matched_end
        else:
            i += 1

    return results


def matches_to_tuples(matches):
    """Chuyen danh sach MatchResult thanh list[(start, end, text)] de so sanh."""
    return [(m.start, m.end, m.text) for m in matches]
