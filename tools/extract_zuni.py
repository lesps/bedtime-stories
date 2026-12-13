#!/usr/bin/env python3
"""The Zuni creation and emergence, from Frank Hamilton Cushing's Outlines of Zuñi Creation Myths
(Thirteenth Annual Report of the Bureau of Ethnology, 1896).

    git clone --depth 1 https://github.com/GITenberg/Outlines-of-Zuni-Creation-Myths-Thirteenth-Annual-Report-of-the-Bureau-of-Ethnology-to-the-__48342.git src/cushing-zuni
    python3 tools/extract_zuni.py src

Cushing lived at Zuni Pueblo, in western New Mexico, from 1879 to 1884. The story runs from the
first section of his myths, "The Genesis of the Worlds", to the people's first days in the light,
where "The Origin of Priests and of Knowledge" begins and the rest of the migration follows.
Cushing's section titles, set in capitals, become headings. Writes `cushing-zuni`, its story marked
`livingTradition` (with a `traditionNote` on the controversy over his publishing it) and
`mature-themes` (the earth and sky "lying together", the names of the cave-wombs, the six races of
men).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs, report  # noqa: E402
from sacred_texts import run  # noqa: E402

CUSHING = {"id": "cushing-zuni", "title": "Outlines of Zuñi Creation Myths", "author": "Frank Hamilton Cushing",
           "contributor": None, "firstPublished": 1896, "source": "https://www.gutenberg.org/ebooks/48342",
           "originalLanguage": "zun", "license": "Public domain in the USA", "language": "en"}
# Shown under "sacred to the Zuni" in the reader, and inherited by the retelling.
TRADITION_NOTE = {"text": "Many Zuni objected to Cushing writing down and publishing what he learned of their "
                          "sacred knowledge, and to the sacred objects he took.",
                  "url": "https://en.wikipedia.org/wiki/Frank_Hamilton_Cushing"}
NOTE = ("Frank Hamilton Cushing lived at Zuni Pueblo, in western New Mexico, from 1879 to 1884, and wrote "
        "this down from the stories its priests told. Áwonawílona is the maker of all; Póshaiyaŋk‘ya is the "
        "first and wisest of men; the Beloved Twain are the twin war gods, sons of the Sun-father. The four "
        "cave-wombs are the four worlds under this one, from which the people climbed up into the light. "
        "Cushing writes in an old-fashioned, Bible-like English.")
HEADINGS = {
    "THE GENESIS OF MEN AND THE CREATURES.": "The Genesis of Men and the Creatures",
    "THE GESTATION OF MEN AND THE CREATURES.": "The Gestation of Men and the Creatures",
    "THE FORTHCOMING FROM EARTH OF THE FOREMOST OF MEN.": "The Forthcoming from Earth of the Foremost of Men",
    "THE BIRTH FROM THE SEA OF THE TWAIN DELIVERERS OF MEN.": "The Birth from the Sea of the Twain Deliverers of Men",
    "THE BIRTH AND DELIVERY OF MEN AND THE CREATURES.": "The Birth and Delivery of Men and the Creatures",
    "THE CONDITION OF MEN WHEN FIRST INTO THE WORLD OF DAYLIGHT BORN.":
        "The Condition of Men When First into the World of Daylight Born",
}


def main(src):
    paras = paragraphs((Path(src) / "cushing-zuni/48342-0.txt").read_text(encoding="utf-8"))
    blocks = run(paras, "Before the beginning of the new-making", "plaited soles (sandals) of yucca fiber.")
    used = set()
    for b in blocks:
        if b["text"] in HEADINGS:
            used.add(b["text"])
            b.update(type="heading", text=HEADINGS[b["text"]])
    if used != set(HEADINGS):
        raise SystemExit(f"headings not found: {set(HEADINGS) - used}")
    stories = [make_story(CUSHING, 1, "The Genesis of the Worlds", blocks, work_id="zuni-emergence", note=NOTE,
                          flags=["mature-themes"], living="the Zuni", tradition_note=TRADITION_NOTE)]
    index = load_index()
    upsert_collection(index, CUSHING, stories)
    report(stories)
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
