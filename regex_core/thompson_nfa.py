"""Xay dung NFA-epsilon bang thuat toan Thompson (Chuong 3).

Cung cap lop NFA ho tro buoc chuyen rong (EPS = 'ε') va cac ham dung
NFA theo thuat toan Thompson tu bieu thuc chinh quy dang hau to (postfix).
"""

from regex_core.regex_parser import OTHER, RegexError

EPS = "ε"


class NFA:
    """Automata huu han khong don dinh co buoc chuyen rong (NFA-epsilon)."""

    def __init__(
        self,
        states,
        alphabet,
        transition_function,
        start_state,
        accept_states,
        current_states=None,
    ):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.transition_function = transition_function
        self.start_state = start_state
        self.accept_states = set(accept_states)
        self.current_states = set() if current_states is None else set(current_states)

    # Dinh ly 1 (chuong 2): Tinh bao dong epsilon (epsilon-closure)
    def epsilon_closure(self, states):
        """Tim tap tat ca trang thai di toi duoc bang 0 hoac nhieu buoc epsilon."""
        closure = set(states)
        stack = list(states)
        while stack:
            state = stack.pop()
            next_states = self.transition_function.get((state, EPS), set())
            for nxt in next_states:
                if nxt not in closure:
                    closure.add(nxt)
                    stack.append(nxt)
        return closure

    def go_to_initial_state(self):
        """Dua NFA ve bao dong epsilon cua trang thai bat dau."""
        self.current_states = self.epsilon_closure({self.start_state})

    def transition_to_state_with_input(self, input_value):
        """Chuyen trang thai NFA theo mot ky tu nhap (co anh xa OTHER)."""
        symbol = input_value
        if symbol not in self.alphabet and OTHER in self.alphabet:
            symbol = OTHER
        next_states = set()
        for state in self.current_states:
            targets = self.transition_function.get((state, symbol), set())
            next_states.update(targets)
        self.current_states = self.epsilon_closure(next_states)

    def in_accept_state(self):
        """Kiem tra tap trang thai hien tai co giao voi accept_states hay khong."""
        return len(self.current_states.intersection(self.accept_states)) > 0

    def run_with_input_list(self, input_list):
        """Chay NFA tren chuoi/danh sach ky tu va tra ve True neu chap nhan."""
        self.go_to_initial_state()
        for inp in input_list:
            self.transition_to_state_with_input(inp)
            if len(self.current_states) == 0:
                return False
        return self.in_accept_state()


def _next_state(counter):
    """Cap phat so nguyen trang thai moi va tang bo dem."""
    state_id = counter[0]
    counter[0] += 1
    return state_id


def _add_transition(tf, src, symbol, dst):
    """Them mot cung chuyen (src, symbol) -> dst vao bang chuyen."""
    key = (src, symbol)
    if key not in tf:
        tf[key] = set()
    tf[key].add(dst)


def _copy_transitions(tf):
    """Sao chep bang chuyen de tranh sua doi NFA goc."""
    copied = {}
    for key, targets in tf.items():
        copied[key] = set(targets)
    return copied


def _shift_nfa(nfa, offset):
    """Dich toan bo chi so trang thai cua NFA them offset de tranh trung lap."""
    new_states = {s + offset for s in nfa.states}
    new_tf = {}
    for (src, sym), targets in nfa.transition_function.items():
        new_tf[(src + offset, sym)] = {dst + offset for dst in targets}
    new_start = nfa.start_state + offset
    new_accepts = {s + offset for s in nfa.accept_states}
    return NFA(new_states, nfa.alphabet, new_tf, new_start, new_accepts)


def _prepare_pair(nfa1, nfa2, counter):
    """Dam bao hai NFA co tap trang thai roi nhau va tra ve bo dem phu hop."""
    if nfa1.states.intersection(nfa2.states):
        offset = max(nfa1.states) + 1 - min(nfa2.states)
        nfa2 = _shift_nfa(nfa2, offset)
    if counter is None:
        max_id = max(nfa1.states.union(nfa2.states))
        counter = [max_id + 1]
    return nfa1, nfa2, counter


def _prepare_single(nfa, counter):
    """Tra ve bo dem hop le cho phep toan mot ngoi tren NFA."""
    if counter is None:
        counter = [max(nfa.states) + 1]
    return counter


# Dinh ly 3 (chuong 3): Thompson - dung NFA cho mot ky tu don
def build_symbol_nfa(symbol, counter=None):
    """Dung NFA nhan dung mot ky tu (hoac ky hieu OTHER)."""
    if counter is None:
        counter = [0]
    start = _next_state(counter)
    accept = _next_state(counter)
    tf = {(start, symbol): {accept}}
    return NFA({start, accept}, {symbol}, tf, start, {accept})


# Dinh ly 3 (chuong 3): Thompson - phep hop (Union: r1 | r2)
def build_union(nfa1, nfa2, counter=None):
    """Dung NFA cho phep hop hai NFA bang trang thai dau va ket thuc moi."""
    nfa1, nfa2, counter = _prepare_pair(nfa1, nfa2, counter)
    start = _next_state(counter)
    accept = _next_state(counter)
    tf = _copy_transitions(nfa1.transition_function)
    for key, targets in nfa2.transition_function.items():
        tf[key] = set(targets)
    _add_transition(tf, start, EPS, nfa1.start_state)
    _add_transition(tf, start, EPS, nfa2.start_state)
    for acc in nfa1.accept_states:
        _add_transition(tf, acc, EPS, accept)
    for acc in nfa2.accept_states:
        _add_transition(tf, acc, EPS, accept)
    states = nfa1.states | nfa2.states | {start, accept}
    alphabet = nfa1.alphabet | nfa2.alphabet
    return NFA(states, alphabet, tf, start, {accept})


# Dinh ly 3 (chuong 3): Thompson - phep noi (Concatenation: r1 . r2)
def build_concat(nfa1, nfa2, counter=None):
    """Dung NFA cho phep noi hai NFA bang buoc chuyen epsilon."""
    nfa1, nfa2, _ = _prepare_pair(nfa1, nfa2, counter)
    tf = _copy_transitions(nfa1.transition_function)
    for key, targets in nfa2.transition_function.items():
        tf[key] = set(targets)
    for acc in nfa1.accept_states:
        _add_transition(tf, acc, EPS, nfa2.start_state)
    states = nfa1.states | nfa2.states
    alphabet = nfa1.alphabet | nfa2.alphabet
    return NFA(states, alphabet, tf, nfa1.start_state, nfa2.accept_states)


# Dinh ly 3 (chuong 3): Thompson - phep lap Kleene (Star: r*)
def build_star(nfa, counter=None):
    """Dung NFA cho phep lap 0 hoac nhieu lan (Kleene star)."""
    counter = _prepare_single(nfa, counter)
    start = _next_state(counter)
    accept = _next_state(counter)
    tf = _copy_transitions(nfa.transition_function)
    _add_transition(tf, start, EPS, nfa.start_state)
    _add_transition(tf, start, EPS, accept)
    for acc in nfa.accept_states:
        _add_transition(tf, acc, EPS, nfa.start_state)
        _add_transition(tf, acc, EPS, accept)
    states = nfa.states | {start, accept}
    return NFA(states, nfa.alphabet, tf, start, {accept})


# Dinh ly 3 (chuong 3): Thompson - phep lap duong (Plus: r+)
def build_plus(nfa, counter=None):
    """Dung NFA cho phep lap 1 hoac nhieu lan (r+)."""
    counter = _prepare_single(nfa, counter)
    start = _next_state(counter)
    accept = _next_state(counter)
    tf = _copy_transitions(nfa.transition_function)
    _add_transition(tf, start, EPS, nfa.start_state)
    for acc in nfa.accept_states:
        _add_transition(tf, acc, EPS, nfa.start_state)
        _add_transition(tf, acc, EPS, accept)
    states = nfa.states | {start, accept}
    return NFA(states, nfa.alphabet, tf, start, {accept})


# Dinh ly 3 (chuong 3): Thompson - phep tuy chon (Optional: r?)
def build_optional(nfa, counter=None):
    """Dung NFA cho phep tuy chon 0 hoac 1 lan (r?)."""
    counter = _prepare_single(nfa, counter)
    start = _next_state(counter)
    accept = _next_state(counter)
    tf = _copy_transitions(nfa.transition_function)
    _add_transition(tf, start, EPS, nfa.start_state)
    _add_transition(tf, start, EPS, accept)
    for acc in nfa.accept_states:
        _add_transition(tf, acc, EPS, accept)
    states = nfa.states | {start, accept}
    return NFA(states, nfa.alphabet, tf, start, {accept})


def _apply_operator(op, stack, counter):
    """Ap dung mot toan tu Thompson len ngan xep NFA."""
    if op in ("*", "+", "?"):
        if len(stack) < 1:
            raise RegexError(f"Thieu toan hang cho toan tu '{op}'.")
        nfa = stack.pop()
        if op == "*":
            stack.append(build_star(nfa, counter))
        elif op == "+":
            stack.append(build_plus(nfa, counter))
        else:
            stack.append(build_optional(nfa, counter))
    elif op in ("|", "CONCAT"):
        if len(stack) < 2:
            raise RegexError(f"Thieu toan hang cho toan tu '{op}'.")
        nfa2 = stack.pop()
        nfa1 = stack.pop()
        if op == "|":
            stack.append(build_union(nfa1, nfa2, counter))
        else:
            stack.append(build_concat(nfa1, nfa2, counter))
    else:
        raise RegexError(f"Toan tu khong duoc ho tro: '{op}'.")


# Dinh ly 3 (chuong 3): Thompson RE -> NFA-epsilon tu bieu thuc hau to
def compile_to_nfa(postfix, alphabet):
    """Bien dich danh sach token hau to (postfix) thanh NFA-epsilon."""
    if not postfix:
        raise RegexError("Bieu thuc hau to rong, khong the dung NFA.")

    counter = [0]
    stack = []
    for kind, val in postfix:
        if kind == "SYMBOL":
            stack.append(build_symbol_nfa(val, counter))
        elif kind == "OP":
            _apply_operator(val, stack, counter)
        else:
            raise RegexError(f"Token khong hop le trong bieu thuc hau to: ({kind}, {val}).")

    if len(stack) != 1:
        raise RegexError("Bieu thuc hau to khong hop le (du toan hang).")

    result = stack[0]
    result.alphabet = set(alphabet)
    return result
