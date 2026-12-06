"""Shared helpers for texts from sacred-texts.com (as mirrored in github.com/jonnyg23/mahabrain).

`paragraphs` reads one page into (kind, text) pairs, `run` cuts a passage out of them by its first
and last words, and `apply_fixes` puts right a digitization's slips, recording which were used so
an extractor can fail on a fix that no longer applies.
"""
import html
import re


def clean(text):
    t = html.unescape(re.sub(r"<[^>]+>", "", text))
    t = re.sub(r"\[\d+\]", "", t.replace("[paragraph continues]", ""))
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r" ([.,;:])", r"\1", t)  # a footnote marker's space left before punctuation


def paragraphs(path):
    """(kind, text) for each paragraph of a sacred-texts.com page, a stanza's lines joined by newlines.

    A paragraph with line breaks is a stanza ("verse"); bracketed numbers are the source edition's
    pages; a paragraph split by a page break is joined up again.
    """
    s = path.read_text(encoding="utf-8").split('<h3 align="CENTER">Footnotes</h3>')[0]
    s = re.sub(r'<a href="#fn_\d+">.*?</a>', "", s)  # footnote markers
    s = re.sub(r'<a name="page_\d+">.*?</a>', "\x01", s)  # page breaks
    out, page_break = [], False
    for chunk in re.split(r"<(?:/?p|/?div|hr)\b[^>]*>", s):
        page_break |= "\x01" in chunk
        lines = [x for x in (clean(line) for line in re.split(r"<br\s*/?>", chunk.replace("\x01", ""))) if x]
        if not lines:
            continue
        if len(lines) > 1:
            out.append(("verse", "\n".join(lines)))
        elif out and out[-1][0] == "p" and ("[paragraph continues]" in chunk
                                             or page_break and re.search(r"[a-zā-ž,]$", out[-1][1])):
            out[-1] = ("p", out[-1][1] + " " + lines[0])  # a paragraph running on over a page break
        else:
            out.append(("p", lines[0]))
        page_break = False
    return out


def run(paras, start, end):
    """Paragraphs from the one containing `start` to the one containing `end`, cut at those words."""
    first = next((i for i, (_, t) in enumerate(paras) if start in t), None)
    if first is None:
        raise SystemExit(f"not found: {start!r}")
    last = next((i for i in range(first, len(paras)) if end in paras[i][1]), None)
    if last is None:
        raise SystemExit(f"not found after {start!r}: {end!r}")
    out = [list(p) for p in paras[first:last + 1]]
    out[-1][1] = out[-1][1][:out[-1][1].index(end) + len(end)]
    out[0][1] = out[0][1][out[0][1].index(start):]
    return [{"type": k if k in ("verse", "heading", "note") else "p", "text": t} for k, t in out]


def apply_fixes(blocks, fixes, used):
    """Apply each (wrong, right) pair to the blocks' text (a pair may span a paragraph end, "\\n")."""
    text = "\x00".join(b["text"] + "\n" for b in blocks)
    for a, b in fixes:
        if a in text:
            text, used = text.replace(a, b), used | {a}
    for blk, t in zip(blocks, text.split("\x00")):
        blk["text"] = t[:-1]
    return blocks, used
