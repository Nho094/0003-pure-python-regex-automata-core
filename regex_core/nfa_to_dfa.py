from collections import deque

from regex_core.regex_parser import OTHER
from regex_core.thompson_nfa import EPS


class DFA:
    def __init__(self, states, alphabet, transition_function, start_state, accept_states, current_state=None, state_subsets=None):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.transition_function = dict(transition_function)
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.current_state = current_state
        self.state_subsets = {} if state_subsets is None else dict(state_subsets)

    def go_to_initial_state(self):
        self.current_state = self.start_state

    def transition_to_state_with_input(self, input_value):
        if self.current_state is None:
            return
        symbol = OTHER if input_value not in self.alphabet and OTHER in self.alphabet else input_value
        self.current_state = self.transition_function.get((self.current_state, symbol))

    def in_accept_state(self):
        return self.current_state in self.accept_states

    def run_with_input_list(self, input_list):
        self.go_to_initial_state()
        for inp in input_list:
            self.transition_to_state_with_input(inp)
            if self.current_state is None:
                return False
        return self.in_accept_state()


def epsilon_closure(nfa, states):
    return frozenset(nfa.epsilon_closure({states} if isinstance(states, int) else states))


def move(nfa, states, symbol):
    return {dst for s in states for dst in nfa.transition_function.get((s, symbol), ())}


def nfa_to_dfa(nfa):
    start_subset = epsilon_closure(nfa, {nfa.start_state})
    subset_to_id = {start_subset: 0}
    id_to_subset = {0: start_subset}
    queue = deque([start_subset])
    transitions, accepts = {}, set()
    symbols = sorted(sym for sym in nfa.alphabet if sym != EPS)

    while queue:
        curr = queue.popleft()
        curr_id = subset_to_id[curr]
        if curr & nfa.accept_states:
            accepts.add(curr_id)
        for sym in symbols:
            moved = move(nfa, curr, sym)
            if not moved:
                continue
            nxt = epsilon_closure(nfa, moved)
            if nxt not in subset_to_id:
                new_id = len(subset_to_id)
                subset_to_id[nxt] = new_id
                id_to_subset[new_id] = nxt
                queue.append(nxt)
            transitions[(curr_id, sym)] = subset_to_id[nxt]

    return DFA(set(id_to_subset), set(symbols), transitions, 0, accepts, state_subsets=id_to_subset)
