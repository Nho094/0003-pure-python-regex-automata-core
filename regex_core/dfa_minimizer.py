"""Toi tieu hoa DFA bang thuat toan phan hoach (Chuong 4).

Cung cap cac ham loai bo trang thai khong toi duoc, loai bo trang thai chet,
toi tieu hoa DFA bang phan hoach {F, Q\\F} va thong ke giam trang thai.
"""

from collections import deque

from regex_core.nfa_to_dfa import DFA


# Chuong 4: Loai bo trang thai khong toi duoc (unreachable states)
def remove_unreachable_states(dfa):
    """Tra ve DFA moi chi giu lai cac trang thai di toi duoc tu start_state."""
    if dfa.start_state is None or dfa.start_state not in dfa.states:
        return DFA(set(), dfa.alphabet, {}, None, set())

    reachable = {dfa.start_state}
    queue = deque([dfa.start_state])
    sorted_alphabet = sorted(dfa.alphabet)

    while queue:
        state = queue.popleft()
        for symbol in sorted_alphabet:
            nxt = dfa.transition_function.get((state, symbol))
            if nxt is not None and nxt in dfa.states and nxt not in reachable:
                reachable.add(nxt)
                queue.append(nxt)

    new_tf = {}
    for (src, sym), dst in dfa.transition_function.items():
        if src in reachable and dst in reachable:
            new_tf[(src, sym)] = dst

    new_accepts = dfa.accept_states.intersection(reachable)
    new_subsets = {s: dfa.state_subsets[s] for s in reachable if s in dfa.state_subsets}
    return DFA(reachable, dfa.alphabet, new_tf, dfa.start_state, new_accepts, state_subsets=new_subsets)


def _build_reverse_graph(dfa):
    """Xay dung do thi nguoc de tim cac trang thai co duong toi accept_states."""
    reverse_adj = {s: set() for s in dfa.states}
    for (src, _), dst in dfa.transition_function.items():
        if src in dfa.states and dst in dfa.states:
            reverse_adj[dst].add(src)
    return reverse_adj


# Chuong 4: Loai bo trang thai chet (dead states)
def remove_dead_states(dfa):
    """Loai bo cac trang thai khong the dan toi bat ky trang thai chap nhan nao."""
    valid_accepts = dfa.accept_states.intersection(dfa.states)
    if not valid_accepts:
        if dfa.start_state is not None and dfa.start_state in dfa.states:
            return DFA({dfa.start_state}, dfa.alphabet, {}, dfa.start_state, set())
        return DFA(set(), dfa.alphabet, {}, None, set())

    reverse_adj = _build_reverse_graph(dfa)
    alive = set(valid_accepts)
    queue = deque(valid_accepts)

    while queue:
        state = queue.popleft()
        for prev in reverse_adj.get(state, set()):
            if prev not in alive:
                alive.add(prev)
                queue.append(prev)

    if dfa.start_state not in alive:
        return DFA({dfa.start_state}, dfa.alphabet, {}, dfa.start_state, set())

    new_tf = {}
    for (src, sym), dst in dfa.transition_function.items():
        if src in alive and dst in alive:
            new_tf[(src, sym)] = dst

    new_subsets = {s: dfa.state_subsets[s] for s in alive if s in dfa.state_subsets}
    return DFA(alive, dfa.alphabet, new_tf, dfa.start_state, valid_accepts, state_subsets=new_subsets)


def _split_group(group, dfa, state_to_group, sorted_alphabet):
    """Tach mot nhom trang thai theo chu ky chuyen trang thai tren tung ky tu."""
    if len(group) <= 1:
        return [group]

    buckets = {}
    order = []
    for state in sorted(group):
        sig = []
        for sym in sorted_alphabet:
            dst = dfa.transition_function.get((state, sym))
            sig.append(-1 if dst is None else state_to_group[dst])
        sig_key = tuple(sig)
        if sig_key not in buckets:
            buckets[sig_key] = set()
            order.append(sig_key)
        buckets[sig_key].add(state)

    return [buckets[key] for key in order]


def _refine_partitions(dfa, sorted_alphabet):
    """Phan hoach tap trang thai thanh cac lop tuong duong theo {F, Q\\F}."""
    accepts = set(dfa.accept_states)
    non_accepts = dfa.states - accepts
    partitions = []
    if non_accepts:
        partitions.append(non_accepts)
    if accepts:
        partitions.append(accepts)

    while True:
        state_to_group = {}
        for idx, group in enumerate(partitions):
            for state in group:
                state_to_group[state] = idx

        new_partitions = []
        for group in partitions:
            new_partitions.extend(_split_group(group, dfa, state_to_group, sorted_alphabet))

        if len(new_partitions) == len(partitions):
            return partitions, state_to_group
        partitions = new_partitions


def _build_minimized_dfa(dfa, partitions, state_to_group, sorted_alphabet):
    """Dung DFA moi tu cac lop tuong duong, danh so 0, 1, 2... theo thu tu BFS."""
    start_group = state_to_group[dfa.start_state]
    group_to_new_id = {start_group: 0}
    queue = deque([start_group])
    new_tf = {}
    new_accepts = set()
    new_subsets = {}

    while queue:
        g_idx = queue.popleft()
        new_id = group_to_new_id[g_idx]
        rep = min(partitions[g_idx])
        new_subsets[new_id] = frozenset(partitions[g_idx])
        if rep in dfa.accept_states:
            new_accepts.add(new_id)

        for sym in sorted_alphabet:
            dst = dfa.transition_function.get((rep, sym))
            if dst is None:
                continue
            dst_group = state_to_group[dst]
            if dst_group not in group_to_new_id:
                group_to_new_id[dst_group] = len(group_to_new_id)
                queue.append(dst_group)
            new_tf[(new_id, sym)] = group_to_new_id[dst_group]

    new_states = set(group_to_new_id.values())
    return DFA(new_states, dfa.alphabet, new_tf, 0, new_accepts, state_subsets=new_subsets)


# Chuong 4: Toi tieu hoa DFA bang thuat toan phan hoach (Partition Refinement)
def minimize_dfa(dfa):
    """Toi tieu hoa DFA: bo trang thai khong toi duoc, bo trang thai chet, gop lop tuong duong."""
    cleaned = remove_dead_states(remove_unreachable_states(dfa))
    if not cleaned.states:
        return cleaned
    if not cleaned.accept_states:
        return DFA({0}, cleaned.alphabet, {}, 0, set(), state_subsets={0: frozenset(cleaned.states)})

    sorted_alphabet = sorted(cleaned.alphabet)
    partitions, state_to_group = _refine_partitions(cleaned, sorted_alphabet)
    return _build_minimized_dfa(cleaned, partitions, state_to_group, sorted_alphabet)


# Chuong 4: Thong ke ket qua giam so trang thai sau khi toi tieu hoa DFA
def get_reduction_stats(old_dfa, new_dfa):
    """Tra ve bo (so_trang_thai_cu, so_trang_thai_moi, so_trang_thai_giam)."""
    old_count = len(old_dfa.states)
    new_count = len(new_dfa.states)
    return (old_count, new_count, old_count - new_count)
