from regex_core.dfa_minimizer import minimize_dfa
from regex_core.nfa_to_dfa import DFA, nfa_to_dfa
from regex_core.regex_parser import RegexError, parse
from regex_core.thompson_nfa import NFA, compile_to_nfa

__all__ = ["DFA", "NFA", "RegexError", "compile_regex", "compile_to_nfa_only"]


def compile_to_nfa_only(pattern):
    return compile_to_nfa(*parse(pattern))


def compile_regex(pattern, minimize=True):
    dfa = nfa_to_dfa(compile_to_nfa_only(pattern))
    return minimize_dfa(dfa) if minimize else dfa
