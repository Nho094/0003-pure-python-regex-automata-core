"""Chuyen doi NFA-epsilon sang DFA bang thuat toan Subset Construction (Chuong 2).

Cung cap lop DFA (automata huu han don dinh khong co trang thai bay)
va cac ham epsilon_closure, move, nfa_to_dfa.
"""

from collections import deque

from regex_core.regex_parser import OTHER
from regex_core.thompson_nfa import EPS


class DFA:
    """Automata huu han don dinh (Deterministic Finite Automaton)."""

    def __init__(
        self,
        states,
        alphabet,
        transition_function,
        start_state,
        accept_states,
        current_state=None,
        state_subsets=None,
    ):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.transition_function = transition_function
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.current_state = current_state
        self.state_subsets = {} if state_subsets is None else dict(state_subsets)

    def go_to_initial_state(self):
        """Dua DFA ve trang thai bat dau."""
        self.current_state = self.start_state

    def transition_to_state_with_input(self, input_value):
        """Chuyen trang thai DFA theo mot ky tu nhap (thieu buoc chuyen -> None)."""
        if self.current_state is None:
            return
        symbol = input_value
        if symbol not in self.alphabet and OTHER in self.alphabet:
            symbol = OTHER
        key = (self.current_state, symbol)
        if key not in self.transition_function:
            self.current_state = None
            return
        self.current_state = self.transition_function[key]

    def in_accept_state(self):
        """Kiem tra trang thai hien tai co thuoc tap trang thai chap nhan khong."""
        return self.current_state in self.accept_states

    def run_with_input_list(self, input_list):
        """Chay DFA tren chuoi/danh sach ky tu va tra ve True neu chap nhan."""
        self.go_to_initial_state()
        for inp in input_list:
            self.transition_to_state_with_input(inp)
            if self.current_state is None:
                return False
        return self.in_accept_state()


# Dinh ly 1 (chuong 2): Tinh bao dong epsilon (epsilon-closure)
def epsilon_closure(nfa, states):
    """Tim tap trang thai NFA di toi duoc bang 0 hoac nhieu buoc epsilon."""
    if isinstance(states, int):
        states = {states}
    closure = set(states)
    stack = list(states)
    while stack:
        state = stack.pop()
        next_states = nfa.transition_function.get((state, EPS), set())
        for nxt in next_states:
            if nxt not in closure:
                closure.add(nxt)
                stack.append(nxt)
    return frozenset(closure)


# Dinh ly 1 (chuong 2): Ham chuyen move(T, a) tren tap trang thai NFA
def move(nfa, states, symbol):
    """Tim tap trang thai NFA di toi duoc tu states khi doc dung ky tu symbol."""
    result = set()
    for state in states:
        targets = nfa.transition_function.get((state, symbol), set())
        result.update(targets)
    return result


# Dinh ly 1 (chuong 2): Subset Construction - chuyen NFA-epsilon sang DFA
def nfa_to_dfa(nfa):
    """Chuyen NFA-epsilon sang DFA tuong duong bang phuong phap tap con."""
    start_subset = epsilon_closure(nfa, {nfa.start_state})
    subset_to_id = {start_subset: 0}
    id_to_subset = {0: start_subset}
    queue = deque([start_subset])
    dfa_transitions = {}
    dfa_accept_states = set()
    sorted_alphabet = sorted(nfa.alphabet)

    while queue:
        current_subset = queue.popleft()
        current_id = subset_to_id[current_subset]
        if current_subset.intersection(nfa.accept_states):
            dfa_accept_states.add(current_id)

        for symbol in sorted_alphabet:
            moved = move(nfa, current_subset, symbol)
            if not moved:
                continue
            next_subset = epsilon_closure(nfa, moved)
            if next_subset not in subset_to_id:
                next_id = len(subset_to_id)
                subset_to_id[next_subset] = next_id
                id_to_subset[next_id] = next_subset
                queue.append(next_subset)
            dfa_transitions[(current_id, symbol)] = subset_to_id[next_subset]

    dfa_states = set(id_to_subset.keys())
    return DFA(
        states=dfa_states,
        alphabet=nfa.alphabet,
        transition_function=dfa_transitions,
        start_state=0,
        accept_states=dfa_accept_states,
        state_subsets=id_to_subset,
    )
