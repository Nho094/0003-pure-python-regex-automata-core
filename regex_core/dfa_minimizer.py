from collections import deque

from regex_core.nfa_to_dfa import DFA


def remove_unreachable_states(dfa):
    if dfa.start_state is None or dfa.start_state not in dfa.states:
        return DFA(set(), dfa.alphabet, {}, None, set())

    reachable, queue = {dfa.start_state}, deque([dfa.start_state])
    sorted_alphabet = sorted(dfa.alphabet)
    while queue:
        state = queue.popleft()
        for sym in sorted_alphabet:
            nxt = dfa.transition_function.get((state, sym))
            if nxt in dfa.states and nxt not in reachable:
                reachable.add(nxt)
                queue.append(nxt)

    new_tf = {k: dst for k, dst in dfa.transition_function.items() if k[0] in reachable and dst in reachable}
    new_subsets = {s: dfa.state_subsets[s] for s in reachable if s in dfa.state_subsets}
    return DFA(reachable, dfa.alphabet, new_tf, dfa.start_state, dfa.accept_states & reachable, state_subsets=new_subsets)


def remove_dead_states(dfa):
    valid_accepts = dfa.accept_states & dfa.states
    if not valid_accepts:
        if dfa.start_state is not None and dfa.start_state in dfa.states:
            return DFA({dfa.start_state}, dfa.alphabet, {}, dfa.start_state, set())
        return DFA(set(), dfa.alphabet, {}, None, set())

    reverse_adj = {s: set() for s in dfa.states}
    for (src, _), dst in dfa.transition_function.items():
        if src in dfa.states and dst in dfa.states:
            reverse_adj[dst].add(src)

    alive, queue = set(valid_accepts), deque(valid_accepts)
    while queue:
        for prev in reverse_adj.get(queue.popleft(), ()):
            if prev not in alive:
                alive.add(prev)
                queue.append(prev)

    if dfa.start_state not in alive:
        return DFA({dfa.start_state}, dfa.alphabet, {}, dfa.start_state, set())

    new_tf = {k: dst for k, dst in dfa.transition_function.items() if k[0] in alive and dst in alive}
    new_subsets = {s: dfa.state_subsets[s] for s in alive if s in dfa.state_subsets}
    return DFA(alive, dfa.alphabet, new_tf, dfa.start_state, valid_accepts, state_subsets=new_subsets)


def minimize_dfa(dfa):
    cleaned = remove_dead_states(remove_unreachable_states(dfa))
    if not cleaned.states:
        return cleaned
    if not cleaned.accept_states:
        return DFA({0}, cleaned.alphabet, {}, 0, set(), state_subsets={0: frozenset(cleaned.states)})

    sorted_alphabet = sorted(cleaned.alphabet)
    partitions = [g for g in (cleaned.states - cleaned.accept_states, set(cleaned.accept_states)) if g]

    while True:
        state_to_group = {s: i for i, g in enumerate(partitions) for s in g}
        new_partitions = []
        for group in partitions:
            if len(group) <= 1:
                new_partitions.append(group)
                continue
            buckets = {}
            for state in sorted(group):
                sig = tuple(
                    -1 if (dst := cleaned.transition_function.get((state, sym))) is None else state_to_group[dst]
                    for sym in sorted_alphabet
                )
                buckets.setdefault(sig, set()).add(state)
            new_partitions.extend(buckets.values())
        if len(new_partitions) == len(partitions):
            break
        partitions = new_partitions

    start_group = state_to_group[cleaned.start_state]
    group_to_new_id = {start_group: 0}
    queue = deque([start_group])
    new_tf, new_accepts, new_subsets = {}, set(), {}

    while queue:
        g_idx = queue.popleft()
        new_id = group_to_new_id[g_idx]
        rep = min(partitions[g_idx])
        new_subsets[new_id] = frozenset(partitions[g_idx])
        if rep in cleaned.accept_states:
            new_accepts.add(new_id)
        for sym in sorted_alphabet:
            dst = cleaned.transition_function.get((rep, sym))
            if dst is None:
                continue
            dst_group = state_to_group[dst]
            if dst_group not in group_to_new_id:
                group_to_new_id[dst_group] = len(group_to_new_id)
                queue.append(dst_group)
            new_tf[(new_id, sym)] = group_to_new_id[dst_group]

    return DFA(set(group_to_new_id.values()), cleaned.alphabet, new_tf, 0, new_accepts, state_subsets=new_subsets)


def get_reduction_stats(old_dfa, new_dfa):
    return len(old_dfa.states), len(new_dfa.states), len(old_dfa.states) - len(new_dfa.states)
