#!/usr/bin/env python3
"""Yuwaalaraay (Euahlayi) stories from K. Langloh Parker's Australian Legendary Tales (1896).

    git clone --depth 1 https://github.com/GITenberg/Australian-Legendary-Tales--folk-lore-of-the-Noongahburrahs-as-told-to-the-Piccaninnies_3833.git src/parker
    python3 tools/extract_australian.py src

Parker heard these from the Noongahburrah, a Yuwaalaraay-speaking people on the Narran River in
north-west New South Wales, and names them on her title page. Four of her thirty-one tales: Dinewan
the emu and Goomblegubbon the bustard, the fire makers, Bahloo the moon, and Mayrah the spring wind.
Left out: the Seven Sisters (parts of it are restricted, as the expansion plan notes), and tales in
which a man takes a wife by force or eats people (the rainbow, the turtle, the morning star).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs, report  # noqa: E402
from sacred_texts import run  # noqa: E402

PARKER = {"id": "parker-australian", "title": "Australian Legendary Tales", "author": "K. Langloh Parker",
          "contributor": None, "firstPublished": 1896, "source": "https://www.gutenberg.org/ebooks/3833",
          "originalLanguage": "kld", "license": "Public domain in the USA", "language": "en"}
NOTE = ("K. Langloh Parker heard these stories from the Noongahburrah, a Yuwaalaraay (Euahlayi) people of "
        "the Narran River in north-west New South Wales, and wrote them down in 1896. ")
LIVING = "the Yuwaalaraay"

STORIES = [
    ("Dinewan the Emu and Goomblegubbon the Bustard", "yuwaalaraay-emu-bustard", NOTE + "Dinewan is the emu "
     "and Goomblegubbon the bustard, a big bird of the plains. A combo is a stone axe.",
     "Dinewan the emu, being the largest bird", "has laid only two eggs in a\nseason."),
    ("The Fire Makers", "yuwaalaraay-fire-makers", NOTE + "Bootoolgah is the crane and Goonur the kangaroo rat; "
     "a comebee is a bag, and a corroboree a great gathering with dancing. Parker writes of the people of "
     "the camp as \"the blacks\", as settlers did then.",
     "In the days when Bootoolgah, the crane, married Goonur", "the common property of\nall the tribes there "
     "assembled."),
    ("Bahloo the Moon and the Daens", "yuwaalaraay-bahloo", NOTE + "Bahloo is the moon, and daens are people; "
     "Parker also calls them \"black fellows\", as settlers did then.",
     "Bahloo the moon looked down at the earth", "that they would not do what I asked them.\""),
    ("Mayrah, the Wind That Blows the Winter Away", "yuwaalaraay-mayrah", NOTE + "Mayrah is the spring wind "
     "and Yhi the sun. Iguanas are goannas, big lizards; piggiebillahs are echidnas, spiny ant-eaters. "
     "Parker calls the people \"black fellows\", as settlers did then.",
     "At the beginning of winter, the iguanas hide", "to be blown away again by\nMayrah the loved of all, and "
     "the bringer of plenty."),
]


def main(src):
    text = (Path(src) / "parker/3833-8.txt").read_text(encoding="latin-1")
    paras = paragraphs(text)
    stories = []
    for title, wid, note, start, end in STORIES:
        blocks = run(paras, start.replace("\n", " "), end.replace("\n", " "))
        for b in blocks:
            b["text"] = b["text"].replace("Diriewan", "Dinewan").replace("Babloo", "Bahloo")
        stories.append(make_story(PARKER, len(stories) + 1, title, blocks, work_id=wid, note=note, living=LIVING))
    index = load_index()
    upsert_collection(index, PARKER, stories)
    report(stories)
    save_index(index)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
