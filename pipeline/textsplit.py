"""Shared text helpers: split a script into caption chunks and time words inside a chunk."""
import re


def chunks(text, max_words):
    """Split at punctuation, merge short pieces within a sentence, balance long ones."""
    pieces = re.split(r"(?<=[.!?,;:])\s+", " ".join(text.split()))
    merged = []
    for p in pieces:
        if merged and not re.search(r"[.!?]$", merged[-1]) and len((merged[-1] + " " + p).split()) <= max_words:
            merged[-1] += " " + p
        else:
            merged.append(p)
    out = []
    for p in merged:
        words = p.split()
        if not words:
            continue
        n = -(-len(words) // max_words)
        size = -(-len(words) // n)
        out += [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
    return out


def gap_after(chunk):
    """Natural pause (seconds) after a chunk, by its final punctuation."""
    if re.search(r"[.!?]$", chunk):
        return 0.26
    if re.search(r"[,;:]$", chunk):
        return 0.12
    return 0.06


def word_times(text, start, end):
    """Spread a chunk's words over [start, end], weighted by length."""
    words = text.split()
    weights = [len(re.sub(r"\W", "", w)) + 1 for w in words]
    total, t, out = sum(weights), start, []
    for w, wt in zip(words, weights):
        nxt = t + (end - start) * wt / total
        out.append({"w": w, "start": round(t, 3), "end": round(nxt, 3)})
        t = nxt
    return out


def estimated_timing(parts, total):
    """Fallback when no measured timing exists: share the duration by word count."""
    per = total / sum(len(p.split()) for p in parts)
    t, out = 0.0, []
    for p in parts:
        end = t + len(p.split()) * per
        out.append({"text": p, "start": round(t, 3), "end": round(end, 3), "words": word_times(p, t, end)})
        t = end
    return out
