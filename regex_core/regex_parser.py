"""Bo phan tich cu phap bieu thuc chinh quy (Regex Parser).

Chuyen chuoi bieu thuc chinh quy sang dang hau to (postfix) bang thuat toan
Shunting-Yard va trich xuat bang chu cai (alphabet) kem ky hieu OTHER.
"""

OTHER = "<OTHER>"

DIGITS = "0123456789"
WORD_CHARS = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789_"
)
SPACE_CHARS = " \t\n\r"

UNARY_OPS = {"*", "+", "?"}
PRECEDENCE = {"|": 1, "CONCAT": 2, "*": 3, "+": 3, "?": 3}


class RegexError(ValueError):
    """Loi cu phap bieu thuc chinh quy."""


def _expand_escape(ch, pos):
    """Khai trien ky tu thoat sau dau gach cheo nguoc."""
    if ch == "d":
        return set(DIGITS), True
    if ch == "w":
        return set(WORD_CHARS), True
    if ch == "s":
        return set(SPACE_CHARS), True
    if ch == "n":
        return {"\n"}, False
    if ch == "t":
        return {"\t"}, False
    if ch == "r":
        return {"\r"}, False
    return {ch}, False


def _read_class_atom(pattern, idx):
    """Doc mot phan tu trong lop ky tu [...]."""
    ch = pattern[idx]
    if ch == "\\":
        if idx + 1 >= len(pattern):
            raise RegexError(f"Dau '\\' du thua tai vi tri {idx}.")
        chars, is_group = _expand_escape(pattern[idx + 1], idx)
        single = None if is_group else next(iter(chars))
        return chars, single, idx + 2
    return {ch}, ch, idx + 1


def _parse_char_class(pattern, start_pos):
    """Phan tich lop ky tu [...] hoac [^...]."""
    idx = start_pos + 1
    length = len(pattern)
    is_negated = False
    if idx < length and pattern[idx] == "^":
        is_negated = True
        idx += 1

    chars = set()
    while idx < length and pattern[idx] != "]":
        atom_chars, single, next_idx = _read_class_atom(pattern, idx)
        if (
            single is not None
            and next_idx + 1 < length
            and pattern[next_idx] == "-"
            and pattern[next_idx + 1] != "]"
        ):
            end_chars, end_single, after_end = _read_class_atom(pattern, next_idx + 1)
            if end_single is None:
                raise RegexError(f"Khoang ky tu khong hop le tai vi tri {next_idx}.")
            if ord(single) > ord(end_single):
                raise RegexError(f"Khoang ky tu nguoc '{single}-{end_single}' tai vi tri {idx}.")
            for code in range(ord(single), ord(end_single) + 1):
                chars.add(chr(code))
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
    """Quet chuoi regex thanh danh sach phan tu tho va tap ky tu tuong minh."""
    if not isinstance(pattern, str) or pattern == "":
        raise RegexError("Bieu thuc chinh quy khong duoc rong.")

    raw_items = []
    explicit_chars = set()
    idx = 0
    length = len(pattern)

    while idx < length:
        ch = pattern[idx]
        if ch == "\\":
            if idx + 1 >= length:
                raise RegexError(f"Dau '\\' du thua o cuoi bieu thuc (vi tri {idx}).")
            chars, _ = _expand_escape(pattern[idx + 1], idx)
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
    """Tao day token hop (a|b|c) tu tap ky tu."""
    sorted_chars = sorted(chars)
    if not sorted_chars:
        raise RegexError(f"Lop ky tu khong khop ky tu nao tai vi tri {pos}.")
    if len(sorted_chars) == 1:
        return [("SYMBOL", sorted_chars[0])]

    result = [("LPAREN", "(")]
    for i, ch in enumerate(sorted_chars):
        if i > 0:
            result.append(("OP", "|"))
        result.append(("SYMBOL", ch))
    result.append(("RPAREN", ")"))
    return result


def _expand_raw_items(raw_items, alphabet):
    """Khai trien cac phan tu tho (., [...], [^...]) thanh danh sach token."""
    tokens = []
    for kind, value, pos in raw_items:
        if kind == "LITERAL":
            tokens.append(("SYMBOL", value))
        elif kind == "DOT":
            dot_chars = alphabet - {"\n"}
            tokens.extend(_make_union_tokens(dot_chars, pos))
        elif kind == "CLASS":
            is_negated, chars = value
            target = (alphabet - chars) if is_negated else chars
            tokens.extend(_make_union_tokens(target, pos))
        else:
            tokens.append((kind, value))
    return tokens


# Chuong 3: Phan tich tu vung bieu thuc chinh quy (Regex Tokenizer)
def tokenize(pattern):
    """Tach chuoi regex thanh danh sach token (loai, gia_tri)."""
    raw_items, explicit_chars = _scan_raw_items(pattern)
    alphabet = explicit_chars | {"\n", OTHER}
    return _expand_raw_items(raw_items, alphabet)


def _needs_concat(prev_tok, curr_tok):
    """Kiem tra giua hai token lien ke co can chen toan tu noi hay khong."""
    prev_kind, prev_val = prev_tok
    curr_kind, _ = curr_tok
    left_ok = (
        prev_kind in ("SYMBOL", "RPAREN")
        or (prev_kind == "OP" and prev_val in UNARY_OPS)
    )
    right_ok = curr_kind in ("SYMBOL", "LPAREN")
    return left_ok and right_ok


# Chuong 3: Chen toan tu noi ngam dinh (Implicit Concatenation)
def them_noi_ngam_dinh(tokens):
    """Chen token ('OP', 'CONCAT') vao cac vi tri noi ngam dinh."""
    if not tokens:
        return []
    result = [tokens[0]]
    for i in range(1, len(tokens)):
        if _needs_concat(tokens[i - 1], tokens[i]):
            result.append(("OP", "CONCAT"))
        result.append(tokens[i])
    return result


def _validate_tokens(tokens):
    """Kiem tra loi cu phap co ban truoc khi chuyen sang hau to."""
    if not tokens:
        raise RegexError("Bieu thuc chinh quy rong.")

    first_kind, first_val = tokens[0]
    if first_kind == "OP":
        raise RegexError(f"Toan tu '{first_val}' khong the dung o dau bieu thuc.")

    last_kind, last_val = tokens[-1]
    if last_kind == "OP" and last_val in ("|", "CONCAT"):
        raise RegexError(f"Toan tu '{last_val}' khong the dung o cuoi bieu thuc.")

    for i in range(len(tokens) - 1):
        k1, v1 = tokens[i]
        k2, v2 = tokens[i + 1]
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


# Chuong 3: Thuat toan Shunting-Yard chuyen trung to sang hau to (Postfix)
def to_postfix(tokens):
    """Chuyen danh sach token trung to sang hau to theo do uu tien."""
    _validate_tokens(tokens)
    output = []
    op_stack = []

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
            while (
                op_stack
                and op_stack[-1][0] == "OP"
                and PRECEDENCE[op_stack[-1][1]] >= PRECEDENCE[val]
            ):
                output.append(op_stack.pop())
            op_stack.append(token)

    while op_stack:
        top = op_stack.pop()
        if top[0] == "LPAREN":
            raise RegexError("Thieu ngoac dong ')' cho ngoac mo '('.")
        output.append(top)

    return output


# Chuong 3: Trich xuat bang chu cai Sigma kem ky hieu OTHER
def get_alphabet(tokens):
    """Trich xuat tap ky hieu tu danh sach token, luon gom '\\n' va OTHER."""
    alphabet = {"\n", OTHER}
    for kind, val in tokens:
        if kind == "SYMBOL":
            alphabet.add(val)
    return alphabet


# Chuong 3: Ham tong hop phan tich regex -> (postfix, alphabet)
def parse(pattern):
    """Phan tich chuoi regex thanh (danh sach token hau to, bang chu cai)."""
    raw_items, explicit_chars = _scan_raw_items(pattern)
    alphabet = explicit_chars | {"\n", OTHER}
    tokens = _expand_raw_items(raw_items, alphabet)
    tokens_with_concat = them_noi_ngam_dinh(tokens)
    postfix = to_postfix(tokens_with_concat)
    return postfix, alphabet
