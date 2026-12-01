"""Bo quet khop dai nhat tren DFA (leftmost-longest).

Cung cap lop MatchResult va cac ham map_symbol, longest_match_at,
find_all_matches, calculate_line_col, find_next_match.
"""

from regex_core.regex_parser import OTHER


class MatchResult:
    """Luu thong tin mot ket qua khop trong van ban (end loai tru)."""

    def __init__(self, start, end, text, line, col):
        self.start = start
        self.end = end
        self.text = text
        self.line = line
        self.col = col

    def to_dict(self):
        """Chuyen ket qua khop thanh tu dien de xuat JSON."""
        return {
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "line": self.line,
            "col": self.col,
        }

    def __eq__(self, other):
        if not isinstance(other, MatchResult):
            return False
        return (
            self.start == other.start
            and self.end == other.end
            and self.text == other.text
            and self.line == other.line
            and self.col == other.col
        )

    def __repr__(self):
        return (
            f"MatchResult(start={self.start}, end={self.end}, "
            f"text={self.text!r}, line={self.line}, col={self.col})"
        )


# Chuong 2: Anh xa ky tu ngoai bang chu cai sang ky hieu OTHER
def map_symbol(dfa, ch):
    """Anh xa ky tu ch sang ky hieu hop le trong bang chu cai cua DFA."""
    if ch in dfa.alphabet:
        return ch
    if OTHER in dfa.alphabet:
        return OTHER
    return ch


# Chuong 2: Quet khop dai nhat (longest match) bat dau tai vi tri i tren DFA
def longest_match_at(dfa, text, i):
    """Tra ve do dai khop dai nhat tai vi tri i, hoac -1 neu khong khop."""
    if dfa.start_state is None or i < 0 or i > len(text):
        return -1

    dfa.go_to_initial_state()
    last_accept_len = 0 if dfa.in_accept_state() else -1
    pos = i

    while pos < len(text):
        symbol = map_symbol(dfa, text[pos])
        next_state = dfa.transition_function.get((dfa.current_state, symbol), None)
        if next_state is None:
            break
        dfa.current_state = next_state
        pos += 1
        if dfa.in_accept_state():
            last_accept_len = pos - i

    return last_accept_len


# Tien ich tinh dong va cot (dem tu 1, '\\n' thuoc dong dang xet)
def calculate_line_col(text, index):
    """Tinh (line, col) theo chi so ky tu Unicode, dem tu 1."""
    line = 1
    col = 1
    limit = min(max(index, 0), len(text))
    for idx in range(limit):
        if text[idx] == "\n":
            line += 1
            col = 1
        else:
            col += 1
    return (line, col)


# Chuong 2: Tim tat ca ket qua khop theo ngu nghia leftmost-longest (bo qua khop rong)
def find_all_matches(text, dfa):
    """Quet toan bo van ban bang DFA, tinh line/col tang dan trong mot lan duyet."""
    matches = []
    n = len(text)
    i = 0
    line = 1
    col = 1

    while i < n:
        length = longest_match_at(dfa, text, i)
        if length > 0:
            start = i
            end = i + length
            matched_text = text[start:end]
            matches.append(MatchResult(start, end, matched_text, line, col))
            for ch in matched_text:
                if ch == "\n":
                    line += 1
                    col = 1
                else:
                    col += 1
            i = end
        else:
            if text[i] == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1

    return matches


# Tien ich tim ket qua khop ke tiep (quay vong ve dau neu het)
def find_next_match(matches, current_pos):
    """Tim MatchResult dau tien co start > current_pos; quay vong ve dau neu het."""
    if not matches:
        return None
    for match in matches:
        if match.start > current_pos:
            return match
    return matches[0]
