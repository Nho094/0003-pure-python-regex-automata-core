"""Goi regex_core: bien dich bieu thuc chinh quy thanh NFA, DFA va DFA toi tieu."""

from regex_core.dfa_minimizer import minimize_dfa
from regex_core.nfa_to_dfa import DFA, nfa_to_dfa
from regex_core.regex_parser import RegexError, parse
from regex_core.thompson_nfa import NFA, compile_to_nfa

__all__ = [
    "DFA",
    "NFA",
    "RegexError",
    "compile_regex",
    "compile_to_nfa_only",
]


# Chuong 3: Bien dich regex thanh NFA-epsilon theo thuat toan Thompson
def compile_to_nfa_only(pattern):
    """Bien dich chuoi regex thanh NFA-epsilon (khong chuyen sang DFA)."""
    postfix, alphabet = parse(pattern)
    return compile_to_nfa(postfix, alphabet)


# Tong hop chuong 2-4: Regex -> NFA-epsilon -> DFA -> DFA toi tieu
def compile_regex(pattern, minimize=True):
    """Bien dich chuoi regex thanh DFA (mac dinh co toi tieu hoa)."""
    nfa = compile_to_nfa_only(pattern)
    dfa = nfa_to_dfa(nfa)
    if minimize:
        return minimize_dfa(dfa)
    return dfa
