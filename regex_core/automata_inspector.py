"""Trinh xuat bang chuyen trang thai NFA/DFA va ghi file dinh dang Buoi 2.

Cung cap cac ham export_nfa_table, export_dfa_table, format_table_to_string
va save_automaton_txt.
"""

from regex_core.thompson_nfa import EPS


def _format_symbol(sym):
    """Dinh dang ky hieu bang chu cai de hien thi ro rang trong bang."""
    if sym == "\n":
        return "\\n"
    if sym == "\t":
        return "\\t"
    if sym == "\r":
        return "\\r"
    if sym == " ":
        return "' '"
    return str(sym)


def _format_txt_symbol(sym):
    """Dinh dang ky hieu khi ghi ra file .txt de khong vo cau truc dong/khoang trang."""
    if sym == "\n":
        return "\\n"
    if sym == "\t":
        return "\\t"
    if sym == "\r":
        return "\\r"
    if sym == " ":
        return "\\s"
    return str(sym)


def _format_state_label(state, start_state, accept_states):
    """Tao nhan trang thai co dau hieu bat dau (->) va chap nhan (*)."""
    prefix = ""
    if state == start_state:
        prefix += "->"
    if state in accept_states:
        prefix += "*"
    return f"{prefix}q{state}"


# Chuong 2 & 3: Xuat bang chuyen trang thai NFA-epsilon thanh danh sach tu dien
def export_nfa_table(nfa):
    """Xuat bang chuyen NFA gom cot trang thai, buoc epsilon va cac ky hieu."""
    other_symbols = sorted(sym for sym in nfa.alphabet if sym != EPS)
    symbols = [EPS] + other_symbols
    table = []

    for state in sorted(nfa.states):
        row = {"State": _format_state_label(state, nfa.start_state, nfa.accept_states)}
        for sym in symbols:
            targets = sorted(nfa.transition_function.get((state, sym), set()))
            if targets:
                cell = "{" + ",".join(f"q{t}" for t in targets) + "}"
            else:
                cell = "-"
            row[_format_symbol(sym)] = cell
        table.append(row)

    return table


# Chuong 2 & 4: Xuat bang chuyen trang thai DFA / DFA toi tieu thanh (headers, rows)
def export_dfa_table(dfa):
    """Xuat bang chuyen DFA thanh bo (headers, rows) de hien thi can cot."""
    symbols = sorted(dfa.alphabet)
    has_subsets = bool(getattr(dfa, "state_subsets", None))
    headers = ["State"]
    if has_subsets:
        headers.append("Subset")
    for sym in symbols:
        headers.append(_format_symbol(sym))

    rows = []
    for state in sorted(dfa.states):
        row = [_format_state_label(state, dfa.start_state, dfa.accept_states)]
        if has_subsets:
            subset = sorted(dfa.state_subsets.get(state, set()))
            subset_str = "{" + ",".join(str(s) for s in subset) + "}" if subset else "-"
            row.append(subset_str)
        for sym in symbols:
            target = dfa.transition_function.get((state, sym), None)
            row.append(f"q{target}" if target is not None else "-")
        rows.append(row)

    return (headers, rows)


def _normalize_table_data(table_data):
    """Chuan hoa du lieu bang tu list[dict] hoac (headers, rows) thanh (headers, rows)."""
    if isinstance(table_data, tuple) and len(table_data) == 2:
        headers, rows = table_data
        return [str(h) for h in headers], [[str(c) for c in r] for r in rows]

    if isinstance(table_data, list):
        if not table_data:
            return [], []
        headers = [str(k) for k in table_data[0].keys()]
        rows = []
        for item in table_data:
            rows.append([str(item.get(k, "-")) for k in table_data[0].keys()])
        return headers, rows

    raise TypeError("table_data phai la list[dict] hoac tuple (headers, rows).")


# Tien ich dinh dang bang chuyen NFA/DFA thanh chuoi van ban can cot
def format_table_to_string(table_data):
    """Chuyen du lieu bang thanh chuoi nhieu dong da can cot ro rang."""
    headers, rows = _normalize_table_data(table_data)
    if not headers:
        return "(Bang rong)"

    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            if idx < len(widths) and len(cell) > widths[idx]:
                widths[idx] = len(cell)

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    lines = [sep]
    header_cells = [headers[i].ljust(widths[i]) for i in range(len(headers))]
    lines.append("| " + " | ".join(header_cells) + " |")
    lines.append(sep)

    for row in rows:
        padded = [row[i].ljust(widths[i]) for i in range(len(headers))]
        lines.append("| " + " | ".join(padded) + " |")
    lines.append(sep)
    return "\n".join(lines)


def _collect_transition_lines(automaton):
    """Thu thap cac dong ham chuyen dang 's ky_tu s_moi' theo thu tu sap xep."""
    lines = []
    keys = sorted(
        automaton.transition_function.keys(),
        key=lambda item: (item[0], str(item[1])),
    )
    for src, sym in keys:
        sym_str = _format_txt_symbol(sym)
        target = automaton.transition_function[(src, sym)]
        if isinstance(target, (set, frozenset, list, tuple)):
            for dst in sorted(target):
                lines.append(f"{src} {sym_str} {dst}")
        elif target is not None:
            lines.append(f"{src} {sym_str} {target}")
    return lines


# Thuc hanh Buoi 2: Ghi automata ra file .txt theo dung dinh dang Buoi 2
def save_automaton_txt(automaton, path, sample_input=""):
    """Ghi NFA/DFA ra file .txt (dong 1 chuoi mau, dong 2 start/accept, dong 3 alphabet, dong 4+ chuyen)."""
    header_states = []
    if automaton.start_state is not None:
        header_states.append(str(automaton.start_state))
    for acc in sorted(automaton.accept_states):
        header_states.append(str(acc))

    alphabet_tokens = [_format_txt_symbol(sym) for sym in sorted(automaton.alphabet)]
    lines = [
        str(sample_input),
        " ".join(header_states),
        " ".join(alphabet_tokens),
    ]
    lines.extend(_collect_transition_lines(automaton))

    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
