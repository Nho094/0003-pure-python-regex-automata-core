"""Test helpers using stdlib re as oracle."""
import re

def oracle_findall(pattern, text):
    compiled, results, n, i = re.compile(pattern, re.ASCII), [], len(text), 0
    while i < n:
        end = next((j for j in range(n, i, -1) if compiled.fullmatch(text[i:j])), -1)
        if end > i:
            results.append((i, end, text[i:end]))
            i = end
        else:
            i += 1
    return results

def matches_to_tuples(matches):
    return [(m.start, m.end, m.text) for m in matches]
