"""Bo thay the van ban thuan tu danh sach ket qua khop MatchResult.

Cung cap cac ham replace_single, replace_all (thay tu cuoi len dau de
bao toan chi so) va preview_replacement. Khong ho tro backreference (\\1).
"""


# Chuong 2: Thay the mot ket qua khop trong van ban (van ban thuan)
def replace_single(text, match, replacement):
    """Thay the doan [match.start:match.end] trong text bang replacement."""
    if match is None:
        return text
    if match.start < 0 or match.end < match.start or match.end > len(text):
        raise ValueError(
            f"Chi so khop khong hop le: [{match.start}, {match.end}) "
            f"voi do dai van ban {len(text)}."
        )
    return text[: match.start] + replacement + text[match.end :]


# Chuong 2: Thay the tat ca ket qua khop tu cuoi len dau de khong lech chi so
def replace_all(text, matches, replacement):
    """Thay the moi ket qua khop bang replacement, tra ve (van_ban_moi, so_lan_thay)."""
    if not matches:
        return (text, 0)

    ordered = sorted(matches, key=lambda m: (m.start, m.end), reverse=True)
    result = text
    count = 0
    for match in ordered:
        result = replace_single(result, match, replacement)
        count += 1
    return (result, count)


# Tien ich xem truoc cac thay doi truoc khi ap dung thay the
def preview_replacement(matches, replacement):
    """Tao danh sach ban xem truoc (vi tri, chuoi goc, chuoi thay the)."""
    previews = []
    for match in matches:
        previews.append(
            {
                "start": match.start,
                "end": match.end,
                "line": match.line,
                "col": match.col,
                "original": match.text,
                "replacement": replacement,
            }
        )
    return previews
