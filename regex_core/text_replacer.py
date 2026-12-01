"""Bo thay the van ban thuan tu danh sach MatchResult (khong ho tro backreference)."""


def replace_single(text, match, replacement):
    if match is None:
        return text
    if match.start < 0 or match.end < match.start or match.end > len(text):
        raise ValueError(
            f"Chi so khop khong hop le: [{match.start}, {match.end}) "
            f"voi do dai van ban {len(text)}."
        )
    return text[: match.start] + replacement + text[match.end :]


def replace_all(text, matches, replacement):
    if not matches:
        return (text, 0)
    result = text
    for match in sorted(matches, key=lambda m: (m.start, m.end), reverse=True):
        result = replace_single(result, match, replacement)
    return (result, len(matches))


def preview_replacement(matches, replacement):
    return [
        {
            "start": m.start,
            "end": m.end,
            "line": m.line,
            "col": m.col,
            "original": m.text,
            "replacement": replacement,
        }
        for m in matches
    ]
