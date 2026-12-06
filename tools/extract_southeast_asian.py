#!/usr/bin/env python3
"""Southeast Asian tales from two Gutenberg books: Dean S. Fansler's Filipino Popular Tales (1921)
and Katherine Neville Fleeson's Laos Folk-Lore of Farther India (1899).

    git clone --depth 1 https://github.com/GITenberg/Filipino-Popular-Tales_8299.git src/fansler
    git clone --depth 1 https://github.com/GITenberg/Laos-Folk-Lore-of-Farther-India_35564.git src/fleeson
    python3 tools/extract_southeast_asian.py src

Fansler gives each tale with the name of the student who told it; that line becomes the story's
note. Of his three versions of "The Monkey and the Turtle", the second (from Pampanga) is used: in
the first, the turtle sells the monkey's dried meat to the other monkeys. Fleeson's "Laos" are the
Tai Yuan of Chiang Mai, in what is now northern Thailand. Writes `fansler-filipino` and
`fleeson-laos`.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs, report  # noqa: E402
from sacred_texts import run  # noqa: E402

LICENSE = {"license": "Public domain in the USA", "language": "en"}
FANSLER = {"id": "fansler-filipino", "title": "Filipino Popular Tales", "author": "Dean S. Fansler",
           "contributor": None, "firstPublished": 1921, "source": "https://www.gutenberg.org/ebooks/8299",
           "originalLanguage": "tl", **LICENSE}
FLEESON = {"id": "fleeson-laos", "title": "Laos Folk-Lore of Farther India", "author": "Katherine Neville Fleeson",
           "contributor": None, "firstPublished": 1899, "source": "https://www.gutenberg.org/ebooks/35564",
           "originalLanguage": "th", **LICENSE}
FANSLER_FILE = "fansler/8299-8.txt"
FLEESON_FILE = "fleeson/35564-8.txt"

FANSLER_NOTE = ("Fansler, an American teacher in Manila, collected these tales from his Filipino students "
                "between 1908 and 1914; each begins with who told it. Tagalog, Pampango and Ilocano are "
                "peoples and languages of Luzon, the northern island, and Iloilo is on the island of Panay. ")
# (title, workId, note, start, end)
FANSLER_STORIES = [
    ("Why the Sky Is High", "filipino-sky-high",
     FANSLER_NOTE + "A sayao is a war dance. The storyteller brings in Adam and Eve, as Filipino storytellers, "
     "most of them Christians, often did; Fansler notes that the Bagobo of Mindanao tell the same myth.",
     "Narrated by Deogracias Lutero of Janiuay", "far from the earth."),
    ("Why the Sun Shines More Brightly than the Moon", "filipino-sun-moon",
     FANSLER_NOTE + "Araw means \"sun\" or \"day\" in Tagalog, and Buwan \"moon\".",
     "A Tagalog story narrated by Francisco M. Africa.", "the smaller one, Buwan (\"moon\")."),
    ("Why the Ocean Is Salty", "filipino-salty-ocean",
     FANSLER_NOTE + "Ang-ngalo is a giant of Ilocano legend who, some say, made the world.",
     "Narrated by José M. Paredes of Bangued", "today the ocean is salty."),
    ("The Monkey and the Turtle", "filipino-monkey-turtle",
     FANSLER_NOTE + "Filipino children all know this story; José Rizal, the national hero of the Philippines, "
     "wrote down a version of it in 1889.",
     "Narrated by Bienvenido Gonzales of Pampanga.", "that he finally died."),
]
FLEESON_NOTE = ("Katherine Neville Fleeson was an American missionary in Chiang Mai, in what is now "
                "northern Thailand, whose Tai Yuan people she calls the Laos. ")
FLEESON_STORIES = [
    ("The Man in the Moon", "thai-man-in-the-moon", FLEESON_NOTE,
     "There was a blacksmith once, who complained", "lives he to this day."),
    ("The Origin of Lightning", "thai-origin-of-lightning",
     FLEESON_NOTE + "Making merit, by feeding monks and giving to the poor, is how a Buddhist hopes for a "
     "better life in the next birth.",
     "There was once a great chief who desired above all things", "his favorite and beautiful wife."),
    ("The Legend of the Rice", "thai-legend-of-rice", FLEESON_NOTE,
     "In the days when the earth was young and all things were better", "gather it into the granary from the fields."),
    ("The Mountain Spirits and the Stone Mortars", "thai-stone-mortars", FLEESON_NOTE,
     "The spirits, who lived in the mountains near a large city", "had not the spirits brought them?"),
]


def build(collection, path, stories, told_by):
    paras = paragraphs(path.read_text(encoding="latin-1"))
    out = []
    for order, (title, work_id, note, start, end) in enumerate(stories, 1):
        blocks = run(paras, start, end)
        if told_by:  # Fansler's "Narrated by ..." line
            blocks[0]["type"] = "note"
        out.append(make_story(collection, order, title, blocks, work_id=work_id, note=note))
    return out


def main(src):
    src = Path(src)
    index = load_index()
    for collection, path, stories, told_by in ((FANSLER, src / FANSLER_FILE, FANSLER_STORIES, True),
                                               (FLEESON, src / FLEESON_FILE, FLEESON_STORIES, False)):
        built = build(collection, path, stories, told_by)
        upsert_collection(index, collection, built)
        report(built)
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
