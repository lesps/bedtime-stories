#!/usr/bin/env python3
"""The Nepalese story of the lake of Kathmandu, from Francis Buchanan-Hamilton's An Account of the
Kingdom of Nepal (1819), who had it from Colonel Crawford.

    git clone --depth 1 https://github.com/GITenberg/An-Account-of-The-Kingdom-of-Nepal--13-And-of-the-Territories-Annexed-to-this-Dominion-by-the__30364.git src/hamilton-nepal
    python3 tools/extract_himalayan.py src

Writes `hamilton-nepal`. The other stories of Sri Lanka, Nepal and Tibet in the plan have no
public-domain English text that could be reached (Geiger's Mahāvaṃsa, Wright's History of Nepal,
Francke's Kesar Saga), and are ‡ retellings in `tools/simplified/`.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compendium_io import load_index, save_index, upsert_collection  # noqa: E402
from plain_text import make_story, paragraphs, report  # noqa: E402
from sacred_texts import run  # noqa: E402

HAMILTON = {"id": "hamilton-nepal", "title": "An Account of the Kingdom of Nepal", "author": "Francis Buchanan-Hamilton",
            "contributor": None, "firstPublished": 1819, "source": "https://www.gutenberg.org/ebooks/30364",
            "license": "Public domain in the USA", "language": "en", "originalLanguage": "new"}
FILE = "hamilton-nepal/30364-0.txt"


def main(src):
    paras = paragraphs((Path(src) / FILE).read_text(encoding="utf-8-sig"))
    blocks = run(paras, "The memory of the lake is preserved", "concerning this important point.")
    stories = [make_story(
        HAMILTON, 1, "The Lake of Nepal", blocks, work_id="newar-manjushri-lake", living="Buddhists",
        note="From Hamilton's account of the valley of Kathmandu, which he took to have once been a lake. "
             "“Menjoo Dev’” is Mañjuśrī, the bodhisattva of wisdom; the Vagmati is the Bagmati river, and "
             "Lalita Patan the city of Patan. The Newar Buddhists of the valley tell this story.")]
    index = load_index()
    upsert_collection(index, HAMILTON, stories)
    save_index(index)
    report(stories)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
