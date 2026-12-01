from regex_core.regex_parser import OTHER, RegexError

EPS = "ε"


class NFA:
    def __init__(self, states, alphabet, transition_function, start_state, accept_states, current_states=None):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.transition_function = transition_function
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.current_states = set() if current_states is None else set(current_states)

    def epsilon_closure(self, states):
        closure, stack = set(states), list(states)
        while stack:
            for nxt in self.transition_function.get((stack.pop(), EPS), ()):
                if nxt not in closure:
                    closure.add(nxt)
                    stack.append(nxt)
        return closure

    def go_to_initial_state(self):
        self.current_states = self.epsilon_closure({self.start_state})

    def transition_to_state_with_input(self, input_value):
        symbol = OTHER if input_value not in self.alphabet and OTHER in self.alphabet else input_value
        next_states = {dst for s in self.current_states for dst in self.transition_function.get((s, symbol), ())}
        self.current_states = self.epsilon_closure(next_states)

    def in_accept_state(self):
        return bool(self.current_states & self.accept_states)

    def run_with_input_list(self, input_list):
        self.go_to_initial_state()
        for inp in input_list:
            self.transition_to_state_with_input(inp)
            if not self.current_states:
                return False
        return self.in_accept_state()


def _next_state(counter):
    state_id = counter[0]
    counter[0] += 1
    return state_id


def _prepare_pair(nfa1, nfa2, counter):
    if nfa1.states & nfa2.states:
        offset = max(nfa1.states) + 1 - min(nfa2.states)
        nfa2 = NFA(
            {s + offset for s in nfa2.states},
            nfa2.alphabet,
            {(s + offset, sym): {d + offset for d in dsts} for (s, sym), dsts in nfa2.transition_function.items()},
            nfa2.start_state + offset,
            {s + offset for s in nfa2.accept_states},
        )
    if counter is None:
        counter = [max(nfa1.states | nfa2.states) + 1]
    return nfa1, nfa2, counter


def _build_unary(nfa, counter, skip, loop):
    if counter is None:
        counter = [max(nfa.states) + 1]
    start, accept = _next_state(counter), _next_state(counter)
    tf = {k: set(v) for k, v in nfa.transition_function.items()}
    tf.setdefault((start, EPS), set()).add(nfa.start_state)
    if skip:
        tf[(start, EPS)].add(accept)
    for acc in nfa.accept_states:
        targets = tf.setdefault((acc, EPS), set())
        targets.add(accept)
        if loop:
            targets.add(nfa.start_state)
    return NFA(nfa.states | {start, accept}, nfa.alphabet, tf, start, {accept})


def build_symbol_nfa(symbol, counter=None):
    if counter is None:
        counter = [0]
    start, accept = _next_state(counter), _next_state(counter)
    return NFA({start, accept}, {symbol}, {(start, symbol): {accept}}, start, {accept})


def build_union(nfa1, nfa2, counter=None):
    nfa1, nfa2, counter = _prepare_pair(nfa1, nfa2, counter)
    start, accept = _next_state(counter), _next_state(counter)
    tf = {k: set(v) for tf_i in (nfa1.transition_function, nfa2.transition_function) for k, v in tf_i.items()}
    tf.setdefault((start, EPS), set()).update((nfa1.start_state, nfa2.start_state))
    for acc in nfa1.accept_states | nfa2.accept_states:
        tf.setdefault((acc, EPS), set()).add(accept)
    return NFA(nfa1.states | nfa2.states | {start, accept}, nfa1.alphabet | nfa2.alphabet, tf, start, {accept})


def build_concat(nfa1, nfa2, counter=None):
    nfa1, nfa2, _ = _prepare_pair(nfa1, nfa2, counter)
    tf = {k: set(v) for tf_i in (nfa1.transition_function, nfa2.transition_function) for k, v in tf_i.items()}
    for acc in nfa1.accept_states:
        tf.setdefault((acc, EPS), set()).add(nfa2.start_state)
    return NFA(nfa1.states | nfa2.states, nfa1.alphabet | nfa2.alphabet, tf, nfa1.start_state, nfa2.accept_states)


def build_star(nfa, counter=None):
    return _build_unary(nfa, counter, skip=True, loop=True)


def build_plus(nfa, counter=None):
    return _build_unary(nfa, counter, skip=False, loop=True)


def build_optional(nfa, counter=None):
    return _build_unary(nfa, counter, skip=True, loop=False)


_UNARY_BUILDERS = {"*": build_star, "+": build_plus, "?": build_optional}
_BINARY_BUILDERS = {"|": build_union, "CONCAT": build_concat}


def compile_to_nfa(postfix, alphabet):
    if not postfix:
        raise RegexError("Bieu thuc hau to rong, khong the dung NFA.")
    counter, stack = [0], []
    for kind, val in postfix:
        if kind == "SYMBOL":
            stack.append(build_symbol_nfa(val, counter))
        elif kind == "OP" and val in _UNARY_BUILDERS:
            if not stack:
                raise RegexError(f"Thieu toan hang cho toan tu '{val}'.")
            stack.append(_UNARY_BUILDERS[val](stack.pop(), counter))
        elif kind == "OP" and val in _BINARY_BUILDERS:
            if len(stack) < 2:
                raise RegexError(f"Thieu toan hang cho toan tu '{val}'.")
            nfa2, nfa1 = stack.pop(), stack.pop()
            stack.append(_BINARY_BUILDERS[val](nfa1, nfa2, counter))
        elif kind == "OP":
            raise RegexError(f"Toan tu khong duoc ho tro: '{val}'.")
        else:
            raise RegexError(f"Token khong hop le trong bieu thuc hau to: ({kind}, {val}).")
    if len(stack) != 1:
        raise RegexError("Bieu thuc hau to khong hop le (du toan hang).")
    result = stack[0]
    result.alphabet = set(alphabet)
    return result
