"""Trinh xuat bang chuyen trang thai NFA/DFA va ghi file dinh dang Buoi 2."""

from regex_core.thompson_nfa import EPS

_ESC = {"\n": "\\n", "\t": "\\t", "\r": "\\r"}


def _fmt_sym(sym, space="' '"):
    return space if sym == " " else _ESC.get(sym, str(sym))


def _state_label(state, automaton):
    prefix = ("->" if state == automaton.start_state else "") + (
        "*" if state in automaton.accept_states else ""
    )
    return f"{prefix}q{state}"


def export_nfa_table(nfa):
    symbols = [EPS] + sorted(sym for sym in nfa.alphabet if sym != EPS)
    table = []
    for state in sorted(nfa.states):
        row = {"State": _state_label(state, nfa)}
        for sym in symbols:
            targets = sorted(nfa.transition_function.get((state, sym), ()))
            row[_fmt_sym(sym)] = "{" + ",".join(f"q{t}" for t in targets) + "}" if targets else "-"
        table.append(row)
    return table


def export_dfa_table(dfa):
    symbols = sorted(dfa.alphabet)
    subsets = getattr(dfa, "state_subsets", None)
    headers = ["State"] + (["Subset"] if subsets else []) + [_fmt_sym(s) for s in symbols]
    rows = []
    for state in sorted(dfa.states):
        row = [_state_label(state, dfa)]
        if subsets:
            sub = sorted(subsets.get(state, ()))
            row.append("{" + ",".join(map(str, sub)) + "}" if sub else "-")
        for sym in symbols:
            target = dfa.transition_function.get((state, sym))
            row.append(f"q{target}" if target is not None else "-")
        rows.append(row)
    return (headers, rows)


def format_table_to_string(table_data):
    if isinstance(table_data, tuple) and len(table_data) == 2:
        headers = [str(h) for h in table_data[0]]
        rows = [[str(c) for c in r] for r in table_data[1]]
    elif isinstance(table_data, list):
        if not table_data:
            return "(Bang rong)"
        keys = list(table_data[0].keys())
        headers = [str(k) for k in keys]
        rows = [[str(item.get(k, "-")) for k in keys] for item in table_data]
    else:
        raise TypeError("table_data phai la list[dict] hoac tuple (headers, rows).")
    if not headers:
        return "(Bang rong)"

    widths = [
        max([len(headers[i]), *(len(r[i]) for r in rows if i < len(r))])
        for i in range(len(headers))
    ]
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = lambda r: "| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    return "\n".join([sep, fmt(headers), sep, *(fmt(r) for r in rows), sep])


def save_automaton_txt(automaton, path, sample_input=""):
    states = ([str(automaton.start_state)] if automaton.start_state is not None else []) + [
        str(acc) for acc in sorted(automaton.accept_states)
    ]
    lines = [
        str(sample_input),
        " ".join(states),
        " ".join(_fmt_sym(sym, "\\s") for sym in sorted(automaton.alphabet)),
    ]
    for src, sym in sorted(
        automaton.transition_function, key=lambda item: (item[0], str(item[1]))
    ):
        sym_str = _fmt_sym(sym, "\\s")
        target = automaton.transition_function[(src, sym)]
        if isinstance(target, (set, frozenset, list, tuple)):
            lines.extend(f"{src} {sym_str} {dst}" for dst in sorted(target))
        elif target is not None:
            lines.append(f"{src} {sym_str} {target}")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
