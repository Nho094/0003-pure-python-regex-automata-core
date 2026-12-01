"""Bo quet khop dai nhat tren DFA (leftmost-longest)."""

from dataclasses import dataclass

from regex_core.regex_parser import OTHER


@dataclass
class MatchResult:
    """Luu thong tin mot ket qua khop trong van ban (end loai tru)."""

    start: int
    end: int
    text: str
    line: int
    col: int

    def to_dict(self):
        return dict(self.__dict__)


def map_symbol(dfa, ch):
    if ch in dfa.alphabet:
        return ch
    return OTHER if OTHER in dfa.alphabet else ch


def longest_match_at(dfa, text, i):
    if dfa.start_state is None or i < 0 or i > len(text):
        return -1
    dfa.go_to_initial_state()
    best = 0 if dfa.in_accept_state() else -1
    pos = i
    while pos < len(text):
        nxt = dfa.transition_function.get((dfa.current_state, map_symbol(dfa, text[pos])))
        if nxt is None:
            break
        dfa.current_state = nxt
        pos += 1
        if dfa.in_accept_state():
            best = pos - i
    return best


def _advance_line_col(chunk, line, col):
    nl = chunk.count("\n")
    if nl:
        return line + nl, len(chunk) - chunk.rfind("\n")
    return line, col + len(chunk)


def calculate_line_col(text, index):
    return _advance_line_col(text[: max(index, 0)], 1, 1)


def find_all_matches(text, dfa):
    matches, i, n, line, col = [], 0, len(text), 1, 1
    while i < n:
        length = longest_match_at(dfa, text, i)
        if length > 0:
            chunk = text[i : i + length]
            matches.append(MatchResult(i, i + length, chunk, line, col))
            line, col = _advance_line_col(chunk, line, col)
            i += length
        else:
            line, col = (line + 1, 1) if text[i] == "\n" else (line, col + 1)
            i += 1
    return matches


def find_next_match(matches, current_pos):
    if not matches:
        return None
    return next((m for m in matches if m.start > current_pos), matches[0])
