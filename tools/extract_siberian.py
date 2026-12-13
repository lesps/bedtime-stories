#!/usr/bin/env python3
"""The Chukchi Raven's creation of the world, from Waldemar Bogoras's Chukchee Mythology (1910).

    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/jonnyg23/mahabrain.git src/mahabrain
    git -C src/mahabrain checkout HEAD -- sacred_obsidian_vault/asia/cm
    python3 tools/extract_siberian.py src

Bogoras (Vladimir Bogoraz) lived among the Chukchi of the far north-east of Siberia in the 1890s,
for the Jesup North Pacific Expedition. The story is the first version of his "Raven Tale", told by
a Maritime Chukchi man in 1900, to the Spider-Woman's four daughters; the end of the tale, on how
the first people learned to have children, is left out, and so are Bogoras's footnote numbers.
Writes `bogoras-chukchee`.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, report  # noqa: E402
from sacred_texts import apply_fixes, paragraphs, run  # noqa: E402

BOGORAS = {"id": "bogoras-chukchee", "title": "Chukchee Mythology", "author": "Waldemar Bogoras",
           "contributor": None, "firstPublished": 1910, "source": "https://sacred-texts.com/asia/cm/index.htm",
           "originalLanguage": "ckt", "license": "Public domain in the USA", "language": "en"}
NOTE = ("The Chukchi live in the far north-east of Siberia, across the sea from Alaska, herding reindeer inland "
        "and hunting walrus and seal on the coast. Bogoras wrote this down from a Maritime Chukchi man, "
        "Aɛ´ttin·qeu, at Mariinsky Post in 1900. Ku´urkịl is the Raven; a \"spleen-companion\" is a friend to "
        "keep you from being lonely. The end of the tale, about how the first people learned to have children, "
        "is left out.")
# Bogoras's footnote numbers sit in the text; one misprint.
FIXES = [
    ("\"Ku´urkịl.\"3", "\"Ku´urkịl.\""),
    ("'spleen-companion.'\"4", "'spleen-companion.'\""),
    ("(va´ịrġịt1)", "(va´ịrġịt)"),
    ("( Ku´rġu-ñe´ut1)", "(Ku´rġu-ñe´ut)"),
    ("\"Oh, well I since", "\"Oh, well! since"),
    ("came an answer from one side. \" Oh,", "came an answer from one side. \"Oh,"),
]


def main(src):
    paras = paragraphs(Path(src) / "mahabrain/sacred_obsidian_vault/asia/cm/cm35.md")
    blocks = run(paras, "Raven and his wife live together", "They grew quite fast and became women.")
    blocks, used = apply_fixes(blocks, FIXES, set())
    unused = [a for a, _ in FIXES if a not in used]
    if unused:
        raise SystemExit(f"unused FIXES: {unused}")
    stories = [make_story(BOGORAS, 1, "Raven Makes the World", blocks, work_id="chukchi-raven-creation", note=NOTE)]
    index = load_index()
    upsert_collection(index, BOGORAS, stories)
    report(stories)
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
