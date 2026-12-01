OTHER = "<OTHER>"
DIGITS = "0123456789"
WORD_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
SPACE_CHARS = " \t\n\r"
UNARY_OPS = {"*", "+", "?"}
PRECEDENCE = {"|": 1, "CONCAT": 2, "*": 3, "+": 3, "?": 3}

_ESCAPES = {
    "d": (frozenset(DIGITS), True),
    "w": (frozenset(WORD_CHARS), True),
    "s": (frozenset(SPACE_CHARS), True),
    "n": (frozenset({"\n"}), False),
    "t": (frozenset({"\t"}), False),
    "r": (frozenset({"\r"}), False),
}


class RegexError(ValueError):
    pass


def _expand_escape(ch):
    return _ESCAPES.get(ch, (frozenset({ch}), False))


def _read_class_atom(pattern, idx):
    ch = pattern[idx]
    if ch == "\\":
        if idx + 1 >= len(pattern):
            raise RegexError(f"Dau '\\' du thua tai vi tri {idx}.")
        chars, is_group = _expand_escape(pattern[idx + 1])
        return chars, (None if is_group else next(iter(chars))), idx + 2
    return {ch}, ch, idx + 1


def _parse_char_class(pattern, start_pos):
    idx, length = start_pos + 1, len(pattern)
    is_negated = idx < length and pattern[idx] == "^"
    if is_negated:
        idx += 1

    chars = set()
    while idx < length and pattern[idx] != "]":
        atom_chars, single, next_idx = _read_class_atom(pattern, idx)
        if single is not None and next_idx + 1 < length and pattern[next_idx] == "-" and pattern[next_idx + 1] != "]":
            _, end_single, after_end = _read_class_atom(pattern, next_idx + 1)
            if end_single is None:
                raise RegexError(f"Khoang ky tu khong hop le tai vi tri {next_idx}.")
            if ord(single) > ord(end_single):
                raise RegexError(f"Khoang ky tu nguoc '{single}-{end_single}' tai vi tri {idx}.")
            chars.update(chr(c) for c in range(ord(single), ord(end_single) + 1))
            idx = after_end
        else:
            chars.update(atom_chars)
            idx = next_idx

    if idx >= length or pattern[idx] != "]":
        raise RegexError(f"Thieu ngoac dong ']' cho lop ky tu mo tai vi tri {start_pos}.")
    if not chars:
        raise RegexError(f"Lop ky tu rong tai vi tri {start_pos}.")
    return is_negated, chars, idx + 1


def _scan_raw_items(pattern):
    if not isinstance(pattern, str) or not pattern:
        raise RegexError("Bieu thuc chinh quy khong duoc rong.")

    raw_items, explicit_chars = [], set()
    idx, length = 0, len(pattern)
    while idx < length:
        ch = pattern[idx]
        if ch == "\\":
            if idx + 1 >= length:
                raise RegexError(f"Dau '\\' du thua o cuoi bieu thuc (vi tri {idx}).")
            chars, _ = _expand_escape(pattern[idx + 1])
            explicit_chars.update(chars)
            raw_items.append(("CLASS", (False, chars), idx))
            idx += 2
        elif ch == "[":
            is_negated, chars, next_idx = _parse_char_class(pattern, idx)
            explicit_chars.update(chars)
            raw_items.append(("CLASS", (is_negated, chars), idx))
            idx = next_idx
        elif ch == ".":
            raw_items.append(("DOT", None, idx))
            idx += 1
        elif ch in ("|", "*", "+", "?"):
            raw_items.append(("OP", ch, idx))
            idx += 1
        elif ch == "(":
            raw_items.append(("LPAREN", "(", idx))
            idx += 1
        elif ch == ")":
            raw_items.append(("RPAREN", ")", idx))
            idx += 1
        else:
            explicit_chars.add(ch)
            raw_items.append(("LITERAL", ch, idx))
            idx += 1
    return raw_items, explicit_chars


def _make_union_tokens(chars, pos):
    sorted_chars = sorted(chars)
    if not sorted_chars:
        raise RegexError(f"Lop ky tu khong khop ky tu nao tai vi tri {pos}.")
    if len(sorted_chars) == 1:
        return [("SYMBOL", sorted_chars[0])]
    result = [("LPAREN", "("), ("SYMBOL", sorted_chars[0])]
    for ch in sorted_chars[1:]:
        result.extend((("OP", "|"), ("SYMBOL", ch)))
    result.append(("RPAREN", ")"))
    return result


def _expand_raw_items(raw_items, alphabet):
    tokens = []
    for kind, value, pos in raw_items:
        if kind == "LITERAL":
            tokens.append(("SYMBOL", value))
        elif kind == "DOT":
            tokens.extend(_make_union_tokens(alphabet - {"\n"}, pos))
        elif kind == "CLASS":
            is_negated, chars = value
            tokens.extend(_make_union_tokens(alphabet - chars if is_negated else chars, pos))
        else:
            tokens.append((kind, value))
    return tokens


def tokenize(pattern):
    raw_items, explicit_chars = _scan_raw_items(pattern)
    return _expand_raw_items(raw_items, explicit_chars | {"\n", OTHER})


def them_noi_ngam_dinh(tokens):
    if not tokens:
        return []
    result = [tokens[0]]
    for prev, curr in zip(tokens, tokens[1:]):
        if (prev[0] in ("SYMBOL", "RPAREN") or (prev[0] == "OP" and prev[1] in UNARY_OPS)) and curr[0] in ("SYMBOL", "LPAREN"):
            result.append(("OP", "CONCAT"))
        result.append(curr)
    return result


def _validate_tokens(tokens):
    if not tokens:
        raise RegexError("Bieu thuc chinh quy rong.")
    if tokens[0][0] == "OP":
        raise RegexError(f"Toan tu '{tokens[0][1]}' khong the dung o dau bieu thuc.")
    if tokens[-1][0] == "OP" and tokens[-1][1] in ("|", "CONCAT"):
        raise RegexError(f"Toan tu '{tokens[-1][1]}' khong the dung o cuoi bieu thuc.")

    for i, ((k1, v1), (k2, v2)) in enumerate(zip(tokens, tokens[1:])):
        if k1 == "LPAREN" and k2 == "RPAREN":
            raise RegexError(f"Cap ngoac rong '()' tai vi tri token {i}.")
        if k1 == "LPAREN" and k2 == "OP":
            raise RegexError(f"Toan tu '{v2}' dung sai sau '(' tai vi tri token {i + 1}.")
        if k1 == "OP" and v1 in ("|", "CONCAT") and k2 == "OP":
            raise RegexError(f"Hai toan tu '{v1}' va '{v2}' lien tiep tai vi tri token {i}.")
        if k1 == "OP" and v1 in ("|", "CONCAT") and k2 == "RPAREN":
            raise RegexError(f"Toan tu '{v1}' dung sai truoc ')' tai vi tri token {i}.")
        if k1 == "OP" and v1 in UNARY_OPS and k2 == "OP" and v2 in UNARY_OPS:
            raise RegexError(f"Toan tu lap '{v2}' chong len '{v1}' tai vi tri token {i + 1}.")


def to_postfix(tokens):
    _validate_tokens(tokens)
    output, op_stack = [], []
    for token in tokens:
        kind, val = token
        if kind == "SYMBOL":
            output.append(token)
        elif kind == "LPAREN":
            op_stack.append(token)
        elif kind == "RPAREN":
            while op_stack and op_stack[-1][0] != "LPAREN":
                output.append(op_stack.pop())
            if not op_stack:
                raise RegexError("Ngoac dong ')' du thua, khong co ngoac mo tuong ung.")
            op_stack.pop()
        elif kind == "OP":
            while op_stack and op_stack[-1][0] == "OP" and PRECEDENCE[op_stack[-1][1]] >= PRECEDENCE[val]:
                output.append(op_stack.pop())
            op_stack.append(token)

    while op_stack:
        top = op_stack.pop()
        if top[0] == "LPAREN":
            raise RegexError("Thieu ngoac dong ')' cho ngoac mo '('.")
        output.append(top)
    return output


def get_alphabet(tokens):
    return {"\n", OTHER} | {val for kind, val in tokens if kind == "SYMBOL"}


def parse(pattern):
    raw_items, explicit_chars = _scan_raw_items(pattern)
    alphabet = explicit_chars | {"\n", OTHER}
    return to_postfix(them_noi_ngam_dinh(_expand_raw_items(raw_items, alphabet))), alphabet
