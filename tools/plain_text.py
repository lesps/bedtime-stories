"""Shared helpers for extractors that cut stories out of Project Gutenberg plain-text books.

`paragraphs` reads a book into (kind, text) pairs (blank-line separated; an indented paragraph is
verse), `sacred_texts.run` cuts a passage out of them, and `make_story` builds the story record.
"""
import re
import unicodedata

from compendium_io import finish


def paragraphs(text, verse_indent=2, headings=False):
    """(kind, text) for each paragraph: footnotes, page numbers ({12}) and note markers ([1]) left out,
    _italics_ unmarked; a paragraph whose lines are all indented by `verse_indent` or more is verse,
    and one that starts "Note:" a note. With `headings`, a short one-line paragraph with no closing
    punctuation that starts with a capital is a heading."""
    text = re.sub(r"\[Footnote[^\]]*(?:\[[^\]]*\][^\]]*)*\]", "", text)
    text = re.sub(r"\[Illustration[^\]]*\]", "", text)
    out = []
    for para in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = [x.rstrip() for x in para.split("\n") if x.strip()]
        if not lines:
            continue
        first = lines[0].strip()
        if first.startswith("Note:"):
            out.append(("note", tidy(" ".join(x.strip() for x in lines))[len("Note:"):].strip()))
        elif (headings and len(lines) == 1 and len(first) <= 60 and first[0].isupper()
              and not re.search(r"[.!?:;,\"'\u2019\u201d)]$", first)):
            out.append(("heading", tidy(first)))
        elif all(len(x) - len(x.lstrip()) >= verse_indent for x in lines) and len(lines) > 1:
            out.append(("verse", "\n".join(tidy(x) for x in lines)))
        else:
            out.append(("p", tidy(" ".join(x.strip() for x in lines))))
    return [(k, t) for k, t in out if t]


def tidy(t):
    t = re.sub(r"\s*\{\d+\}\s*", " ", t)
    t = re.sub(r"\[\d+\]", "", t).replace("_", "")
    return re.sub(r"[ \t]+", " ", t).strip()


def slug(title):
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower().replace("'", "")).strip("-")


def make_story(collection, order, title, blocks, *, work_id=None, note=None, flags=(), living=None,
               tradition_note=None, **extra):
    story = {"id": f"{collection['id']}--{slug(title)}", "collectionId": collection["id"], "order": order,
             "title": title, "origin": None, "excluded": False, "flags": list(flags), "moral": None,
             "blocks": ([{"type": "note", "text": note}] if note else []) + blocks, "workId": work_id, **extra}
    if living:
        story["livingTradition"] = living
    if tradition_note:
        story["traditionNote"] = tradition_note
    return finish(story)


def report(stories):
    for st in stories:
        lv = st["readingLevel"]
        print(f"{st['id']:66} {st['wordCount']:5}w {st['readingMinutes']:3}m {lv['fkGrade']:5} {lv['band']}")
